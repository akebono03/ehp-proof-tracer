"""Verified conditional-statement query; common model and renderer handoff.

Catalog entries are measurements, never a transferable proof certificate.
Detailed trace sharing is display-only and preserves verified source identities.
"""
from __future__ import annotations

from dataclasses import dataclass

from flask import render_template, request
from phase182_lemma52_hopf import ANCHOR, REVIEWED, DIAGONAL, PROP51, ETA_DEFINITION
from phase182_lemma52_double import DOUBLE_REVIEWED, CaseClaim
from phase182_lemma52_closure import (
    PRIMARY_ID, build_lemma52_closure_bridge, lemma52_closure_scope,
    _build_lemma52_closure_candidate,
)
from phase165_r52_partial_proof import ProofResult
from phase168_r3_3_proof_narrative_model import NarrativeCitation, ProofNarrativeModel
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from proof import ProofRule
from statement_proof_scope import verify_statement_proof
from unified_statement_registry import AssertionOrigin
from web_group_proof_common import (
    WebGroupProofRenderedLineView, _build_group_proof_rendered_lines,
    _group_proof_statement_latex,
)

@dataclass(frozen=True)
class CompletedStatementEntry:
    chapter: str
    key: str
    title: str
    anchor: str
    audit_head: str
    audit_gate: str


LEMMA52 = CompletedStatementEntry('5', 'lemma-5-2', 'Lemma 5.2', ANCHOR,
    '421198cdbe3f60b8ab5dc3178e49fb425413494e', 'PASS_PHASE182_R7_LEMMA52_FINAL_AUDIT')
_EXPECTED_SOURCES = frozenset({'phase182:typed:' + row[0] for row in REVIEWED + DOUBLE_REVIEWED} | {
    PRIMARY_ID, DIAGONAL, ETA_DEFINITION, PROP51 + ':component:pi3_2_group_relation',
    PROP51 + ':component:delta_iota5_relation', PROP51 + ':component:higher_eta_group_relation',
    'shared:5:adopted:assertion:prop42:general', 'shared:6:adopted:assertion:toda51:below_diagonal_zero'})


def completed_statements():
    """Historical measured scope only; performs no search."""
    return (LEMMA52,)


@dataclass(frozen=True)
class StatementTraceRow:
    number: int
    origin: str
    latex: str | None
    text: str
    premise_numbers: tuple[int, ...]
    citation_numbers: tuple[int, ...]
    fallback: str | None


@dataclass(frozen=True)
class WebStatementProofView:
    entry: CompletedStatementEntry
    hypotheses: tuple[StatementTraceRow, ...]
    conclusions: tuple[StatementTraceRow, ...]
    citations: tuple[NarrativeCitation, ...]
    rendered_lines: tuple[WebGroupProofRenderedLineView, ...]
    narrative_model: ProofNarrativeModel
    trace: tuple[StatementTraceRow, ...]
    inference_count: int
    distinct_inference_count: int
    given_count: int
    index_domain: str
    cor37_cited_only: bool


def statement_latex(statement):
    """Compatibility entry; all typed notation is owned by the shared formatter."""
    return _group_proof_statement_latex(statement, scoped=True)[0]


def _source_locator(bridge, key):
    entry = bridge.registry.assertion(key)
    locator = bridge.registry.reference(entry.reference_id).locator
    return 'Lemma 1.1' if locator == 'LABEL lem:double-coset' else locator


def _project_verified_forest(result, bridge, scope, model, inference_count, given_count):
    """Build the detailed trace from the same scoped display projection as prose.

    Verify every actual GIVEN identity and the R7 measured source/count contract
    before publishing. No original ProofStep or premise is replaced.
    """
    from phase168_r3_29_order_projection import project_scoped_step_representatives

    positions = {id(step): index for index, step in enumerate(model.steps)}
    numbers_by_identity = {key: model.step_citation_numbers[index] for key, index in positions.items()}
    sources = {}
    for index, step in enumerate(model.steps):
        if step.rule is ProofRule.GIVEN:
            ids = tuple(link.assertion_id for link in bridge.proof_links if link.step is step)
            if len(ids) != 1 or not scope.source_allowed(bridge, ids[0]):
                raise ValueError('invalid statement source')
            sources[index], = ids
    representatives = project_scoped_step_representatives(model)
    representative_indices = tuple(dict.fromkeys(representatives))
    nodes = tuple(model.steps[index] for index in representative_indices)
    number_by_index = {index: n for n, index in enumerate(representative_indices, 1)}
    by_identity = {id(step): number_by_index[representatives[index]]
                   for index, step in enumerate(model.steps)}
    roots = tuple(by_identity[id(root)] for root in result.roots)
    source_ids = frozenset(sources.values())
    if source_ids != _EXPECTED_SOURCES:
        raise ValueError('current proof sources differ from R7 measured proof')
    if (inference_count, given_count) != (204, 16):
        raise ValueError('current proof counts differ from R7 measured proof')
    distinct = sum(s.rule is ProofRule.INFERENCE for s in nodes)
    if distinct != 76 or sum(s.rule is ProofRule.HYPOTHESIS for s in nodes) != 3:
        raise ValueError('current proof projection differs from R7 measured proof')
    rows = []
    for n, index in enumerate(representative_indices, 1):
        step = model.steps[index]
        parents = tuple(by_identity[id(p)] for p in step.premises)
        if any(parent >= n for parent in parents):
            raise ValueError('invalid display premise order')
        source = sources.get(index)
        rule = step.inference_rule
        if source is not None:
            text = _source_locator(bridge, source) + '（引用した型付き結果）'
        elif step.rule is ProofRule.HYPOTHESIS:
            text = '局所仮定'
        else:
            text = rule.name
        latex = statement_latex(step.conclusion)
        rows.append(StatementTraceRow(n, step.rule.value, latex, text,
                     parents, numbers_by_identity[id(step)],
                     repr(step.conclusion) if not latex else None))
    return nodes, tuple(rows), roots, distinct


