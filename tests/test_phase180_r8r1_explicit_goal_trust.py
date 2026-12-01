"""R8R1: real explicit searches and fail-closed common handoff controls."""

import pytest

import phase165_r54_explicit_web_goal as explicit
import phase168_r3_41p13_trust_boundary as boundary
from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r52_partial_proof import ProofSearchStatus, make_partial_proof_result
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep, Relation
from unified_statement_registry import UnifiedStatementRegistry
from web_group_proof import build_standard_web_group_proof_view


def explicit_goal(n=2):
    return Relation(
        TodaPrimaryGroup(n + 1, n),
        explicit.parse_explicit_free_cyclic_eta_goal(n=n, k=1, generator=f"eta_{n}"),
    )


def complete_result(goal, steps):
    return make_partial_proof_result(
        n=goal.lhs.sphere_dimension, k=1, status=ProofSearchStatus.COMPLETE,
        proven_steps=steps, conclusion=goal,
    )


def install_fake_search(monkeypatch, result, *, send_context=True):
    original = RegistryBridgeResult(UnifiedStatementRegistry(), (), ())
    screened = RegistryBridgeResult(original.registry, (), ())
    monkeypatch.setattr(explicit, "build_shared_typed_bridge", lambda: original)
    calls = []

    def search(**kwargs):
        calls.append(kwargs)
        assert kwargs["bridge"] is original
        if send_context:
            kwargs["context_sink"](screened)
        return result

    monkeypatch.setattr(explicit, "search_shared_group_goal", search)
    return calls, original, screened


@pytest.mark.parametrize("mode", ("narrative", "outline"))
def test_real_explicit_search_crosses_common_verifier(monkeypatch, mode):
    import phase165_r52_r3_web_adapter as adapter

    events = []
    contexts = []
    real_search = explicit.search_shared_group_goal
    real_verify = boundary.verify_proof_tree_for_narrative
    real_adapter = adapter.build_partial_web_group_proof_view

    def search(**kwargs):
        sink = kwargs["context_sink"]

        def capture_context(value):
            contexts.append(value)
            sink(value)

        result = real_search(**dict(kwargs, context_sink=capture_context))
        events.append(("search", result, kwargs))
        return result

    def verify(result, screened, **kwargs):
        assert contexts and screened is contexts[-1]
        counts = real_verify(result, screened, **kwargs)
        events.append(("verify", result, counts))
        return counts

    def render(result, **kwargs):
        events.append(("adapter", result, kwargs))
        return real_adapter(result, **kwargs)

    monkeypatch.setattr(explicit, "search_shared_group_goal", search)
    monkeypatch.setattr(boundary, "verify_proof_tree_for_narrative", verify)
    monkeypatch.setattr(adapter, "build_partial_web_group_proof_view", render)
    view = explicit.build_explicit_free_cyclic_eta_web_view(
        n=2, k=1, generator="eta_2", mode=mode,
    )
    assert [event[0] for event in events] == ["search", "verify", "adapter"]
    searched, verified, rendered = (event[1] for event in events)
    assert searched.status is ProofSearchStatus.COMPLETE
    assert searched.conclusion == explicit_goal()
    assert events[0][2]["group_structure"] == explicit_goal().rhs
    assert verified is rendered
    assert len(searched.proven_steps) == len(verified.proven_steps)
    assert all(a is b for a, b in zip(searched.proven_steps, verified.proven_steps))
    assert events[1][2][0] > 0 and events[1][2][1] > 0
    model = events[2][2]["narrative_model"]
    assert model.steps[model.root_index].rule is ProofRule.INFERENCE
    assert model.steps[model.root_index].conclusion == explicit_goal()
    assert model.citations and not model.open_goals
    assert view.key == "generic-complete-proof" and view.mode == mode
    assert view.rendered_lines and not view.partial_result


def test_standard_route_still_verifies_and_renders(monkeypatch):
    real_verify = boundary.verify_proof_tree_for_narrative
    calls = []

    def verify(result, screened, **kwargs):
        counts = real_verify(result, screened, **kwargs)
        calls.append((result, counts))
        return counts

    monkeypatch.setattr(boundary, "verify_proof_tree_for_narrative", verify)
    view = build_standard_web_group_proof_view(2, 1, mode="narrative")
    assert len(calls) == 1
    assert calls[0][0].conclusion == explicit_goal()
    assert view.key == "generic-complete-proof" and view.rendered_lines


