"""Verified conditional-statement Web query. No changes to group search.

Catalog entries are measurements, never a transferable proof certificate.
Narrative sections project selected verified nodes of the first supported task.
The detailed trace preserves all distinct derivations and ordered premises.
"""
from __future__ import annotations

from dataclasses import dataclass

from flask import render_template, request
from barratt_hilton_rules import HomotopyGroupMembershipStatement
from expression import Expression, Multiple, Zero
from homotopy_groups import PrimaryComponentMembershipStatement, TodaPrimaryGroupMembershipStatement, TodaPrimaryGroup, TodaSuspensionMap, TodaDeltaMap
from phase165_r14_r6_generic_iso import MapInjective
from phase182_lemma52_hopf import ANCHOR, REVIEWED, DIAGONAL, PROP51, ETA_DEFINITION, HopfValueUpToSign
from phase182_lemma52_double import (
    DOUBLE_REVIEWED, CaseClaim, DefinedBracket, UniversalGroupClaim,
    ProjectedBracketCoset, ProjectedBracketSingleton,
)
from phase182_lemma52_closure import (
    PRIMARY_ID, build_lemma52_closure_bridge, lemma52_closure_scope,
    reconstruct_lemma52_closure,
)
from proof import ProofRule, Relation, RelationType
from statement_proof_scope import verify_statement_proof
from toda_human_readable_renderer import render_toda_expression_latex, _render_scalar_latex
from toda_proof_narrative_renderer import render_toda_proof_statement_latex, render_toda_primary_group_latex
from toda_rules import (
    TodaBracketMembershipStatement, TodaLemma52BracketCompositionMembershipStatement,
    TodaLemma52BracketRepresentativeStatement, TodaProp26HopfBracketConsequenceStatement,
    TodaDeltaPreimageUpToSignStatement, TodaDeltaImageUpToSignStatement,
    TodaProp42ExactnessStatement,
)
from unified_statement_registry import AssertionOrigin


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
class StatementCitationView:
    number: int
    locator: str
    source_ids: tuple[str, ...]


@dataclass(frozen=True)
class StatementTraceRow:
    number: int
    origin: str
    latex: str | None
    text: str
    premise_numbers: tuple[int, ...]
    citation_number: int | None
    fallback: str | None


@dataclass(frozen=True)
class StatementNarrativeSection:
    heading: str
    text: str
    rows: tuple[StatementTraceRow, ...]


@dataclass(frozen=True)
class WebStatementProofView:
    entry: CompletedStatementEntry
    hypotheses: tuple[StatementTraceRow, ...]
    conclusions: tuple[StatementTraceRow, ...]
    citations: tuple[StatementCitationView, ...]
    sections: tuple[StatementNarrativeSection, ...]
    trace: tuple[StatementTraceRow, ...]
    inference_count: int
    distinct_inference_count: int
    given_count: int
    index_domain: str
    cor37_cited_only: bool


def _ordinary_group(dimension, sphere):
    return rf'\pi_{{{_render_scalar_latex(dimension)}}}(S^{{{_render_scalar_latex(sphere)}}})'


def _bracket_projection(statement):
    expr = render_toda_expression_latex
    bracket = expr(statement.bracket)
    if statement.bracket_suspension_exponent:
        exponent = statement.bracket_suspension_exponent
        bracket = ('E' if exponent == 1 else rf'E^{{{exponent}}}') + bracket
    if statement.bracket_sign == -1:
        bracket = '-' + bracket
    return expr(statement.outer_left) + r'\circ\left(' + bracket + r'\right)'


def _expression_latex(value):
    if isinstance(value, Multiple) and isinstance(value.expression, Multiple):
        return _render_scalar_latex(value.coefficient) + r"\left(" + _expression_latex(value.expression) + r"\right)"
    return render_toda_expression_latex(value)


