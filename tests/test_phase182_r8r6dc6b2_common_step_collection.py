"""Common step collection must preserve records, identities and guarded evidence."""
from dataclasses import replace

import pytest

import phase168_r3_3_proof_narrative_model as narrative
from phase165_r52_partial_proof import (
    ProofResult, ProofSearchStatus, make_partial_proof_result, normalize_proof_result,
)
from proof import ProofRule, ProofStep
from statement_proof_scope import StatementProof, StatementProofScope, reconstruct_statement_proof
from tests.test_phase182_r3_statement_scope import A, B, H, Claim, catalog, provider, rule


@pytest.mark.parametrize("native", (False, True))
@pytest.mark.parametrize("status", (ProofSearchStatus.COMPLETE, ProofSearchStatus.PARTIAL,
                                    ProofSearchStatus.SEARCH_FAILED))
def test_ordered_record_preserved_even_with_equal_copies_and_unrelated_nodes(native, status):
    first = ProofStep(A, (), ProofRule.GIVEN)
    unrelated = ProofStep(B, (), ProofRule.GIVEN)
    equal_copy = replace(first)
    record = (first, unrelated, equal_copy)
    options = dict(conclusion=A) if status is ProofSearchStatus.COMPLETE else dict(open_goals=(B,))
    if status is ProofSearchStatus.SEARCH_FAILED:
        options["diagnostics"] = ("unresolved",)
    legacy = make_partial_proof_result(n=3, k=3, status=status, proven_steps=record, **options)
    result = normalize_proof_result(legacy) if native else legacy
    nodes = narrative.verified_narrative_steps(result)
    assert tuple(map(id, nodes)) == tuple(map(id, record))
    model = narrative.build_proof_narrative_model(result)
    assert tuple(map(id, model.steps)) == tuple(map(id, record))
    assert model.root_indices == ((2,) if status is ProofSearchStatus.COMPLETE else ())


@pytest.mark.parametrize("native", (False, True))
def test_root_record_expands_exact_forest_and_retains_unused_hypothesis(native):
    unused = Claim("unused hypothesis")
    task = StatementProofScope("target", (H, unused), (A, B))
    result = reconstruct_statement_proof(task, catalog(), provider, return_common=True)
    supplied = result if native else StatementProof(task, result.roots)
    nodes = narrative.verified_narrative_steps(supplied)
    expected = []
    seen = set()

    def visit(step):
        if id(step) in seen:
            return
        for premise in step.premises:
            visit(premise)
        seen.add(id(step))
        expected.append(step)

    for root in result.roots + result.hypothesis_steps:
        visit(root)
    assert tuple(map(id, nodes)) == tuple(map(id, expected))
    assert nodes[-1] is task.hypothesis_step(unused)
    assert len(nodes) == len(set(map(id, nodes)))
    assert tuple(map(id, narrative.build_proof_narrative_model(supplied).steps)) == tuple(map(id, nodes))


def test_both_legacy_builders_pass_normalized_result_to_same_collector(monkeypatch):
    actual = narrative.verified_narrative_steps
    supplied = []

    def collect(result):
        assert isinstance(result, ProofResult)
        supplied.append(result)
        return actual(result)

    monkeypatch.setattr(narrative, "verified_narrative_steps", collect)
    step = ProofStep(A, (), ProofRule.GIVEN)
    group = make_partial_proof_result(n=3, k=3, status=ProofSearchStatus.COMPLETE,
                                      proven_steps=(step,), conclusion=A)
    task = StatementProofScope("target", (H,), (A, B))
    statement = reconstruct_statement_proof(task, catalog(), provider)
    narrative.build_proof_narrative_model(group)
    narrative.build_proof_narrative_model(statement)
    assert len(supplied) == 2
    assert supplied[0].recorded_steps is group.proven_steps
    assert supplied[1].recorded_steps is statement.roots


def test_invalid_root_record_is_not_silently_ignored():
    task = StatementProofScope("target", (H,), (A, B))
    result = reconstruct_statement_proof(task, catalog(), provider, return_common=True)
    bad = replace(result, recorded_steps=result.roots + (ProofStep(A, (), ProofRule.GIVEN),))
    with pytest.raises(ValueError, match="exact conclusion roots"):
        narrative.verified_narrative_steps(bad)


def test_cycle_in_root_record_fails_closed_without_inference_replay():
    task = StatementProofScope("target", (H,), (A,))
    root = ProofStep(A, (), ProofRule.INFERENCE, inference_rule=rule(A, (A,)))
    object.__setattr__(root, "premises", (root,))
    common = ProofResult(status=ProofSearchStatus.COMPLETE, declared_goals=(A,),
                         hypothesis_steps=(task.hypothesis_step(H),), conclusions=(A,),
                         roots=(root,), recorded_steps=(root,), source_scope=task)
    with pytest.raises(ValueError, match="cyclic proof ancestry"):
        narrative.verified_narrative_steps(common)


def test_real_abstract_tree_merge_retains_record_and_exact_guarded_ancestry(monkeypatch):
    from phase165_r52_r9_shared_math import build_shared_typed_bridge
    from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
    from phase173_r4_r15r8_public_abstract_sidecar.attach import attach_certified_abstract_structure
    from phase173_r4_r15r16r3_staged_guard_fix import tree_adapter

    bridge = build_shared_typed_bridge()
    goal = exact_prior_database_result(4, 31)
    base = make_partial_proof_result(n=4, k=31, status=ProofSearchStatus.SEARCH_FAILED,
                                     open_goals=(goal,), diagnostics=("named goal unresolved",))
    result = attach_certified_abstract_structure(base, n=4, k=31, goal=goal, bridge=bridge)
    assert result.abstract_structure is not None
    root = result.abstract_structure.proof_step
    original = tree_adapter.verified_tree_postorder
    ancestry = original(root)
    # Include one exact existing leaf and a separate equal copy in the record.
    leaf = ancestry[0]
    record = (leaf, replace(leaf))
    legacy = replace(result, proven_steps=record)
    common = normalize_proof_result(legacy)
    calls = []

    def guarded(supplied):
        calls.append(supplied)
        return original(supplied)

    monkeypatch.setattr(tree_adapter, "verified_tree_postorder", guarded)
    nodes = narrative.verified_narrative_steps(common)
    assert len(calls) == 1 and calls[0] is root
    expected = record + tuple(step for step in ancestry if all(step is not prior for prior in record))
    assert tuple(map(id, nodes)) == tuple(map(id, expected))
    assert nodes[-1] is root
    assert not common.roots and common.open_goals == (goal,)

    def reject(supplied):
        raise ValueError("unverified inference guard in proof ancestry")

    monkeypatch.setattr(tree_adapter, "verified_tree_postorder", reject)
    with pytest.raises(ValueError, match="unverified inference guard"):
        narrative.verified_narrative_steps(common)
