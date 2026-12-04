"""Synthetic conditional proofs; no mathematical lemma is admitted here."""
from dataclasses import dataclass, replace

import pytest

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import GoalExpansion, RegisteredGoalUnresolved, reconstruct_registered_goal
from phase168_r3_41p13_trust_boundary.verification import UnverifiedProofTree, verify_proof_forest
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep
from statement_proof_scope import StatementProof, StatementProofScope, reconstruct_statement_proof, verify_statement_proof
from unified_statement_registry import AssertionEntry, AssertionKind, LiteratureEntry, ProofStepLink, ReferenceKind, UnifiedStatementRegistry


@dataclass(frozen=True)
class Claim:
    name: str


H, S, A, B = map(Claim, ("local hypothesis", "prior source", "first conclusion", "second conclusion"))


def catalog():
    registry = UnifiedStatementRegistry()
    for ref, pos in (("prior", 1), ("target", 2), ("later", 3)):
        registry.add_reference(LiteratureEntry(ref, ReferenceKind.LEMMA, ref,
            publication_position=pos, publication_order_domain="fixture"))
    registry.add_assertion(AssertionEntry("target", "target", AssertionKind.STATEMENT, Claim("conditional statement")))
    registry.add_assertion(AssertionEntry("source", "prior", AssertionKind.STATEMENT, S))
    source = ProofStep(S, (), ProofRule.GIVEN)
    return RegistryBridgeResult(registry, (), (ProofStepLink("source", step=source),))


def scope():
    return StatementProofScope("target", (H,), (A, B))


def rule(goal, premises, name="synthetic"):
    return InferenceRule(name=name, premise_patterns=tuple(
        PremisePattern(statement_type=Claim, statement_pattern=p) for p in premises),
        conclusion_pattern=goal)


def provider(goal):
    if goal == A:
        return (GoalExpansion(rule(A, (H, S)), (H, S)),)
    if goal == B:
        return (GoalExpansion(rule(B, (A,)), (A,)),)
    return ()


def add_source(bridge, key, ref, value, dependencies=()):
    bridge.registry.add_assertion(AssertionEntry(key, ref, AssertionKind.STATEMENT, value, dependencies=dependencies))
    return replace(bridge, proof_links=bridge.proof_links + (ProofStepLink(key, step=ProofStep(value, (), ProofRule.GIVEN)),))


def test_all_roots_inferred_and_hypothesis_not_given():
    bridge, task = catalog(), scope()
    result = reconstruct_statement_proof(task, bridge, provider)
    assert tuple(r.conclusion for r in result.roots) == (A, B)
    assert all(r.rule is ProofRule.INFERENCE for r in result.roots)
    local, cited = result.roots[0].premises
    assert local.rule is ProofRule.HYPOTHESIS and task.owns_hypothesis(local)
    assert cited is bridge.proof_links[0].step
    assert verify_statement_proof(result, bridge, scope=task) == (3, 1)
    assert len(bridge.proof_links) == 1


def test_no_partial_completion():
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_statement_proof(scope(), catalog(), lambda g: provider(g) if g == A else ())


@pytest.mark.parametrize("bad", [(H,), (A, A), ()])
def test_bad_conclusions_rejected(bad):
    with pytest.raises(ValueError):
        StatementProofScope("target", (H,), bad)


def test_direct_target_given_is_rejected_even_from_prior_reference():
    bridge = add_source(catalog(), "exact-goal", "prior", A)
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_statement_proof(scope(), bridge, lambda _: ())


@pytest.mark.parametrize("ref,deps", [("target", ()), ("later", ()), ("prior", ("target",)), ("prior", ("absent",)), ("prior", ("loop",))])
def test_unsafe_source_rejected(ref, deps):
    if deps == ("loop",):
        bridge = add_source(catalog(), "loop", "prior", Claim("unsafe"), ("other",))
        bridge = add_source(bridge, "other", "prior", Claim("other"), ("loop",))
    else:
        bridge = add_source(catalog(), "loop", ref, Claim("unsafe"), deps)
    assert scope().given_steps(bridge, Claim("unsafe")) == ()


def test_local_hypotheses_cannot_escape_into_other_scope():
    bridge, task = catalog(), scope()
    result = reconstruct_statement_proof(task, bridge, provider)
    foreign = scope()
    with pytest.raises(UnverifiedProofTree, match="HYPOTHESIS"):
        verify_statement_proof(StatementProof(foreign, result.roots), bridge, scope=foreign)
    with pytest.raises(UnverifiedProofTree, match="scope mismatch"):
        verify_statement_proof(result, bridge, scope=foreign)


def test_group_forest_rejects_hypothesis():
    task = scope()
    with pytest.raises(UnverifiedProofTree, match="unsupported"):
        verify_proof_forest((task.hypothesis_step(H),), lambda _: True)


def test_counterfeit_source_and_missing_roots_rejected():
    bridge, task = catalog(), scope()
    result = reconstruct_statement_proof(task, bridge, provider)
    root = result.roots[0]
    fake = replace(root.premises[1])
    with pytest.raises(UnverifiedProofTree, match="GIVEN"):
        verify_statement_proof(StatementProof(task, (replace(root, premises=(root.premises[0], fake)), result.roots[1])), bridge, scope=task)
    with pytest.raises(UnverifiedProofTree, match="missing or extra"):
        verify_statement_proof(StatementProof(task, (root,)), bridge, scope=task)


def test_first_success_and_source_priority():
    bridge, task = catalog(), scope()
    calls = []
    def options(goal):
        calls.append(goal)
        if goal == A:
            return (GoalExpansion(rule(A, (H, S), "first"), (H, S)),
                    GoalExpansion(rule(A, (), "second"), ()))
        return provider(goal)
    result = reconstruct_statement_proof(task, bridge, options)
    assert result.roots[0].inference_rule.name == "first"
    assert H not in calls and S not in calls


def test_scoped_config_cannot_use_group_modes():
    with pytest.raises(ValueError, match="configuration"):
        reconstruct_registered_goal(A, catalog(), "target", provider, statement_scope=scope())


def test_cycle_in_search_fails_closed():
    def cyclic(goal):
        return (GoalExpansion(rule(goal, (goal,)), (goal,)),)
    with pytest.raises(RegisteredGoalUnresolved):
        reconstruct_statement_proof(scope(), catalog(), cyclic)


def test_tampered_inference_is_rejected():
    bridge, task = catalog(), scope()
    result = reconstruct_statement_proof(task, bridge, provider)
    root = replace(result.roots[0], inference_rule=rule(B, (H, S)))
    with pytest.raises(UnverifiedProofTree, match="matching derivation"):
        verify_statement_proof(StatementProof(task, (root, result.roots[1])), bridge, scope=task)