def statement_latex(statement):
    """Use typed expressions and distinguish ordinary groups from Toda groups."""
    expr = _expression_latex
    group = render_toda_primary_group_latex
    if isinstance(statement, Relation) and isinstance(statement.lhs, Expression) and isinstance(statement.rhs, Expression) and statement.relation_type in (RelationType.EQUALITY, RelationType.ZERO):
        return expr(statement.lhs) + " = " + expr(statement.rhs)
    if isinstance(statement, HomotopyGroupMembershipStatement):
        return expr(statement.element) + r'\in ' + _ordinary_group(statement.group_dimension, statement.sphere_dimension)
    if isinstance(statement, TodaPrimaryGroupMembershipStatement):
        return expr(statement.element) + r'\in ' + group(statement.group)
    if isinstance(statement, PrimaryComponentMembershipStatement):
        c = statement.component
        return expr(statement.element) + r'\in ' + rf'\pi_{{{_render_scalar_latex(c.group_dimension)}}}(S^{{{_render_scalar_latex(c.sphere_dimension)}}};{c.prime})'
    if isinstance(statement, TodaBracketMembershipStatement):
        return expr(statement.element) + r'\in ' + render_toda_expression_latex(statement.bracket)
    if isinstance(statement, CaseClaim):
        latex = statement_latex(statement.statement)
        if latex is None:
            return None
        condition = r'i>3' if statement.case.value == 'i > 3' else r'1\le i\le3'
        return condition + r'\quad\Longrightarrow\quad ' + latex
    if isinstance(statement, UniversalGroupClaim):
        latex = statement_latex(statement.relation)
        if latex is None:
            return None
        return r'\forall\,' + statement_latex(statement.binding) + r':\quad ' + latex
    if isinstance(statement, TodaLemma52BracketCompositionMembershipStatement):
        return expr(statement.element) + r'\in ' + _bracket_projection(statement)
    if isinstance(statement, TodaLemma52BracketRepresentativeStatement):
        return expr(statement.representative) + r'\in ' + _bracket_projection(statement.membership)
    if isinstance(statement, DefinedBracket):
        return expr(statement.bracket) + r'\ne\varnothing'
    if isinstance(statement, ProjectedBracketCoset):
        first = r'\{' + expr(statement.first_image) + r'\mid ' + statement_latex(statement.first_binding) + r'\}'
        second = r'\{' + expr(statement.second_image) + r'\mid ' + statement_latex(statement.second_binding) + r'\}'
        return r'\operatorname{Ind}\left(' + _bracket_projection(statement.membership) + r'\right)=' + first + '+' + second
    if isinstance(statement, ProjectedBracketSingleton):
        return r'\left|' + _bracket_projection(statement.membership) + r'\right|=1'
    if isinstance(statement, HopfValueUpToSign):
        return 'H(' + expr(statement.element) + r')=\pm ' + expr(statement.positive_value)
    if isinstance(statement, TodaProp26HopfBracketConsequenceStatement):
        return 'H(' + expr(statement.bracket_element) + r')\in ' + ('-' if statement.sign == -1 else '') + r'\Delta^{-1}\left(' + expr(statement.delta_preimage_value) + r'\right)\circ ' + expr(statement.right_factor)
    if isinstance(statement, TodaDeltaPreimageUpToSignStatement):
        return r'\Delta^{-1}(' + expr(statement.value) + r')=\{\varepsilon ' + expr(statement.positive_preimage) + r'\},\quad\varepsilon\in\{1,-1\}'
    if isinstance(statement, TodaDeltaImageUpToSignStatement):
        return r'\Delta(' + expr(statement.element) + r')=\pm ' + expr(statement.positive_value)
    if isinstance(statement, MapInjective):
        m = statement.map
        if isinstance(m, TodaSuspensionMap):
            return 'E:' + _ordinary_group(m.source_group.group_dimension, m.source_group.sphere_dimension) + r'\hookrightarrow ' + _ordinary_group(m.target_group.group_dimension, m.target_group.sphere_dimension)
        if isinstance(m, TodaDeltaMap):
            return r'\Delta:' + group(m.source_group) + r'\hookrightarrow ' + group(m.target_group)
    if isinstance(statement, TodaProp42ExactnessStatement):
        w = statement.window
        names = {'H': 'H', 'E': 'E', 'Δ': r'\Delta'}
        return group(w.source_term) + r'\xrightarrow{' + names[w.first_map.name] + '}' + group(w.middle_term) + r'\xrightarrow{' + names[w.second_map.name] + '}' + group(w.target_term)
    # Existing renderer handles relations and the established eta-family definitions.
    try:
        return render_toda_proof_statement_latex(statement)
    except (TypeError, ValueError, AttributeError, NotImplementedError):
        return None


def _source_locator(bridge, key):
    entry = bridge.registry.assertion(key)
    locator = bridge.registry.reference(entry.reference_id).locator
    return 'Lemma 1.1' if locator == 'LABEL lem:double-coset' else locator