def build_standard_web_statement_proof_view(entry):
    """Search once and verify the exact current candidate before publication."""
    if entry is not LEMMA52:
        raise ValueError('statement outside completed catalog')
    bridge = build_lemma52_closure_bridge()
    scope = lemma52_closure_scope()
    anchor = bridge.registry.assertion(entry.anchor)
    if scope.citing_assertion_id != entry.anchor or anchor.origin is not AssertionOrigin.SOURCE_ARCHIVE:
        raise ValueError('unexpected statement anchor')
    result = _build_lemma52_closure_candidate(bridge, scope=scope)
    if not isinstance(result, ProofResult):
        raise TypeError('canonical statement handoff requires ProofResult')
    count, givens = verify_statement_proof(result, bridge, scope=scope)
    model = build_linked_proof_narrative_model(result, bridge)
    if frozenset(key for c in model.citations for key in c.assertion_ids) != _EXPECTED_SOURCES:
        raise ValueError('shared model source identities differ from R7 measured proof')
    coset_layouts = []
    markdown = render_model_backed_narrative_markdown(result, model, coset_layouts=coset_layouts)
    rendered_lines = _build_group_proof_rendered_lines(markdown, coset_layouts=tuple(coset_layouts))
    if not rendered_lines:
        raise ValueError('shared renderer returned no proof lines')
    nodes, rows, roots, distinct = _project_verified_forest(result, bridge, scope, model, count, givens)
    hypotheses = tuple(rows[next(j for j, s in enumerate(nodes) if s is scope.hypothesis_step(h))] for h in scope.hypotheses)
    conclusions = tuple(rows[n-1] for n in roots)
    missing = tuple(f'{kind} {index}: {type(statement).__name__}'
                    for kind, statements, projected in (
                        ('hypothesis', scope.hypotheses, hypotheses),
                        ('conclusion', scope.conclusions, conclusions),
                    )
                    for index, (statement, row) in enumerate(zip(statements, projected), 1)
                    if not row.latex)
    if missing:
        raise ValueError('hypothesis or conclusion rendering missing: ' + ', '.join(missing))
    return WebStatementProofView(entry, hypotheses, conclusions, model.citations,
                                 rendered_lines, model, rows, count, distinct, givens,
                                 '正の整数 i', True)


def register_statement_routes(app):
    """Separate GET-only statement endpoint; no changes to group query dispatch."""
    @app.get('/statements')
    def statement_query():
        catalog = completed_statements()
        if not request.args:
            return render_template('statement_query.html', catalog=catalog, view=None, error=None)
        if (set(request.args) != {'chapter', 'statement'}
                or any(len(request.args.getlist(k)) != 1 for k in ('chapter', 'statement'))):
            return render_template('statement_query.html', catalog=catalog, view=None, error='Chapter と Statement を一つずつ指定してください。'), 400
        entry = next((e for e in catalog if e.chapter == request.args['chapter'] and e.key == request.args['statement']), None)
        if entry is None:
            return render_template('statement_query.html', catalog=catalog, view=None, error='完成済み命題の登録範囲外です。'), 404
        try:
            view = build_standard_web_statement_proof_view(entry)
        except Exception:
            app.logger.exception('Statement proof was not published')
            return render_template('statement_query.html', catalog=catalog, view=None, error='現在の命題証明を検証・表示できませんでした。完成証明は公開しません。'), 503
        return render_template('statement_query.html', catalog=catalog, view=view, error=None)
