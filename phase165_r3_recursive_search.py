"""Shared backward search, with direct typed-reference registry lookup.

The legacy caller remains supported. New typed-reference calls require an exact
registered assertion and an exact linked ProofStep, but no independent approval.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import partial
from typing import Callable

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r2_registry_lookup import find_eligible_goal_candidates, linked_fixed_given_steps
from phase164_r8_proofstep_factory import first_matching_inference_step
from proof import ProofStep, ProofRule
from phase165_r6_2_r4_r8_dedup import append_unique_verified_derivation
from statement_proof_scope import StatementProofScope


class RegisteredGoalUnresolved(ValueError):
    """The requested proof is not established under the active search gates."""


@dataclass(frozen=True)
class GoalExpansion:
    rule: object
    subgoals: tuple[object, ...]


@dataclass(frozen=True)
class SourceBoundGoal:
    """Require an inferred conclusion derived from this specific cited source.

    This is a search obligation, not a mathematical assertion or a GIVEN leaf.
    The returned ProofStep has the ordinary conclusion type, not this wrapper.
    """
    conclusion: object
    source: object


def _typed_reference_steps(bridge: RegistryBridgeResult, goal: object) -> tuple[ProofStep, ...]:
    """Read exact existing fixed GIVEN links from the supplied registry."""
    return linked_fixed_given_steps(bridge, goal)


def registered_source_steps(
    bridge: RegistryBridgeResult,
    goal: object,
    citing_assertion_id: str,
    *,
    lookup_mode: str,
    verified_assertion_ids: tuple[str, ...] = (),
) -> tuple[ProofStep, ...]:
    """Use one unscoped source lookup for search and contradiction checks.

    Legacy eligibility and the three typed modes keep their own existing
    admission rules. This function neither adopts DB evidence nor resolves
    ambiguity. Scoped callers instead bind their existing scope.given_steps.
    """
    if lookup_mode == "typed_reference_publication":
        from phase166_r3c_publication_order import precedes_citing_assertion
        return linked_fixed_given_steps(
            bridge, goal,
            source_allowed=lambda assertion_id: precedes_citing_assertion(
                bridge, assertion_id, citing_assertion_id,
            ),
            invalid_message="ordered reference has inconsistent ProofStep",
        )
    if lookup_mode == "typed_reference_ordered":
        from phase165_r52_r15_ordered_citation import ordered_typed_reference_steps
        return ordered_typed_reference_steps(
            bridge, goal, citing_assertion_id,
            verified_assertion_ids=verified_assertion_ids,
        )
    if lookup_mode == "typed_reference":
        return _typed_reference_steps(bridge, goal)
    if lookup_mode != "legacy":
        raise ValueError("unknown lookup mode")
    candidates = find_eligible_goal_candidates(
        bridge, goal, citing_assertion_id,
        verified_assertion_ids=verified_assertion_ids,
    )
    return tuple(x.proof_step for x in candidates if x.proof_step is not None)


def reconstruct_registered_goal(
    goal: object,
    bridge: RegistryBridgeResult,
    citing_assertion_id: str,
    expansion_provider: Callable[[object], tuple[GoalExpansion, ...]],
    *,
    verified_assertion_ids: tuple[str, ...] = (),
    lookup_mode: str = "legacy",
    progress_observer: Callable[[str, object, ProofStep | None], None] | None = None,
    completed_internal_proofs: tuple = (),
    statement_scope: StatementProofScope | None = None,
) -> ProofStep:
    """Return the first completed, checked proof in deterministic proposal order.

    Existing citation gates and scoped obligations are unchanged. Distinct
    eligible direct reference links remain ambiguous and fail closed.
    Statement scopes admit only their own hypotheses and screened fixed sources.
    """
    if not isinstance(bridge, RegistryBridgeResult):
        raise TypeError("bridge must be RegistryBridgeResult")
    if not callable(expansion_provider):
        raise TypeError("expansion_provider must be callable")
    if not isinstance(verified_assertion_ids, tuple):
        raise TypeError("verified_assertion_ids must be a tuple")
    if lookup_mode not in ("legacy", "typed_reference", "typed_reference_ordered", "typed_reference_publication"):
        raise ValueError("unknown lookup mode")
    if progress_observer is not None and not callable(progress_observer):
        raise TypeError("progress_observer must be callable or None")
    bridge.registry.assertion(citing_assertion_id)
    if statement_scope is not None:
        if not isinstance(statement_scope, StatementProofScope):
            raise TypeError("statement_scope must be StatementProofScope")
        statement_scope.validate(bridge)
        if (lookup_mode != "typed_reference_publication" or verified_assertion_ids
                or completed_internal_proofs or citing_assertion_id != statement_scope.citing_assertion_id
                or not statement_scope.is_conclusion(goal)):
            raise ValueError("invalid scoped search configuration")
    # Bind the existing evidence policy once per search. The recursive engine
    # only needs leaf lookup and the permitted prior-evidence capabilities.
    typed_lookup = lookup_mode != "legacy"
    allow_unscoped_prior = statement_scope is None
    allow_db_prior = allow_unscoped_prior and typed_lookup
    allow_prior_alias = allow_unscoped_prior and lookup_mode == "typed_reference_publication"
    require_bound_given = not allow_unscoped_prior
    if statement_scope is None:
        hypothesis_step = None
        source_steps = partial(
            registered_source_steps, bridge,
            citing_assertion_id=citing_assertion_id,
            lookup_mode=lookup_mode,
            verified_assertion_ids=verified_assertion_ids,
        )
    else:
        hypothesis_step = statement_scope.hypothesis_step
        source_steps = partial(statement_scope.given_steps, bridge)
    active: list[object] = []
    solved: list[tuple[object, ProofStep]] = []

    def report(kind: str, target: object, step: ProofStep | None = None) -> None:
        if progress_observer is not None:
            progress_observer(kind, target, step)

    def accept(target: object, step: ProofStep) -> ProofStep:
        solved.append((target, step))
        report("proved", target, step)
        return step

    from phase176_r3r46r1_prior_group_availability.pruning import contradiction_witness

    def contradicted(target: object) -> bool:
        if not allow_unscoped_prior:
            # The group-specific pruning gate has not been reviewed for scopes.
            return False
        return contradiction_witness(
            target, bridge=bridge, citing_id=citing_assertion_id,
            lookup_mode=lookup_mode, verified_assertion_ids=verified_assertion_ids,
            proof_target=goal, solved=tuple(solved),
            completed_internal_proofs=completed_internal_proofs,
        ) is not None

    def resolve(target: object) -> ProofStep:
        for earlier, step in solved:
            if type(earlier) is type(target) and earlier == target:
                return step
        if any(type(earlier) is type(target) and earlier == target for earlier in active):
            report("unresolved", target)
            raise RegisteredGoalUnresolved("cyclic proof dependency")
        active.append(target)
        try:
            bound = isinstance(target, SourceBoundGoal)
            actual = target.conclusion if bound else target
            if bound:
                # A scoped obligation MUST derive its conclusion by inference
                # using the cited source. Never reuse a direct GIVEN or alias.
                options = []
            else:
                if hypothesis_step is not None:
                    hypothesis = hypothesis_step(target)
                    if hypothesis is not None:
                        return accept(target, hypothesis)
                options = list(source_steps(target))
            # R10E4: earlier DB results may be adopted premises; do not
            # manufacture a Toda citation from a database result.
            if allow_db_prior and not bound and not options:
                from phase169_r10e4_ordered_db_prior.db_prior import admitted_db_step
                db_step = admitted_db_step(actual, proof_target=goal, bridge=bridge)
                if db_step is not None:
                    options.append(db_step)
            # Multiple direct source links are a citation ambiguity, not
            # multiple inference proofs. Keep that separate gate fail-closed.
            if len(options) > 1:
                report("unresolved", target)
                raise RegisteredGoalUnresolved(
                    f"ambiguous registered direct references for {target!r}, found {len(options)}"
                )
            if not bound and typed_lookup and options:
                return accept(target, options[0])
            if allow_prior_alias and not bound and not options:
                from phase169_r3n_prior_result_alias import resolve_prior_result_alias_step
                alias_step = resolve_prior_result_alias_step(
                    target, bridge, citing_assertion_id,
                )
                if alias_step is not None:
                    for prior_step in alias_step.premises:
                        report("proved", prior_step.conclusion, prior_step)
                    return accept(target, alias_step)
            if not bound and completed_internal_proofs:
                from phase165_r52_r17_internal_dependency import find_reusable_internal_proof
                internal = find_reusable_internal_proof(target, goal, completed_internal_proofs)
                if internal is not None:
                    return accept(target, internal)
            if not bound and options:
                return accept(target, options[0])
            # Reject an impossible unproved zero obligation before its Provider.
            if contradicted(target):
                raise RegisteredGoalUnresolved("zero goal contradicted by eligible nonzero evidence")
            expansions = expansion_provider(actual)
            if not isinstance(expansions, tuple):
                raise TypeError("expansion provider must return a tuple")
            for expansion in expansions:
                if not isinstance(expansion, GoalExpansion):
                    raise TypeError("invalid inference expansion")
                if bound and expansion.subgoals != (target.source,):
                    continue
                # Preflight all immediate zero obligations before visiting any.
                if any(contradicted(child) for child in expansion.subgoals):
                    continue
                try:
                    premises = tuple(resolve(child) for child in expansion.subgoals)
                except RegisteredGoalUnresolved:
                    continue
                if require_bound_given and bound and any(
                    p.rule is not ProofRule.GIVEN for p in premises
                ):
                    continue
                step = first_matching_inference_step(expansion.rule, premises, actual)
                if step is not None:
                    # Keep the existing certified-derivation entry point.
                    # The list is empty here; the first accepted proof wins.
                    append_unique_verified_derivation(options, step)
                    return accept(target, options[0])
            report("unresolved", target)
            raise RegisteredGoalUnresolved(
                f"expected a verified registered derivation for {target!r}, found 0"
            )
        finally:
            active.pop()

    return resolve(goal)