def _project_verified_forest(result, bridge, scope):
    """Display-only sharing by conclusion, origin, exact ordered premises and rule label.

    Does not modify or replace any ProofStep. Separate rules with different
    explanations or citations are not merged. The R7 measured counts are
    checked on this single measured task before publication.
    """
    inference_count, given_count = verify_statement_proof(result, bridge, scope=scope)
    nodes, parent_rows, source_rows, by_identity, buckets = [], [], [], {}, {}
    active = set()

    def visit(step):
        identity = id(step)
        if identity in by_identity:
            return by_identity[identity]
        if identity in active:
            raise ValueError('cyclic proof ancestry')
        active.add(identity)
        parents = tuple(visit(p) for p in step.premises)
        active.remove(identity)
        source = None
        if step.rule is ProofRule.GIVEN:
            ids = tuple(link.assertion_id for link in bridge.proof_links if link.step is step)
            if len(ids) != 1 or not scope.source_allowed(bridge, ids[0]):
                raise ValueError('invalid statement source')
            source, = ids
        rule = step.inference_rule
        signature = (step.rule, type(step.conclusion), repr(step.conclusion), parents, source,
                     rule.name if rule else None, rule.description if rule else None,
                     repr(rule.literature_reference) if rule else None)
        for old in buckets.get(signature, ()):
            if nodes[old-1].conclusion == step.conclusion:
                by_identity[identity] = old
                return old
        number = len(nodes) + 1
        nodes.append(step)
        parent_rows.append(parents)
        source_rows.append(source)
        buckets.setdefault(signature, []).append(number)
        by_identity[identity] = number
        return number

    roots = tuple(visit(root) for root in result.roots)
    source_ids = frozenset(k for k in source_rows if k is not None)
    if source_ids != _EXPECTED_SOURCES:
        raise ValueError('current proof sources differ from R7 measured proof')
    if (inference_count, given_count) != (204, 16):
        raise ValueError('current proof counts differ from R7 measured proof')
    distinct = sum(s.rule is ProofRule.INFERENCE for s in nodes)
    if distinct != 76 or sum(s.rule is ProofRule.HYPOTHESIS for s in nodes) != 3:
        raise ValueError('current proof projection differs from R7 measured proof')
    by_locator = {}
    for key in source_rows:
        if key is not None:
            ids = by_locator.setdefault(_source_locator(bridge, key), [])
            if key not in ids:
                ids.append(key)
    citations = tuple(StatementCitationView(n, locator, tuple(ids))
                      for n, (locator, ids) in enumerate(by_locator.items(), 1))
    numbers = {c.locator: c.number for c in citations}
    rows = []
    for n, (step, parents, source) in enumerate(zip(nodes, parent_rows, source_rows), 1):
        rule = step.inference_rule
        if source is not None:
            text = _source_locator(bridge, source) + '（引用した型付き結果）'
        elif step.rule is ProofRule.HYPOTHESIS:
            text = '局所仮定'
        else:
            text = rule.name
        latex = statement_latex(step.conclusion)
        rows.append(StatementTraceRow(n, step.rule.value, latex, text,
                     parents, numbers[_source_locator(bridge, source)] if source else None,
                     repr(step.conclusion) if not latex else None))
    # Every displayed mathematical conclusion is taken from an actual verified step.
    return tuple(nodes), tuple(rows), roots, citations, inference_count, distinct, given_count