def test_explicit_partial_keeps_exact_requested_goal(monkeypatch):
    goal = explicit_goal(3)
    partial = make_partial_proof_result(
        n=3, k=1, status=ProofSearchStatus.SEARCH_FAILED,
        open_goals=(goal,), diagnostics=("explicit goal unresolved",),
    )
    calls, _, _ = install_fake_search(monkeypatch, partial)

    def unexpected(*args, **kwargs):
        pytest.fail("partial result must not be promoted to verified complete proof")

    monkeypatch.setattr(boundary, "verify_proof_tree_for_narrative", unexpected)
    view = explicit.build_explicit_free_cyclic_eta_web_view(n=3, k=1, generator="eta_3")
    assert len(calls) == 1 and calls[0]["group_structure"] == goal.rhs
    assert view.key == "generic-partial-proof" and view.partial_result
    assert view.rendered_lines


def test_complete_without_screened_context_is_rejected(monkeypatch):
    goal = explicit_goal()
    root = ProofStep(conclusion=goal, premises=(), rule=ProofRule.INFERENCE)
    install_fake_search(monkeypatch, complete_result(goal, (root,)), send_context=False)
    with pytest.raises(boundary.UnverifiedProofTree, match="screened search context"):
        explicit.build_explicit_free_cyclic_eta_web_view(n=2, k=1, generator="eta_2")


@pytest.mark.parametrize("mode", ("narrative", "outline"))
def test_counterfeit_given_cannot_reach_public_renderer(monkeypatch, mode):
    import phase165_r52_r3_web_adapter as adapter

    goal = explicit_goal()
    leaf = ProofStep(conclusion="unregistered source", premises=(), rule=ProofRule.GIVEN)
    rule = InferenceRule(
        name="test-only inference using an unregistered leaf",
        premise_patterns=(PremisePattern(statement_type=str, statement_pattern=leaf.conclusion),),
        conclusion_pattern=goal,
    )
    root = ProofStep(conclusion=goal, premises=(leaf,), rule=ProofRule.INFERENCE, inference_rule=rule)
    install_fake_search(monkeypatch, complete_result(goal, (leaf, root)))

    def unexpected(*args, **kwargs):
        pytest.fail("counterfeit proof reached Web rendering")

    monkeypatch.setattr(adapter, "build_partial_web_group_proof_view", unexpected)
    with pytest.raises(boundary.UnverifiedProofTree, match="GIVEN"):
        explicit.build_explicit_free_cyclic_eta_web_view(n=2, k=1, generator="eta_2", mode=mode)


def test_untyped_inference_cannot_reach_public_renderer(monkeypatch):
    goal = explicit_goal()
    root = ProofStep(conclusion=goal, premises=(), rule=ProofRule.INFERENCE)
    install_fake_search(monkeypatch, complete_result(goal, (root,)))
    with pytest.raises(boundary.UnverifiedProofTree, match="typed rule"):
        explicit.build_explicit_free_cyclic_eta_web_view(n=2, k=1, generator="eta_2")


def test_completed_different_structure_is_not_substituted_for_explicit_goal(monkeypatch):
    goal = explicit_goal(3)
    wrong = Relation(goal.lhs, FiniteCyclicGroup(2, goal.rhs.generator))
    root = ProofStep(conclusion=wrong, premises=(), rule=ProofRule.INFERENCE)
    calls, _, _ = install_fake_search(monkeypatch, complete_result(wrong, (root,)))
    with pytest.raises(boundary.UnverifiedProofTree, match="differs from explicit goal"):
        explicit.build_explicit_free_cyclic_eta_web_view(n=3, k=1, generator="eta_3")
    assert calls[0]["group_structure"] == goal.rhs


def test_trace_keeps_original_search_contract(monkeypatch):
    goal = explicit_goal()
    partial = make_partial_proof_result(
        n=2, k=1, status=ProofSearchStatus.SEARCH_FAILED,
        open_goals=(goal,), diagnostics=("trace unresolved",),
    )
    calls = []

    def search(**kwargs):
        calls.append(kwargs)
        return partial

    def unexpected(*args, **kwargs):
        pytest.fail("trace must not enter the model verification route")

    monkeypatch.setattr(explicit, "search_shared_group_goal", search)
    monkeypatch.setattr(explicit, "build_shared_typed_bridge", unexpected)
    monkeypatch.setattr(boundary, "verify_proof_tree_for_narrative", unexpected)
    view = explicit.build_explicit_free_cyclic_eta_web_view(n=2, k=1, generator="eta_2", mode="trace")
    assert calls == [dict(n=2, k=1, group_structure=goal.rhs)]
    assert view.mode == "trace" and view.rendered_lines == ()
    assert view.partial_result
