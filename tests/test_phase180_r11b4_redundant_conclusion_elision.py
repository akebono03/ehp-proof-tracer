"""Canonical public cyclic conclusion: preserve proofs and reject unsafe elision."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase171_r20r12_verified_cyclic_narrative import projection
from phase171_r20r13_eta_sentence_layout.projection import _split_outside_math_at_period
from proof import ProofRule, ProofStep
from web_group_proof_common import _group_proof_statement_latex


@pytest.fixture(scope='module')
def canonical():
    import phase165_r52_r3_web_adapter as adapter
    import phase168_r3_41p13_trust_boundary as trust
    from web_group_proof import build_standard_web_group_proof_view
    captures, checks = [], []
    real_web = adapter.build_partial_web_group_proof_view
    verify = trust.verify_proof_tree_for_narrative

    def record_web(result, **kwargs):
        view = real_web(result, **kwargs)
        captures.append((result, kwargs.get('narrative_model'), dict(kwargs)))
        return view

    def record_trust(result, bridge, **kwargs):
        value = verify(result, bridge, **kwargs)
        checks.append(result)
        return value

    with patch.object(adapter, 'build_partial_web_group_proof_view', record_web), \
            patch.object(trust, 'verify_proof_tree_for_narrative', record_trust):
        view = build_standard_web_group_proof_view(n=3, k=3, max_depth=2,
                                                   mode='narrative', citation_source='model')
    assert view.key == 'generic-complete-proof' and len(captures) == len(checks) == 1
    result, model, kwargs = captures[0]
    assert result.status is ProofSearchStatus.COMPLETE and not result.open_goals
    assert len(result.proven_steps) == len(checks[0].proven_steps) == len(model.steps) == 60
    assert all(a is b for a, b in zip(result.proven_steps, checks[0].proven_steps))
    assert len(model.citations) == 11
    root = model.steps[model.root_index]
    structure, = root.premises
    assert type(structure.conclusion) is projection.CyclicStructureStatement
    latex, problem = _group_proof_statement_latex(structure.conclusion)
    assert latex and problem is None and _group_proof_statement_latex(root.conclusion) == (latex, None)
    raw = []

    original = projection.project_owned_redundant_cyclic_conclusion
    def without_elision(lines, passed_model, owners):
        assert passed_model is model
        result = original(lines, passed_model, owners)
        assert result is not None
        projected, updated, ledger = result
        assert projected == projection.project_redundant_cyclic_conclusion(lines, model)
        assert set(updated) | {r.plan.suppressed_index for r in ledger} == set(owners)
        assert not set(updated) & {r.plan.suppressed_index for r in ledger}
        assert len(ledger) == 1
        raw.append(list(lines))
        return lines, dict(owners), ()

    with patch.object(projection, 'project_owned_redundant_cyclic_conclusion', side_effect=without_elision):
        before = render_model_backed_narrative_markdown(result, model)
        assert len(raw) == 1
        before_view = real_web(result, **kwargs)
    return result, model, view, before_view, raw[0], before, latex


def test_exact_public_elision_and_invariants(canonical):
    result, model, view, before_view, raw, before, latex = canonical
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    old = '$' + latex + '$.'
    final = '以上より, ' + old
    before_ref, before_body = before.split('\n証明\n', 1)
    rows = [s for s in before_body.splitlines() if s.strip()]
    summary = projection.verified_order_four_summary(model)
    assert summary is not None
    expected = [old, *_split_outside_math_at_period(summary), final, '□']
    assert rows[-len(expected):] == expected and rows.count(old) == 1
    after = render_model_backed_narrative_markdown(result, model)
    after_ref, after_body = after.split('\n証明\n', 1)
    assert before_ref == after_ref
    assert [s for s in after_body.splitlines() if s.strip()] == [s for s in rows if s != old]
    compact = projection.project_redundant_cyclic_conclusion(raw, model)
    assert compact != raw and projection.project_redundant_cyclic_conclusion(compact, model) == compact
    assert (model.steps, model.citations, model.step_citation_numbers) == (steps, citations, numbers)
    assert all(a is b for a, b in zip(model.steps, steps))
    boundary = next(i for i, line in enumerate(before_view.rendered_lines) if line.kind == 'separator')
    hits = [i for i, line in enumerate(before_view.rendered_lines)
            if i > boundary and line.statement_latex == latex and not line.prefix]
    assert len(hits) == 1
    assert tuple(line for i, line in enumerate(before_view.rendered_lines) if i not in hits) == view.rendered_lines


def test_partial_missing_root_and_open_goals_are_unchanged(canonical):
    _, model, _, _, raw, _, _ = canonical
    for altered in (replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, open_goals=(model.target,)),
                    replace(model, root_index=None)):
        assert projection.project_redundant_cyclic_conclusion(raw, altered) == raw


def test_shared_structure_and_citation_are_unchanged(canonical):
    _, model, _, _, raw, _, _ = canonical
    structure, = model.steps[model.root_index].premises
    index, = [i for i, step in enumerate(model.steps) if step is structure]
    extra = ProofStep('test-only independent consumer', (structure,), ProofRule.INFERENCE)
    shared = replace(model, steps=model.steps + (extra,),
                     step_citation_numbers=model.step_citation_numbers + ((),))
    ns = list(model.step_citation_numbers)
    ns[index] = (model.citations[0].number,)
    cited = replace(model, step_citation_numbers=tuple(ns))
    assert projection.project_redundant_cyclic_conclusion(raw, shared) == raw
    assert projection.project_redundant_cyclic_conclusion(raw, cited) == raw


def test_missing_summary_final_or_ambiguous_line_is_unchanged(canonical):
    _, model, _, _, raw, _, latex = canonical
    old = '$' + latex + '$.'
    start = raw.index(old, raw.index('証明') + 1)
    final = '以上より, ' + old
    for altered in (raw[:start] + [old, ''] + raw[start:],
                    raw[:start+2] + ['別の推論.', ''] + raw[start+2:],
                    [line for line in raw if line != final],
                    [line for line in raw if '短完全列' not in line],
                    raw[:start] + ['[R1]より, ' + old] + raw[start+1:]):
        assert projection.project_redundant_cyclic_conclusion(altered, model) == altered


def test_shared_consumers_and_paragraph_removal_are_used(canonical, monkeypatch):
    from phase178_r17r3_common_renderer import projection as common
    from phase178_r12r2_zero_composition_elision import projection as paragraphs

    _, model, _, _, raw, _, latex = canonical
    original = list(raw)
    root = model.root_index
    structure, = model.steps[root].premises
    index, = [i for i, step in enumerate(model.steps) if step is structure]
    boundary = raw.index('証明')
    pos = raw.index('$' + latex + '$.', boundary + 1)
    real_context = common.graph_context
    real_remove = paragraphs.remove_owned_paragraphs
    contexts, removals = [], []

    def context(lines, passed_model, *, with_dependencies=False):
        assert passed_model is model and with_dependencies is True
        result = real_context(lines, passed_model, with_dependencies=with_dependencies)
        assert result is not None and result[3][index] == {root}
        contexts.append(result)
        return result

    def remove(lines, start, positions):
        assert lines == original and start == boundary and tuple(positions) == (pos,)
        removals.append(tuple(positions))
        return real_remove(lines, start, positions)

    monkeypatch.setattr(common, 'graph_context', context)
    monkeypatch.setattr(paragraphs, 'remove_owned_paragraphs', remove)
    assert projection.project_redundant_cyclic_conclusion(raw, model) == raw[:pos] + raw[pos+2:]
    assert len(contexts) == len(removals) == 1 and raw == original


def test_missing_citation_and_missing_blank_separator_fail_closed(canonical):
    _, model, _, _, raw, _, latex = canonical
    number = next(n for ns in model.step_citation_numbers for n in ns)
    missing = replace(model, citations=tuple(c for c in model.citations if c.number != number))
    assert projection.project_redundant_cyclic_conclusion(raw, missing) == raw
    pos = raw.index('$' + latex + '$.', raw.index('証明') + 1)
    assert raw[pos+1] == ''
    no_separator = raw[:pos+1] + raw[pos+2:]
    assert projection.project_redundant_cyclic_conclusion(no_separator, model) == no_separator
