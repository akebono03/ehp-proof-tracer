"""Common root/hypothesis indices; preserve historical group compatibility."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import (
    ProofSearchStatus, make_partial_proof_result, normalize_proof_result,
)
from phase168_r3_3_proof_narrative_model import build_proof_narrative_model
from phase168_r3_12_body_binding import build_narrative_body_lines
from proof import ProofRule, ProofStep
from statement_proof_scope import StatementProofScope, reconstruct_statement_proof
from tests.test_phase182_r3_statement_scope import A, B, H, catalog, provider


def group_result():
    first = ProofStep(A, (), ProofRule.GIVEN)
    other = ProofStep(B, (), ProofRule.GIVEN)
    last = replace(first)
    return make_partial_proof_result(n=3, k=3, status=ProofSearchStatus.COMPLETE,
                                     proven_steps=(first, other, last), conclusion=A)


@pytest.mark.parametrize('native', (False, True))
def test_complete_group_roots_keep_exact_record_identity(native):
    result = group_result()
    common = normalize_proof_result(result)
    model = build_proof_narrative_model(common if native else result)
    assert model.root_indices == (2,)
    assert model.root_index == 2
    assert model.hypothesis_indices == ()
    assert model.steps[2] is common.roots[0] is result.proven_steps[2]
    assert model.steps[0] is not model.steps[2]
    assert all(a is b for a, b in zip(model.steps, common.recorded_steps))


@pytest.mark.parametrize('goals', ((A,), (A, B)))
@pytest.mark.parametrize('native', (False, True))
def test_scope_uses_same_ordered_index_tuple_for_any_root_count(goals, native):
    task = StatementProofScope('target', (H,), goals)
    result = reconstruct_statement_proof(task, catalog(), provider, return_common=native)
    common = normalize_proof_result(result)
    model = build_proof_narrative_model(result)
    assert model.root_index is None
    assert len(model.root_indices) == len(goals)
    assert tuple(model.steps[i].conclusion for i in model.root_indices) == goals
    assert all(model.steps[i] is step for i, step in zip(model.root_indices, common.roots))
    assert len(model.hypothesis_indices) == 1
    assert model.steps[model.hypothesis_indices[0]] is task.hypothesis_step(H)


@pytest.mark.parametrize('native', (False, True))
def test_partial_keeps_search_record_without_claiming_root(native):
    step = ProofStep(A, (), ProofRule.GIVEN)
    result = make_partial_proof_result(n=3, k=3, status=ProofSearchStatus.PARTIAL,
                                      proven_steps=(step,), open_goals=(B,))
    if native:
        result = normalize_proof_result(result)
    model = build_proof_narrative_model(result)
    assert model.steps == (step,) and model.steps[0] is step
    assert model.root_index is None and model.root_indices == model.hypothesis_indices == ()
    assert model.open_goals == (B,)


def test_native_body_rejects_missing_wrong_or_conflicting_root_indices():
    result = normalize_proof_result(group_result())
    model = build_proof_narrative_model(result)
    for bad in (replace(model, root_indices=()), replace(model, root_indices=(0,)),
                replace(model, root_indices=(2, 0)), replace(model, root_index=None),
                replace(model, hypothesis_indices=(1,))):
        with pytest.raises(ValueError, match='native group model'):
            build_narrative_body_lines(result, bad)


def test_legacy_manual_model_single_root_fallback_is_not_native():
    result = group_result()
    model = build_proof_narrative_model(result)
    old = replace(model, root_indices=())
    assert build_narrative_body_lines(result, old) == build_narrative_body_lines(result, model)
    with pytest.raises(ValueError, match='legacy group root indices disagree'):
        build_narrative_body_lines(result, replace(model, root_indices=(0,)))