# A reviewed presentation for the measured lemma, not a separate proof engine.
# A missing or ambiguous required anchor fails closed rather than emitting canned proof text.
_NARRATIVE = (
    ('Hopf 不変量：適用条件', 'Proposition 5.1 と η-family の定義から η₄ の二倍が零である。Lemma 4.5 の懸垂単射性を使い η₃ の二倍も零とする。(2.1) と仮定により Proposition 2.6 の二つの零合成条件を得る。',
     ('order of a cyclic generator', 'zero image under injective suspension', 'Toda (2.1): right additivity', 'Toda Lemma 4.5: n=4, r=2')),
    ('Hopf 不変量：逆像と符号', 'Proposition 2.6 を適用する。対角群と Proposition 5.1 の群構造・生成元の像、EHP 完全列の準同型性から Δ は単射である。逆像の符号は規約に依存するが、二重懸垂の二倍が零なので符号を除去できる。',
     ('Toda Proposition 2.6: bracket Hopf consequence', 'nonzero map between infinite cyclic groups is injective', 'signed Delta preimage under injection', 'normalize the signed Hopf value', 'double suspension preserves the zero multiple', 'eliminate the sign of the Hopf value')),
    ('二倍元：Toda bracket の変換', 'Proposition 1.4 の三つの零合成条件を確認し、右からの次数二写像との合成を用いる。続いて Proposition 1.3 の符号付き包含を適用する。',
     ('Toda (2.1): alpha right degree two', 'Toda Proposition 1.4: indexed composition at n=1', 'Toda Proposition 1.3: signed suspension inclusion at n=0')),
    ('二倍元：代表元', '正の stem では Corollary 3.7 を引用する。低次元では (5.1) と二倍が零という仮定から α は零元であり、Proposition 1.2(0) を用いる。両場合を合わせて代表元を得る。',
     ('Toda Corollary 3.7: positive-stem r=2 representative', 'low dimensions: alpha is zero', 'Toda Proposition 1.2(0): low-dimensional zero representative', 'exhaustive positive-integer index cases', 'project the signed representative')),
    ('二倍元：不定性', 'Lemma 1.1 を特殊化し、符号と η₃ による合成後の剰余類を考える。第1項は懸垂した零関係と Lemma 4.5 の単射性で、第2項は η₃ と次数二写像の零合成で消滅する。両項の消滅は任意の元について成立する。',
     ('Toda Lemma 1.1: signed postcomposed bracket coset', 'Toda (2.1): suspend first indeterminacy term', 'Toda (2.1): suspended right factor permits left additivity', 'first indeterminacy: injective suspension kills the term', 'second indeterminacy: zero eta3 degree-two composite', 'both indeterminacy images vanish')),
    ('二倍元：等式の確定', '合成後の集合はただ一つの元から成るため、任意の元と代表元が一致する。両次元の場合で代表元の二倍は零であり、符号を除去できる。',
     ('identify the arbitrary element with the representative', 'representative annihilated by two in both cases', 'eliminate representative sign')),
    ('四倍元と所属群', '(2.1) の右側の加法性によって四倍元が零となる。通常のホモトピー群への所属と区別して、2-primary 成分への所属を導き、(4.3) で定義される Toda の群へ移る。',
     ('Toda Lemma 1.1: ambient sphere group of indexed bracket', 'Toda (2.1): double of the outer composite', 'annihilation by four implies two-primary membership', 'Toda (4.3): two-primary subgroup is contained in Toda group')),
    ('Δ による零関係', 'Proposition 4.2 の記号的な H–Δ 完全列を用いる。Hopf 像は Δ の核に属し、最初の結論を代入して最後の零関係を得る。',
     ('Toda Proposition 4.2: symbolic H-Delta exact window', 'exactness kills the Hopf image', 'substitute Hopf equality under Delta')),
)


def build_standard_web_statement_proof_view(entry):
    """Reconstruct from the canonical current source context, then verify before display."""
    if entry is not LEMMA52:
        raise ValueError('statement outside completed catalog')
    bridge = build_lemma52_closure_bridge()
    scope = lemma52_closure_scope()
    anchor = bridge.registry.assertion(entry.anchor)
    if scope.citing_assertion_id != entry.anchor or anchor.origin is not AssertionOrigin.SOURCE_ARCHIVE:
        raise ValueError('unexpected statement anchor')
    result = reconstruct_lemma52_closure(bridge, scope=scope)
    nodes, rows, roots, citations, count, distinct, givens = _project_verified_forest(result, bridge, scope)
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
    sections = []
    for heading, text, names in _NARRATIVE:
        selected = []
        for name in names:
            matches = tuple(row for row, node in zip(rows, nodes) if node.rule is ProofRule.INFERENCE and node.inference_rule.name == name)
            if len(matches) != 1 or not matches[0].latex:
                raise ValueError('missing or ambiguous narrative anchor: ' + name)
            selected.append(matches[0])
        if heading == '四倍元と所属群':
            four = Relation(Multiple(4, scope.hypotheses[2].element), Zero(), RelationType.ZERO)
            matches = tuple(r for r, s in zip(rows, nodes) if s.conclusion == four)
            if len(matches) != 1 or not matches[0].latex:
                raise ValueError('four-beta proof missing')
            selected.insert(2, matches[0])
        if heading == 'Δ による零関係':
            selected.append(conclusions[-1])
        sections.append(StatementNarrativeSection(heading, text, tuple(selected)))
    return WebStatementProofView(entry, hypotheses, conclusions, citations, tuple(sections), rows,
                                 count, distinct, givens, '正の整数 i', True)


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
