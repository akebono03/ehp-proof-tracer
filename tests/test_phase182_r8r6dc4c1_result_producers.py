"""Native common result production without changing the existing proof policy."""
from dataclasses import dataclass

import pytest

import phase165_r52_r2_search_adapter as adapter
import statement_proof_scope as statements
from homotopy_groups import TodaPrimaryGroup
from phase165_r3_recursive_search import RegisteredGoalUnresolved
from phase165_r52_partial_proof import (
    PartialProofResult, ProofResult, ProofSearchStatus, normalize_proof_result,
)
from proof import ProofRule, ProofStep
from tests.test_phase182_r3_statement_scope import A, B, H, catalog, provider, scope


@dataclass(frozen=True)
class SyntheticTarget:
    lhs: object


def test_group_producer_constructs_common_before_compatibility(monkeypatch):
    goal = SyntheticTarget(TodaPrimaryGroup(8, 5))
    leaf = ProofStep("observed premise", (), ProofRule.GIVEN)
    root = ProofStep(goal, (), ProofRule.GIVEN)
    seen = []
    original = ProofResult.__post_init__

    def track(result):
        original(result)
        seen.append(result)

    def reconstruct(goal, bridge, cite, provider, *, progress_observer, **kwargs):
        progress_observer("proved", leaf.conclusion, leaf)
        progress_observer("proved", goal, root)
        return root

    monkeypatch.setattr(ProofResult, "__post_init__", track)
    monkeypatch.setattr(adapter, "reconstruct_registered_goal", reconstruct)
    kwargs = dict(n=5, k=3, goal=goal, bridge=object(), citing_assertion_id="target",
                  expansion_provider=lambda _: ())
    legacy = adapter.search_registered_partial_proof(**kwargs)
    produced, = seen
    assert isinstance(legacy, PartialProofResult)
    assert produced.declared_goals == (goal,)
    assert produced.roots[0] is root
    assert legacy.proven_steps is produced.recorded_steps
    assert legacy.conclusion is produced.conclusions[0]
    assert legacy.status is produced.status
    assert produced.recorded_steps == (leaf, root)

    def forbidden(**kwargs):
        pytest.fail("native result must not be constructed via legacy result")

    monkeypatch.setattr(adapter, "make_partial_proof_result", forbidden)
    native = adapter.search_registered_partial_proof(**kwargs, return_common=True)
    assert native is seen[-1]
    assert native.roots[0] is root and native.declared_goals[0] is goal
    assert normalize_proof_result(native) is native


@pytest.mark.parametrize("mode,status", [
    ("missing", ProofSearchStatus.NOT_SEARCHED),
    ("failed", ProofSearchStatus.SEARCH_FAILED),
    ("partial", ProofSearchStatus.PARTIAL),
    ("wrong_target", ProofSearchStatus.PARTIAL),
])
def test_native_group_noncompletion_preserves_state(monkeypatch, mode, status):
    goal = SyntheticTarget(TodaPrimaryGroup(8, 5))
    leaf = ProofStep("known", (), ProofRule.GIVEN)
    wrong = ProofStep(SyntheticTarget(TodaPrimaryGroup(9, 5)), (), ProofRule.GIVEN)

    def reconstruct(goal, bridge, cite, provider, *, progress_observer, **kwargs):
        if mode == "wrong_target":
            progress_observer("proved", wrong.conclusion, wrong)
            return wrong
        if mode == "partial":
            progress_observer("proved", leaf.conclusion, leaf)
            progress_observer("unresolved", "missing", None)
        raise RegisteredGoalUnresolved("not solved")

    monkeypatch.setattr(adapter, "reconstruct_registered_goal", reconstruct)
    kwargs = dict(n=5, k=3, goal=goal, bridge=None if mode == "missing" else object(),
                  citing_assertion_id="target", expansion_provider=lambda _: ())
    native = adapter.search_registered_partial_proof(**kwargs, return_common=True)
    legacy = adapter.search_registered_partial_proof(**kwargs)
    assert native.status is legacy.status is status
    assert native.declared_goals == (goal,)
    assert native.search_request == legacy.target
    assert native.open_goals == legacy.open_goals
    assert native.diagnostics == legacy.diagnostics
    assert tuple(map(id, native.recorded_steps)) == tuple(map(id, legacy.proven_steps))
    assert goal in native.open_goals
    assert not native.roots and not native.conclusions and legacy.conclusion is None


