"""Phase 180 R11B2A: exclusive display chain and canonical Web proof."""
from __future__ import annotations

from unittest.mock import patch

import pytest

from phase172_r3_hopf_chain_display.projection import _compact_source_premises


@pytest.fixture
def exclusive_chain():
    # 1/2/3: cited premises; 4/5/6: support; 7: retained image; 8: root.
    return {1: {4}, 2: {5}, 3: {5}, 4: {6}, 5: {6}, 6: {7}, 7: {8}}


def test_exclusive_chain_hides_all_three_cited_premises(exclusive_chain):
    candidates = frozenset({1, 2, 3})
    assert _compact_source_premises(
        candidates, frozenset({4, 5, 6}), 7, 8,
        tuple(range(1, 9)), exclusive_chain.__getitem__,
    ) == candidates


@pytest.mark.parametrize('shared', [1, 2, 3, 4, 5, 6])
def test_external_consumer_keeps_all_three_lines(exclusive_chain, shared):
    exclusive_chain[shared].add(8)
    assert _compact_source_premises(
        frozenset({1, 2, 3}), frozenset({4, 5, 6}), 7, 8,
        tuple(range(1, 9)), exclusive_chain.__getitem__,
    ) == frozenset()


@pytest.mark.parametrize('order,root', [((1, 2, 4, 5, 6, 7, 8), 8),
                                       ((1, 2, 7, 3, 4, 5, 6, 8), 8),
                                       (tuple(range(1, 9)), 2)])
def test_missing_late_or_root_premise_is_not_hidden(exclusive_chain, order, root):
    assert _compact_source_premises(
        frozenset({1, 2, 3}), frozenset({4, 5, 6}), 7, root,
        order, exclusive_chain.__getitem__,
    ) == frozenset()


def test_canonical_public_hopf_chain_uses_one_final_image():
    import phase165_r52_r3_web_adapter as adapter
    import phase168_r3_41p13_trust_boundary as trust
    from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
    from web_group_proof import build_standard_web_group_proof_view

    captures, checks = [], []
    real_web = adapter.build_partial_web_group_proof_view
    real_verify = trust.verify_proof_tree_for_narrative

    def record_web(result, **kwargs):
        view = real_web(result, **kwargs)
        captures.append((result, kwargs.get('narrative_model')))
        return view

    def record_verify(result, bridge, **kwargs):
        value = real_verify(result, bridge, **kwargs)
        checks.append(result)
        return value

    with patch.object(adapter, 'build_partial_web_group_proof_view', record_web), \
            patch.object(trust, 'verify_proof_tree_for_narrative', record_verify):
        view = build_standard_web_group_proof_view(
            n=3, k=3, max_depth=2, mode='narrative', citation_source='model',
        )
    assert view.key == 'generic-complete-proof'
    assert len(captures) == len(checks) == 1
    result, model = captures[0]
    assert model is not None and not result.open_goals
    assert len(checks[0].proven_steps) == len(result.proven_steps)
    assert all(a is b for a, b in zip(checks[0].proven_steps, result.proven_steps))
    before = (model.steps, model.citations, model.step_citation_numbers)
    text = render_model_backed_narrative_markdown(result, model)
    reference, body = text.split('\n証明\n', 1)
    for tag in ('[R3] Chapter V, i).', '[R4] Proposition 2.2.', '[R5] (5.3).'):
        assert tag in reference
    assert r'[R3]より, $E(\eta_{5})=\eta_{6}$.' not in body
    assert r"[R4]より, $H\left(\nu'E\eta_{5}\right) = H\left(\nu'\right)E\eta_{5}$." not in body
    assert r"[R4]より, $H\left(\nu' \circ E\eta_{5}\right) = H\left(\nu'\right) \circ E\eta_{5}$." not in body
    assert r"[R5]より, $H\left(\nu'\right) = \eta_{5}$." not in body
    final = r"[R3], [R4], [R5]より, $H\left(\nu' \circ \eta_{6}\right) = \eta_{5}^{2}$."
    assert body.count(final) == 1
    assert body.rstrip().endswith('□')
    assert before == (model.steps, model.citations, model.step_citation_numbers)
