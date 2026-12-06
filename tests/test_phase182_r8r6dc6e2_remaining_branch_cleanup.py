"""Native ancestry is exact; historical display compatibility stays explicit."""
from dataclasses import replace

import pytest

import phase168_r3_3_proof_narrative_model as narrative
from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from phase165_r52_partial_proof import (
    ProofSearchStatus, make_partial_proof_result, normalize_proof_result,
)
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from proof import InferenceRule, ProofRule, ProofStep
from statement_proof_scope import StatementProof, reconstruct_statement_proof
from tests.test_phase182_r3_statement_scope import B, S, catalog, provider, rule, scope


def equal_only_record():
    bridge = catalog()
    source = bridge.proof_links[0].step
    copied = replace(source)
    assert copied == source and copied is not source
    root = ProofStep(B, (source,), ProofRule.INFERENCE, inference_rule=rule(B, (S,)))
    legacy = make_partial_proof_result(
        n=3, k=3, status=ProofSearchStatus.COMPLETE,
        proven_steps=(copied, root), conclusion=B,
    )
    return legacy, bridge


@pytest.mark.parametrize('linked', (False, True))
def test_native_completed_builder_rejects_equal_only_premise(linked):
    legacy, bridge = equal_only_record()

    def build(result):
        if linked:
            return build_linked_proof_narrative_model(result, bridge)
        return narrative.build_proof_narrative_model(
            result, registry=bridge.registry, proof_links=bridge.proof_links,
        )

    model = build(legacy)
    assert model.root_indices == (1,)
    assert model.step_citation_numbers[0] == (1,)
    with pytest.raises(ValueError, match='missing exact ProofStep premise'):
        build(normalize_proof_result(legacy))


def test_ancestry_prefers_exact_identity_to_equal_twins():
    leaf = ProofStep(S, (), ProofRule.GIVEN)
    twin = replace(leaf)
    root = ProofStep(B, (twin,), ProofRule.INFERENCE, inference_rule=rule(B, (S,)))
    steps = (leaf, twin, root)
    assert narrative.root_ancestor_step_indices(steps, 2, allow_equal=False) == frozenset({1, 2})
    assert narrative.root_ancestor_step_indices(steps, 2) == frozenset({1, 2})


def test_legacy_unique_equal_fallback_remains_unambiguous():
    legacy, _ = equal_only_record()
    leaf, root = legacy.proven_steps
    assert narrative.root_ancestor_step_indices((leaf, root), 1) == frozenset({0, 1})
    with pytest.raises(ValueError, match='missing or ambiguous'):
        narrative.root_ancestor_step_indices((leaf, replace(leaf), root), 2)
    with pytest.raises(ValueError, match='missing exact ProofStep premise'):
        narrative.root_ancestor_step_indices((leaf, root), 1, allow_equal=False)


def test_legacy_scoped_indices_delegate_to_common_projection(monkeypatch):
    task, bridge = scope(), catalog()
    common = reconstruct_statement_proof(task, bridge, provider, return_common=True)
    legacy = StatementProof(task, common.roots)
    steps = narrative.verified_narrative_steps(common)
    real = narrative.narrative_step_indices
    expected = real(common, steps)
    calls = []

    def project(result, nodes):
        calls.append((result, nodes))
        return real(result, nodes)

    monkeypatch.setattr(narrative, 'narrative_step_indices', project)
    assert narrative.scoped_narrative_indices(legacy, steps) == expected
    assert narrative.scoped_narrative_indices(common, steps) == expected
    assert len(calls) == 2
    assert calls[0][0].source_scope is task and calls[1][0] is common
    assert all(nodes is steps for _, nodes in calls)
    assert all(a is b for a, b in zip(calls[0][0].hypothesis_steps, common.hypothesis_steps))


def test_native_renderer_does_not_accept_a_legacy_equal_only_ancestor():
    legacy, bridge = equal_only_record()
    model = build_linked_proof_narrative_model(legacy, bridge)
    with pytest.raises(ValueError, match='missing exact ProofStep premise'):
        render_model_backed_narrative_markdown(normalize_proof_result(legacy), model)


def test_legacy_single_root_render_keeps_old_manual_model_compatibility():
    conclusion = TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(4, 3))
    root = ProofStep(conclusion, (), ProofRule.INFERENCE,
                     inference_rule=InferenceRule(name='display fixture'))
    legacy = make_partial_proof_result(
        n=3, k=1, status=ProofSearchStatus.COMPLETE,
        proven_steps=(root,), conclusion=conclusion,
    )
    model = narrative.build_proof_narrative_model(legacy)
    expected = render_model_backed_narrative_markdown(legacy, model)
    assert render_model_backed_narrative_markdown(legacy, replace(model, root_indices=())) == expected
    assert render_model_backed_narrative_markdown(normalize_proof_result(legacy), model) == expected


@pytest.mark.parametrize('status', (ProofSearchStatus.PARTIAL, ProofSearchStatus.SEARCH_FAILED,
                                    ProofSearchStatus.NOT_SEARCHED))
def test_incomplete_state_validation_and_display_remain_compatible(status):
    legacy = make_partial_proof_result(
        n=3, k=3, status=status, open_goals=('pending',),
        diagnostics=('unresolved',) if status is ProofSearchStatus.SEARCH_FAILED else (),
    )
    native = normalize_proof_result(legacy)
    model = narrative.build_proof_narrative_model(legacy)
    assert render_model_backed_narrative_markdown(legacy, model) == render_model_backed_narrative_markdown(native, model)
    damaged = replace(model, open_goals=())
    with pytest.raises(ValueError, match='partial state must match'):
        render_model_backed_narrative_markdown(legacy, damaged)
    with pytest.raises(ValueError, match='native group model'):
        render_model_backed_narrative_markdown(native, damaged)


def test_navigation_native_equal_only_ancestor_fails_before_db_authentication(monkeypatch):
    import web_prior_group_proof_links as navigation

    bridge = catalog()
    leaf = ProofStep(TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(3, 2)), (), ProofRule.GIVEN)
    root = ProofStep(TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(4, 3)),
                     (leaf,), ProofRule.INFERENCE, inference_rule=InferenceRule(name='fixture'))
    legacy = make_partial_proof_result(
        n=3, k=1, status=ProofSearchStatus.COMPLETE,
        proven_steps=(replace(leaf), root), conclusion=root.conclusion,
    )
    model = narrative.build_proof_narrative_model(legacy)
    calls = []
    real = navigation.root_ancestor_step_indices

    def ancestry(steps, index, *, allow_equal=True):
        calls.append(allow_equal)
        return real(steps, index, allow_equal=allow_equal)

    def forbidden(*args, **kwargs):
        pytest.fail('invalid ancestry reached DB prior authentication')

    monkeypatch.setattr(navigation, 'root_ancestor_step_indices', ancestry)
    monkeypatch.setattr(navigation, 'verified_db_step', forbidden)
    assert navigation.project_prior_group_proof_links(
        normalize_proof_result(legacy), model, screened_bridge=bridge,
    ) == ()
    assert calls == [False]
