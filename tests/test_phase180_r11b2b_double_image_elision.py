"""R11B2B: actual canonical proof, citation ownership and fail-closed display."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase171_r20r13_eta_sentence_layout import projection
from phase179_r33_common_equality_chain_renderer import projection as chain
from phase178_r17r3_common_renderer.projection import group_emission_owners
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown

RULE = 'substitute independently proved typed suspension image into cited equality'
OLD = (
    r"[R5]より, $2\nu' = \eta_{3}^{3}$.",
    r"[R3]より, $E(\eta_{2})=\eta_{3},\quad E(\eta_{3}^{2})=\eta_{4}^{2},\quad E(\eta_{2}^{3})=\eta_{3}^{3}$.",
    r"$2\nu' = E\left(\eta_{2}^{3}\right)$.",
)
NEW = r"[R3], [R5]より, $2\nu' = E\left(\eta_{2}^{3}\right)$."


@pytest.fixture(scope='module')
def canonical():
    import phase165_r52_r3_web_adapter as adapter
    import phase168_r3_41p13_trust_boundary as trust
    from web_group_proof import build_standard_web_group_proof_view

    captures, checks = [], []
    web = adapter.build_partial_web_group_proof_view
    verify = trust.verify_proof_tree_for_narrative

    def record_web(result, **kwargs):
        view = web(result, **kwargs)
        captures.append((result, kwargs.get('narrative_model')))
        return view

    def record_trust(result, bridge, **kwargs):
        value = verify(result, bridge, **kwargs)
        checks.append(result)
        return value

    with patch.object(adapter, 'build_partial_web_group_proof_view', record_web), \
            patch.object(trust, 'verify_proof_tree_for_narrative', record_trust):
        view = build_standard_web_group_proof_view(
            n=3, k=3, max_depth=2, mode='narrative', citation_source='model')
    assert view.key == 'generic-complete-proof'
    assert len(captures) == len(checks) == 1
    result, model = captures[0]
    assert result.status is ProofSearchStatus.COMPLETE and not result.open_goals
    assert len(result.proven_steps) == len(checks[0].proven_steps) == 60
    assert all(a is b for a,b in zip(result.proven_steps, checks[0].proven_steps))
    assert len(model.citations) == 11
    raw = []

    def without_projection(lines, passed_model, owners):
        assert passed_model is model
        raw.append(list(lines))
        return lines

    with patch.object(chain, 'project_cited_substitution', side_effect=without_projection):
        before = render_model_backed_narrative_markdown(result, model)
    assert len(raw) == 1
    return result, model, raw[0], before


def test_public_exact_display_and_proof_identity(canonical):
    result, model, raw, before = canonical
    identity = tuple(id(s) for s in model.steps)
    provenance = model.citations, model.step_citation_numbers
    after = render_model_backed_narrative_markdown(result, model)
    ref0, body0 = before.split('\n証明\n', 1)
    ref1, body1 = after.split('\n証明\n', 1)
    assert ref0 == ref1
    rows = [s for s in body0.splitlines() if s.strip()]
    # Order-summary protection keeps the three suspension rows separate.
    ungrouped = (OLD[0], r"[R3]より, $E(\eta_{2})=\eta_{3}$.",
                 r"[R3]より, $E(\eta_{3}^{2})=\eta_{4}^{2}$.",
                 r"[R3]より, $E(\eta_{2}^{3})=\eta_{3}^{3}$.", OLD[2])
    assert all(rows.count(s) == 1 for s in ungrouped)
    start = rows.index(OLD[0])
    assert tuple(rows[start:start+5]) == ungrouped
    legacy = [s for s in projection.combine_adjacent_verified_eta_sentences(raw, model) if s.strip()]
    assert all(legacy.count(s) == 1 for s in OLD)
    pos = legacy.index(OLD[0])
    assert tuple(legacy[pos:pos+3]) == OLD
    rows[start:start+5] = [NEW]
    assert [s for s in body1.splitlines() if s.strip()] == rows
    assert body1.count(NEW) == 1
    assert tuple(id(s) for s in model.steps) == identity
    assert provenance == (model.citations, model.step_citation_numbers)
    assert projection.project_cited_double_image(raw, model) != raw
    compact = projection.project_cited_double_image(raw, model)
    assert projection.project_cited_double_image(compact, model) == compact


def test_missing_source_or_incomplete_model_fails_closed(canonical):
    _, model, raw, _ = canonical
    target, = [s for s in model.steps if getattr(s.inference_rule, 'name', None) == RULE]
    literal = target.premises[0]
    index, = [i for i, s in enumerate(model.steps) if s is literal]
    numbers = list(model.step_citation_numbers)
    numbers[index] = ()
    for invalid in (
        replace(model, status=ProofSearchStatus.PARTIAL),
        replace(model, open_goals=(model.target,)),
        replace(model, root_index=None),
        replace(model, step_citation_numbers=tuple(numbers)),
        replace(model, citations=tuple(c for c in model.citations if c.number != 3)),
    ):
        assert projection.project_cited_double_image(raw, invalid) == raw


def test_shared_premise_is_not_removed(canonical):
    _, model, raw, _ = canonical
    target, = [s for s in model.steps if getattr(s.inference_rule, 'name', None) == RULE]
    root = model.steps[model.root_index]
    # Add an independent consumer of the literal in an artificial graph.
    # No mathematical theorem is asserted by this negative display test.
    steps = list(model.steps)
    steps[model.root_index] = replace(root, premises=root.premises + (target.premises[0],))
    altered = replace(model, steps=tuple(steps))
    assert projection.project_cited_double_image(raw, altered) == raw


def test_interrupted_or_ambiguous_display_is_not_rewritten(canonical):
    _, model, raw, _ = canonical
    start = raw.index(OLD[0])
    for altered in (raw[:start+1]+['別の証明ステップ.']+raw[start+1:],
                    raw[:start]+[OLD[0], '']+raw[start:],
                    [s for s in raw if s != OLD[2]]):
        assert projection.project_cited_double_image(altered, model) == altered


@pytest.fixture(scope='module')
def substitution_input(canonical):
    result, model, raw, _ = canonical
    captured = []
    original = chain.project_cited_substitution

    def record(lines, passed, owners):
        assert passed is model and lines == raw
        before = dict(owners)
        out = original(lines, passed, owners)
        captured.append((before, dict(owners), list(out)))
        return out

    with patch.object(chain, 'project_cited_substitution', record), patch.object(
            projection, 'project_cited_double_image', side_effect=AssertionError('legacy path')):
        render_model_backed_narrative_markdown(result, model)
    (snapshot,) = captured
    return model, raw, snapshot


def test_owned_substitution_retains_result_and_following_rows(substitution_input):
    model, raw, (before, after, output) = substitution_input
    assert output == projection.project_cited_double_image(raw, model)
    assert set(before) - set(after) == {44, 47, 52, 53}
    assert after[54] == (before[44][0], NEW)
    assert all(after[i] == (before[i][0]-9, before[i][1]) for i in (58, 59))
    groups = group_emission_owners(after, output)
    assert {i for _, members in groups.values() for i in members} == set(after)
    assert all(output[p] == text for p, (text, _) in groups.items())
    unchanged = dict(after)
    assert chain.project_cited_substitution(output, model, unchanged) == output
    assert unchanged == after


def test_missing_stale_or_ambiguous_substitution_rows_are_rejected(substitution_input):
    model, raw, (before, _, _) = substitution_input
    for i in (44, 47, 52, 53, 54):
        p, text = before[i]
        for bad in ({k:v for k,v in before.items() if k != i},
                    {**before, i:(p+1, text)}, {**before, i:(p, 'wrong')},
                    {**before, -1:(p, text)}):
            original = dict(bad)
            assert chain.project_cited_substitution(raw, model, bad) == raw
            assert bad == original
    assert chain.project_cited_substitution(raw, model, None) == raw


def test_substitution_rejects_independent_consumers_and_missing_sources(substitution_input):
    model, raw, (before, _, _) = substitution_input
    for i in (44, 47, 48, 52, 53):
        steps = list(model.steps)
        root = steps[model.root_index]
        steps[model.root_index] = replace(root, premises=root.premises + (steps[i],))
        altered = replace(model, steps=tuple(steps))
        owners = dict(before)
        assert chain.project_cited_substitution(raw, altered, owners) == raw
        assert owners == before
    for altered in (replace(model, citations=()), replace(model, open_goals=(model.target,)),
                    replace(model, root_index=None), replace(model, status=ProofSearchStatus.PARTIAL)):
        assert chain.project_cited_substitution(raw, altered, dict(before)) == raw
