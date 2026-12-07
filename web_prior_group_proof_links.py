"""Project browsing links from an already verified canonical proof model.

This is not a proof verifier or an authority to complete a group. Call only
with the original result and screened bridge after the canonical trust gate.
No destination proof is searched, expanded, or constructed here.
"""
from __future__ import annotations

from dataclasses import dataclass

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r52_partial_proof import PartialProofResult, ProofResult, ProofSearchStatus, is_group_proof_result
from phase168_r3_3_proof_narrative_model import (
    ProofNarrativeModel,
    root_ancestor_step_indices,
)
from phase168_r3_12_body_binding import validate_narrative_model
from phase169_r10e4_ordered_db_prior.db_prior import (
    group_coordinates,
    verified_db_step,
)
from web_completed_group_catalog import find_completed_group


@dataclass(frozen=True)
class PriorGroupProofLink:
    """Navigation metadata, not a proof step or transferable certificate."""

    citation_number: int
    step_index: int
    n: int
    k: int


def project_prior_group_proof_links(
    result: PartialProofResult | ProofResult,
    model: ProofNarrativeModel,
    *,
    screened_bridge: RegistryBridgeResult,
) -> tuple[PriorGroupProofLink, ...]:
    """Select only measured, exact, cited prior-DB leaves of a complete root.

    Catalog membership records historical completion; the destination must
    still be searched and verified through the ordinary Web route when opened.
    Shared structural validation is not DB authentication. Malformed citation
    bindings fail closed before any navigation-specific source checks.
    """
    if not is_group_proof_result(result):
        raise TypeError("result must be PartialProofResult or a single-group ProofResult")
    if not isinstance(model, ProofNarrativeModel):
        raise TypeError("model must be ProofNarrativeModel")
    if not isinstance(screened_bridge, RegistryBridgeResult):
        raise TypeError("screened_bridge must be RegistryBridgeResult")
    if (result.status is not ProofSearchStatus.COMPLETE
            or model.status is not ProofSearchStatus.COMPLETE
            or result.open_goals or model.open_goals
            or result.abstract_structure is not None
            or model.abstract_structure is not None):
        return ()
    try:
        roots, _ = validate_narrative_model(result, model)
    except (TypeError, ValueError, KeyError):
        return ()
    if len(roots) != 1:
        return ()
    root = roots[0]
    # Legacy body models permit value-based display compatibility. Navigation
    # requires the exact recorded steps and a matching target and conclusion.
    if isinstance(result, PartialProofResult) and (
            model.target != result.target
            or len(model.steps) != len(result.proven_steps)
            or any(a is not b for a, b in zip(model.steps, result.proven_steps))
            or model.steps[root].conclusion != result.conclusion):
        return ()
    target = group_coordinates(result.conclusion)
    if target != (result.target.sphere_dimension,
                  result.target.group_dimension - result.target.sphere_dimension):
        return ()
    try:
        scope = root_ancestor_step_indices(
            model.steps, root, allow_equal=isinstance(result, PartialProofResult),
        )
    except ValueError:
        return ()
    # Navigation anchors retain the original ordered numbering contract.
    if tuple(citation.number for citation in model.citations) != tuple(range(1, len(model.citations) + 1)):
        return ()
    links = []
    for citation in model.citations:
        indices = citation.step_indices
        if not indices or any(index not in scope for index in indices):
            continue
        for index in indices:
            if index == root:
                continue
            step = model.steps[index]
            coord = group_coordinates(step.conclusion)
            if coord is None or coord == target or find_completed_group(*coord) is None:
                continue
            rule = step.inference_rule
            if rule is None or rule.literature_reference != citation.reference:
                continue
            if not verified_db_step(step, proof_target=result.conclusion,
                                    bridge=screened_bridge):
                continue
            links.append(PriorGroupProofLink(citation.number, index, *coord))
    return tuple(links)
