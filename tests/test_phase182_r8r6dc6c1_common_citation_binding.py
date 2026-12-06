"""Exact citation binding for native completed proofs; preserve old display APIs."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import (
    ProofSearchStatus, make_partial_proof_result, normalize_proof_result,
)
from phase168_r3_3_proof_narrative_model import (
    build_proof_narrative_model, citation_link_matches,
)
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from proof import ProofRule, ProofStep
from statement_proof_scope import reconstruct_statement_proof
from tests.test_phase182_r3_statement_scope import B, S, catalog, provider, rule, scope


def build(result, bridge, linked):
    if linked:
        return build_linked_proof_narrative_model(result, bridge)
    return build_proof_narrative_model(
        result, registry=bridge.registry, proof_links=bridge.proof_links,
    )


@pytest.mark.parametrize("linked", (False, True))
def test_native_complete_does_not_bind_equal_copy(linked):
    bridge = catalog()
    original = bridge.proof_links[0].step
    copy = replace(original)
    assert copy == original and copy is not original
    result = normalize_proof_result(make_partial_proof_result(
        n=3, k=3, status=ProofSearchStatus.COMPLETE,
        proven_steps=(copy,), conclusion=S,
    ))
    assert build(result, bridge, linked).citations == ()
    exact = replace(result, roots=(original,), recorded_steps=(original,))
    model = build(exact, bridge, linked)
    assert model.step_citation_numbers == ((1,),)
    assert model.citations[0].assertion_ids == ("source",)


@pytest.mark.parametrize("linked", (False, True))
def test_exact_link_does_not_leak_to_equal_distinct_node(linked):
    bridge = catalog()
    original = bridge.proof_links[0].step
    copy = replace(original)
    root = ProofStep(B, (original, copy), ProofRule.INFERENCE,
                     inference_rule=rule(B, (S, S)))
    result = normalize_proof_result(make_partial_proof_result(
        n=3, k=3, status=ProofSearchStatus.COMPLETE,
        proven_steps=(original, copy, root), conclusion=B,
    ))
    model = build(result, bridge, linked)
    assert model.step_citation_numbers == ((1,), (), ())
    assert model.citations[0].step_indices == (0,)
    assert model.steps[0] is original and model.steps[1] is copy


@pytest.mark.parametrize("linked", (False, True))
@pytest.mark.parametrize("native,status", (
    (False, ProofSearchStatus.COMPLETE),
    (False, ProofSearchStatus.PARTIAL),
    (True, ProofSearchStatus.PARTIAL),
))
def test_legacy_and_partial_keep_display_compatibility(linked, native, status):
    bridge = catalog()
    copy = replace(bridge.proof_links[0].step)
    result = make_partial_proof_result(
        n=3, k=3, status=status, proven_steps=(copy,),
        conclusion=S if status is ProofSearchStatus.COMPLETE else None,
        open_goals=() if status is ProofSearchStatus.COMPLETE else (B,),
    )
    if native:
        result = normalize_proof_result(result)
    assert build(result, bridge, linked).step_citation_numbers == ((1,),)


@pytest.mark.parametrize("native", (False, True))
def test_scope_rejects_equal_only_screened_link(native):
    bridge, task = catalog(), scope()
    result = reconstruct_statement_proof(task, bridge, provider, return_common=native)
    source = bridge.proof_links[0]
    wrong = replace(source, step=replace(source.step))
    assert not citation_link_matches(result, source.step, wrong)
    assert citation_link_matches(result, source.step, source)
    forged = replace(bridge, proof_links=(wrong,))
    with pytest.raises(ValueError, match="exact screened GIVEN link"):
        build_linked_proof_narrative_model(result, forged)
    assert build_proof_narrative_model(result, registry=bridge.registry,
                                       proof_links=(wrong,)).citations == ()
    assert len(build_linked_proof_narrative_model(result, bridge).citations) == 1
