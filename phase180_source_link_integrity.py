"""Common structural source-link guard for the two active source screens.

This is not a mathematical source certificate or a chronology judgment.
An absent link can be constructed by the existing screen. A present but
inconsistent link must not be silently replaced by a new GIVEN.
"""
from phase163_r4_registry_bridge import RegistryBridgeResult
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep
from unified_statement_registry import AssertionEntry


def source_link_integrity_allows(
    bridge: RegistryBridgeResult, assertion: AssertionEntry,
) -> bool:
    """Require source identity, a consistent GIVEN and exact citation locator."""
    reference = bridge.registry.reference(assertion.reference_id)
    if not isinstance(reference.source_id, str) or not reference.source_id.strip():
        return False
    if not isinstance(reference.locator, str) or not reference.locator.strip():
        return False
    links = tuple(link for link in bridge.proof_links
                  if link.assertion_id == assertion.assertion_id)
    if not links:
        return True
    if len(links) != 1:
        return False
    step = links[0].step
    if not (
        isinstance(step, ProofStep)
        and step.rule is ProofRule.GIVEN
        and not step.premises
        and type(step.conclusion) is type(assertion.content)
        and step.conclusion == assertion.content
    ):
        return False
    rule = step.inference_rule
    if rule is None:
        return True
    if not isinstance(rule, InferenceRule):
        return False
    citation = rule.literature_reference
    if citation is None:
        return True
    return (
        isinstance(citation, LiteratureReference)
        and isinstance(citation.locator, str)
        and citation.locator == reference.locator
    )
