"""Read-only adapter between a completed search and its screened statement bridge."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from statement_proof_scope import StatementProof

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r52_partial_proof import PartialProofResult, ProofResult, is_group_proof_result
from phase168_r3_3_proof_narrative_model import ProofNarrativeModel, build_proof_narrative_model
from proof import ProofRule


def build_linked_proof_narrative_model(
    result: PartialProofResult | StatementProof | ProofResult, bridge: RegistryBridgeResult,
) -> ProofNarrativeModel:
    """Project citations only from explicitly linked, used GIVEN steps and rules.

    The caller supplies the same screened bridge used by backward search.
    This adapter never searches for a citation by display text or rule name.
    Both selection and model binding use the same link matching policy.
    """
    from statement_proof_scope import StatementProof, StatementProofScope
    from phase168_r3_3_proof_narrative_model import (
        citation_link_matches, verified_narrative_steps,
    )
    scoped = isinstance(result, StatementProof) or (
        isinstance(result, ProofResult) and isinstance(result.source_scope, StatementProofScope)
    )
    if not scoped and not is_group_proof_result(result):
        raise TypeError("result must be PartialProofResult or a valid ProofResult")
    if not isinstance(bridge, RegistryBridgeResult):
        raise TypeError("bridge must be RegistryBridgeResult")
    steps = verified_narrative_steps(result) if scoped else result.proven_steps
    used_given_steps = tuple(step for step in steps if step.rule is ProofRule.GIVEN)
    selected_links = tuple(
        link for link in bridge.proof_links
        if any(citation_link_matches(result, step, link) for step in used_given_steps)
    )
    if scoped:
        scope = result.source_scope if isinstance(result, ProofResult) else result.scope
        for step in used_given_steps:
            links = tuple(link for link in selected_links if link.step is step)
            if len(links) != 1 or not scope.source_allowed(bridge, links[0].assertion_id):
                raise ValueError("scoped narrative requires an exact screened GIVEN link")
    return build_proof_narrative_model(
        result, registry=bridge.registry, proof_links=selected_links,
    )
