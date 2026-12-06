"""Common fixed-source admission and structural source-link guards.

These checks are not a mathematical source certificate.
An absent link can be constructed by the existing screen. A present but
inconsistent link must not be silently replaced by a new GIVEN.
"""
from phase163_r4_registry_bridge import RegistryBridgeResult
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep
from unified_statement_registry import AssertionEntry, AssertionKind, AssertionOrigin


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


def fixed_source_reference_allows(
    bridge: RegistryBridgeResult,
    assertion_id: str,
    *,
    citing_assertion_id: str | None,
    exclude_citing_reference: bool = False,
) -> bool:
    """Check fixed-source position without inventing a target position.

    Whole-reference exclusion is used for a proof of the cited statement
    itself. Component-level prior citation is otherwise governed by the
    existing publication-order comparator. An unpositioned target requires
    an independently positioned source, not an invented target citation.
    """
    from phase166_r3c_publication_order import precedes_citing_assertion

    assertion = bridge.registry.assertion(assertion_id)
    if assertion.origin is not AssertionOrigin.FIXED_STATEMENT:
        return False
    if citing_assertion_id is None:
        return bridge.registry.reference(assertion.reference_id).publication_position is not None
    if exclude_citing_reference:
        anchor = bridge.registry.assertion(citing_assertion_id)
        target_ref = bridge.registry.reference(anchor.reference_id)
        source_ref = bridge.registry.reference(assertion.reference_id)
        if (assertion.reference_id == anchor.reference_id
                or (source_ref.locator == target_ref.locator
                    and source_ref.publication_order_domain == target_ref.publication_order_domain)):
            return False
    return precedes_citing_assertion(bridge, assertion_id, citing_assertion_id)


def source_group_subject(statement: object) -> object | None:
    """Preserve the existing group/left-hand-side extraction for derived goals."""
    from homotopy_groups import TodaPrimaryGroupZeroStatement
    from proof import Relation

    if isinstance(statement, TodaPrimaryGroupZeroStatement):
        return statement.group
    if isinstance(statement, Relation):
        return statement.lhs
    return None


def derived_source_target_allows(content: object, *, goal: object) -> bool:
    """Exclude the exact derived goal and its existing same-subject claims."""
    subject = source_group_subject(content)
    return (content != goal
            and not (subject is not None and subject == source_group_subject(goal)))


def screenable_fixed_source(
    bridge: RegistryBridgeResult,
    assertion: AssertionEntry,
    *,
    goal: object,
    citing_assertion_id: str | None = None,
    required_locator: str | None = None,
) -> bool:
    """Common admission for the source screens that may materialize GIVEN links.

    Explicitly linked scoped proofs retain their own metadata and dependency
    policy; this is the admission gate for reviewed mathematical source types.
    A schema candidate must pass the same guards before suppressing a leaf.
    No source link is created here; the caller keeps its original construction
    and deduplication policy.
    """
    from phase180_dependency_integrity import dependency_integrity_allows
    from phase180_mathematical_statement_eligibility import mathematical_statement_allows
    from phase180_same_target_group_policy import same_target_group_allows

    if (assertion.origin is not AssertionOrigin.FIXED_STATEMENT
            or assertion.kind not in (AssertionKind.STATEMENT, AssertionKind.DEFINITION)):
        return False
    if (required_locator is not None
            and bridge.registry.reference(assertion.reference_id).locator != required_locator):
        return False
    if not mathematical_statement_allows(assertion.content):
        return False
    if type(assertion.content) is type(goal) and assertion.content == goal:
        return False
    if not same_target_group_allows(assertion.content, goal=goal):
        return False
    if not fixed_source_reference_allows(
        bridge, assertion.assertion_id, citing_assertion_id=citing_assertion_id,
    ):
        return False
    if citing_assertion_id is None and not derived_source_target_allows(assertion.content, goal=goal):
        return False
    if not source_link_integrity_allows(bridge, assertion):
        return False
    return dependency_integrity_allows(
        bridge, assertion, goal=goal, citing_assertion_id=citing_assertion_id,
    )