def test_native_group_rejects_unobserved_returned_root(monkeypatch):
    goal = SyntheticTarget(TodaPrimaryGroup(8, 5))
    root = ProofStep(goal, (), ProofRule.GIVEN)
    monkeypatch.setattr(adapter, "reconstruct_registered_goal", lambda *args, **kwargs: root)
    with pytest.raises(ValueError, match="recorded exact conclusion"):
        adapter.search_registered_partial_proof(n=5, k=3, goal=goal, bridge=object(),
            citing_assertion_id="target", expansion_provider=lambda _: (), return_common=True)


def test_statement_producer_builds_common_before_legacy_and_verifies(monkeypatch):
    task, bridge = scope(), catalog()
    seen = []
    checked = []
    original_init = ProofResult.__post_init__
    original_verify = statements.verify_statement_proof

    def track(result):
        original_init(result)
        seen.append(result)

    def verify(result, bridge, *, scope):
        assert result.roots is seen[-1].roots
        assert result is seen[-1]
        assert result.source_scope is scope
        counts = original_verify(result, bridge, scope=scope)
        checked.append(counts)
        return counts

    monkeypatch.setattr(ProofResult, "__post_init__", track)
    monkeypatch.setattr(statements, "verify_statement_proof", verify)
    legacy = statements.reconstruct_statement_proof(task, bridge, provider)
    produced, = seen
    assert isinstance(legacy, statements.StatementProof)
    assert legacy.roots is produced.roots
    assert produced.conclusions is task.conclusions
    assert produced.hypothesis_steps[0] is task.hypothesis_step(H)
    native = statements.reconstruct_statement_proof(task, bridge, provider, return_common=True)
    assert native is seen[-1]
    assert native.declared_goals is task.conclusions
    assert native.conclusions == (A, B)
    assert native.recorded_steps is native.roots
    assert native.hypothesis_steps[0] is task.hypothesis_step(H)
    assert checked == [(3, 1), (3, 1)]
    assert normalize_proof_result(native) is native


def test_native_statement_never_returns_unresolved_or_unverified(monkeypatch):
    task, bridge = scope(), catalog()
    with pytest.raises(RegisteredGoalUnresolved):
        statements.reconstruct_statement_proof(task, bridge, lambda _: (), return_common=True)

    def reject(*args, **kwargs):
        raise ValueError("verification failed")

    monkeypatch.setattr(statements, "verify_statement_proof", reject)
    with pytest.raises(ValueError, match="verification failed"):
        statements.reconstruct_statement_proof(task, bridge, provider, return_common=True)


def test_real_lemma52_native_producer_keeps_four_roots_and_three_hypotheses():
    from phase182_lemma52_closure import (
        build_lemma52_closure_bridge, build_lemma52_closure_provider, lemma52_closure_scope,
    )
    bridge = build_lemma52_closure_bridge()
    task = lemma52_closure_scope()
    native = statements.reconstruct_statement_proof(
        task, bridge, build_lemma52_closure_provider(bridge), return_common=True,
    )
    assert native.status is ProofSearchStatus.COMPLETE
    assert native.source_scope is task
    assert len(native.roots) == 4 and len(native.hypothesis_steps) == 3
    assert native.conclusions is task.conclusions
    assert all(step is task.hypothesis_step(h) for step, h in zip(native.hypothesis_steps, task.hypotheses))
    assert statements.verify_statement_proof(
        statements.StatementProof(task, native.roots), bridge, scope=task,
    ) == (204, 16)
