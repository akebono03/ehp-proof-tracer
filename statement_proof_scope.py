"""Scoped conditional statement proofs on the existing recursive search.

Only trusted application code may construct a scope/provider. This is not a
certificate for arbitrary caller-defined mathematical inference rules.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from phase163_r4_registry_bridge import RegistryBridgeResult
from phase166_r3c_publication_order import precedes_citing_assertion
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep
from unified_statement_registry import AssertionOrigin


def same_statement(a, b):
    return type(a) is type(b) and a == b


def _is_citation_only_metadata(rule, locator):
    """Accept legacy cited GIVEN metadata, not an executable inference rule."""
    if rule is None:
        return True
    return (isinstance(rule, InferenceRule)
            and isinstance(rule.literature_reference, LiteratureReference)
            and rule.literature_reference.locator == locator
            and rule.premise_patterns == ()
            and rule.conclusion_builder is None
            and rule.conclusion_pattern is None
            and rule.match_guard is None)


@dataclass(frozen=True, eq=False)
class StatementProofScope:
    citing_assertion_id: str
    hypotheses: tuple[object, ...]
    conclusions: tuple[object, ...]
    _hypothesis_steps: tuple[ProofStep, ...] = field(init=False, repr=False)

    def __post_init__(self):
        if not isinstance(self.citing_assertion_id, str) or not self.citing_assertion_id.strip():
            raise ValueError("a positioned statement identity is required")
        for values in (self.hypotheses, self.conclusions):
            if not isinstance(values, tuple):
                raise TypeError("hypotheses and conclusions must be tuples")
            if any(value is None or isinstance(value, ProofStep) for value in values):
                raise ValueError("invalid statement")
            if any(same_statement(a, b) for i, a in enumerate(values) for b in values[:i]):
                raise ValueError("duplicate statement")
        if not self.conclusions:
            raise ValueError("at least one conclusion is required")
        if any(self.is_conclusion(h) for h in self.hypotheses):
            raise ValueError("a target conclusion cannot be a hypothesis")
        object.__setattr__(self, "_hypothesis_steps", tuple(
            ProofStep(conclusion=h, premises=(), rule=ProofRule.HYPOTHESIS)
            for h in self.hypotheses
        ))

    def is_conclusion(self, value):
        return any(same_statement(value, goal) for goal in self.conclusions)

    def hypothesis_step(self, value):
        return next((step for step in self._hypothesis_steps
                     if same_statement(step.conclusion, value)), None)

    def owns_hypothesis(self, step):
        return any(step is h for h in self._hypothesis_steps)

    def validate(self, bridge):
        if not isinstance(bridge, RegistryBridgeResult):
            raise TypeError("bridge must be RegistryBridgeResult")
        anchor = bridge.registry.assertion(self.citing_assertion_id)
        reference = bridge.registry.reference(anchor.reference_id)
        if reference.publication_position is None or reference.publication_order_domain is None:
            raise ValueError("statement anchor must have a publication position and domain")

    def source_allowed(self, bridge, assertion_id):
        """Prior fixed sources only, with registered dependencies screened.

        Missing dependency metadata is not a claim of mathematical independence.
        Reject explicit missing dependencies, cycles and target-related aliases.
        """
        anchor = bridge.registry.assertion(self.citing_assertion_id)
        target_ref = bridge.registry.reference(anchor.reference_id)
        active = set()
        checked = set()

        def visit(key):
            if key in active:
                return False
            if key in checked:
                return True
            try:
                a = bridge.registry.assertion(key)
                ref = bridge.registry.reference(a.reference_id)
            except KeyError:
                return False
            if (a.origin is not AssertionOrigin.FIXED_STATEMENT
                    or a.reference_id == anchor.reference_id
                    or (ref.locator == target_ref.locator
                        and ref.publication_order_domain == target_ref.publication_order_domain)
                    or self.is_conclusion(a.content)
                    or not precedes_citing_assertion(bridge, key, self.citing_assertion_id)):
                return False
            active.add(key)
            try:
                if not all(visit(dep) for dep in a.dependencies):
                    return False
                checked.add(key)
                return True
            finally:
                active.remove(key)

        return visit(assertion_id)

    def given_steps(self, bridge, goal):
        if self.is_conclusion(goal):
            return ()
        options = []
        for a in bridge.registry._assertions.values():
            if not same_statement(a.content, goal) or not self.source_allowed(bridge, a.assertion_id):
                continue
            links = tuple(x for x in bridge.proof_links if x.assertion_id == a.assertion_id)
            if len(links) != 1 or links[0].step is None:
                continue
            step = links[0].step
            reference = bridge.registry.reference(a.reference_id)
            if (not isinstance(step, ProofStep) or step.rule is not ProofRule.GIVEN
                    or step.premises
                    or not _is_citation_only_metadata(step.inference_rule, reference.locator)
                    or not same_statement(step.conclusion, goal)):
                raise ValueError("invalid scoped source proof link")
            options.append(step)
        return tuple(options)


@dataclass(frozen=True)
class StatementProof:
    scope: StatementProofScope
    roots: tuple[ProofStep, ...]


def verify_statement_proof(result, bridge, *, scope):
    """Bind every root and hypothesis to the original task; replay shared rules."""
    from phase168_r3_41p13_trust_boundary.verification import (
        UnverifiedProofTree, verify_proof_forest,
    )
    from phase165_r52_partial_proof import ProofResult, ProofSearchStatus

    if isinstance(result, ProofResult):
        if result.source_scope is not scope:
            raise UnverifiedProofTree("statement proof scope mismatch")
        if (result.status is not ProofSearchStatus.COMPLETE
                or result.search_request is not None or result.open_goals
                or result.diagnostics or result.references
                or result.structure_status is not None or result.abstract_structure is not None):
            raise UnverifiedProofTree("invalid native statement result metadata")
        if not isinstance(scope, StatementProofScope):
            raise TypeError("scope must be StatementProofScope")
        for declared in (result.declared_goals, result.conclusions):
            if (len(declared) != len(scope.conclusions)
                    or not all(same_statement(a, b) for a, b in zip(declared, scope.conclusions))):
                raise UnverifiedProofTree("statement result goals do not match scope")
        owned = tuple(scope.hypothesis_step(h) for h in scope.hypotheses)
        if (len(result.hypothesis_steps) != len(owned)
                or not all(a is b for a, b in zip(result.hypothesis_steps, owned))):
            raise UnverifiedProofTree("statement result hypotheses do not match scope")
        if (len(result.recorded_steps) != len(result.roots)
                or not all(a is b for a, b in zip(result.recorded_steps, result.roots))):
            raise UnverifiedProofTree("statement result record must contain the exact forest roots")
    elif not isinstance(result, StatementProof) or result.scope is not scope:
        raise UnverifiedProofTree("statement proof scope mismatch")
    if not isinstance(scope, StatementProofScope):
        raise TypeError("scope must be StatementProofScope")
    scope.validate(bridge)
    if not isinstance(result.roots, tuple) or len(result.roots) != len(scope.conclusions):
        raise UnverifiedProofTree("statement conclusions missing or extra")
    for root, goal in zip(result.roots, scope.conclusions):
        if (not isinstance(root, ProofStep) or root.rule is not ProofRule.INFERENCE
                or not same_statement(root.conclusion, goal)):
            raise UnverifiedProofTree("statement root must infer the exact conclusion")

    def accept_given(step):
        options = scope.given_steps(bridge, step.conclusion)
        return len(options) == 1 and options[0] is step

    return verify_proof_forest(result.roots, accept_given, scope.owns_hypothesis)


def reconstruct_statement_proof(scope, bridge, expansion_provider, *, return_common=False):
    """Build a common result using the existing first-success search.

    Preserve the legacy return type by default. Verification still uses the
    original scope, bridge, and exact roots. An unresolved conclusion raises
    RegisteredGoalUnresolved; no partial result is promoted to completion.
    """
    from phase165_r3_recursive_search import reconstruct_registered_goal
    from phase165_r52_partial_proof import ProofResult, ProofSearchStatus

    if not isinstance(return_common, bool):
        raise TypeError("return_common must be a bool")
    if not isinstance(scope, StatementProofScope):
        raise TypeError("scope must be StatementProofScope")
    scope.validate(bridge)
    roots = tuple(reconstruct_registered_goal(
        goal, bridge, scope.citing_assertion_id, expansion_provider,
        lookup_mode="typed_reference_publication", statement_scope=scope,
    ) for goal in scope.conclusions)
    common = ProofResult(
        status=ProofSearchStatus.COMPLETE,
        declared_goals=scope.conclusions,
        hypothesis_steps=tuple(scope.hypothesis_step(h) for h in scope.hypotheses),
        conclusions=scope.conclusions,
        roots=roots,
        recorded_steps=roots,
        source_scope=scope,
    )
    verify_statement_proof(common, bridge, scope=scope)
    if return_common:
        return common
    return StatementProof(common.source_scope, common.roots)
