"""Phase 165 R52: range-independent, fail-closed partial proof presentation.

This module records *observed* proof progress. It does not certify a step or
infer a proof from a goal. Callers must supply their already validated steps.
"""
from dataclasses import dataclass
from enum import Enum
from typing import Any

from homotopy_groups import TodaPrimaryGroup
from proof import ProofRule, ProofStep


class ProofSearchStatus(str, Enum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    SEARCH_FAILED = "search_failed"
    NOT_SEARCHED = "not_searched"


class GroupStructureStatus(str, Enum):
    KNOWN = "known"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class CertifiedAbstractStructure:
    """Verified abstract invariants, separate from a named group conclusion."""
    group: TodaPrimaryGroup
    invariant_summands: tuple[tuple[str, int], ...]
    proof_step: ProofStep

    def __post_init__(self) -> None:
        from phase173_r4_r15r6_abstract_toda44_rule.abstract_rule import (
            TodaProp44AbstractGroupResult,
        )
        if not isinstance(self.group, TodaPrimaryGroup):
            raise TypeError("abstract certificate must have a typed target group")
        expected = TodaProp44AbstractGroupResult(
            self.group, self.invariant_summands,
        )
        if (not isinstance(self.proof_step, ProofStep)
                or self.proof_step.rule is not ProofRule.INFERENCE
                or self.proof_step.conclusion != expected
                or self.proof_step.inference_rule is None
                or not callable(self.proof_step.inference_rule.match_guard)
                or not self.proof_step.inference_rule.match_guard(
                    self.proof_step.premises, (),
                )):
            raise ValueError("abstract certificate has no verified inference root")


@dataclass(frozen=True)
class PartialProofResult:
    target: TodaPrimaryGroup
    status: ProofSearchStatus
    structure_status: GroupStructureStatus = GroupStructureStatus.UNKNOWN
    references: tuple[str, ...] = ()
    proven_steps: tuple[ProofStep, ...] = ()
    open_goals: tuple[Any, ...] = ()
    diagnostics: tuple[str, ...] = ()
    conclusion: Any | None = None
    abstract_structure: CertifiedAbstractStructure | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.target, TodaPrimaryGroup):
            raise TypeError("target must be TodaPrimaryGroup")
        if not isinstance(self.status, ProofSearchStatus):
            raise TypeError("status must be ProofSearchStatus")
        if not isinstance(self.structure_status, GroupStructureStatus):
            raise TypeError("structure_status must be GroupStructureStatus")
        for name in ("references", "proven_steps", "open_goals", "diagnostics"):
            if not isinstance(getattr(self, name), tuple):
                raise TypeError(f"{name} must be a tuple")
        if not all(isinstance(s, ProofStep) for s in self.proven_steps):
            raise TypeError("proven_steps must contain only ProofStep")
        if not all(isinstance(s, str) and s for s in self.references + self.diagnostics):
            raise ValueError("references and diagnostics must contain nonempty strings")
        if self.status is ProofSearchStatus.COMPLETE:
            if self.conclusion is None or self.open_goals:
                raise ValueError("complete proof requires conclusion and no open goals")
            if not any(step.conclusion == self.conclusion for step in self.proven_steps):
                raise ValueError("completed conclusion requires a matching proven step")
        elif self.conclusion is not None:
            raise ValueError("incomplete result must not claim a final conclusion")
        if self.abstract_structure is not None:
            if (not isinstance(self.abstract_structure, CertifiedAbstractStructure)
                    or self.abstract_structure.group != self.target
                    or self.status not in (
                        ProofSearchStatus.PARTIAL, ProofSearchStatus.SEARCH_FAILED,
                    )
                    or self.conclusion is not None
                    or self.structure_status is GroupStructureStatus.KNOWN):
                raise ValueError(
                    "abstract-only evidence cannot certify a named group"
                )
        if self.status is ProofSearchStatus.NOT_SEARCHED and self.proven_steps:
            raise ValueError("not-searched result cannot contain derived steps")
        if self.status is ProofSearchStatus.SEARCH_FAILED and not self.diagnostics:
            raise ValueError("failed search requires a diagnostic")


def make_partial_proof_result(
    *, n: int, k: int, status: ProofSearchStatus,
    structure_status: GroupStructureStatus = GroupStructureStatus.UNKNOWN,
    references: tuple[str, ...] = (),
    proven_steps: tuple[ProofStep, ...] = (),
    open_goals: tuple[Any, ...] = (),
    diagnostics: tuple[str, ...] = (),
    conclusion: Any | None = None,
) -> PartialProofResult:
    """Build a result for arbitrary nonnegative stem and sphere dimension >=2."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 2:
        raise ValueError("n must be an integer >= 2")
    if isinstance(k, bool) or not isinstance(k, int) or k < 0:
        raise ValueError("k must be a nonnegative integer")
    return PartialProofResult(
        target=TodaPrimaryGroup(group_dimension=n + k, sphere_dimension=n),
        status=status,
        structure_status=structure_status,
        references=references,
        proven_steps=proven_steps,
        open_goals=open_goals,
        diagnostics=diagnostics,
        conclusion=conclusion,
    )


def render_partial_proof_markdown(result: PartialProofResult) -> str:
    """Route complete results to the restored Narrative; incomplete results to partial."""
    if not isinstance(result, PartialProofResult):
        raise TypeError("result must be PartialProofResult")
    if result.status is ProofSearchStatus.COMPLETE:
        from phase165_r56_presentation_adapter import render_completed_shared_narrative
        return render_completed_shared_narrative(result)
    from toda_group_proof_narrative_renderer import render_toda_partial_proof_narrative_markdown
    return render_toda_partial_proof_narrative_markdown(result)


@dataclass(frozen=True)
class ProofResult:
    """Common structural result, not a proof-verification certificate.

    A search request can have an unknown conclusion. Declared goals are
    separate from the conclusions actually recorded by the search. The full
    recorded forest is retained even when only some entries are final roots.
    Scope and auxiliary evidence are retained without replay or new inference.
    """

    status: ProofSearchStatus
    search_request: object | None = None
    declared_goals: tuple[object, ...] = ()
    hypothesis_steps: tuple[ProofStep, ...] = ()
    conclusions: tuple[object, ...] = ()
    roots: tuple[ProofStep, ...] = ()
    recorded_steps: tuple[ProofStep, ...] = ()
    open_goals: tuple[object, ...] = ()
    diagnostics: tuple[str, ...] = ()
    references: tuple[str, ...] = ()
    source_scope: object | None = None
    structure_status: GroupStructureStatus | None = None
    abstract_structure: CertifiedAbstractStructure | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.status, ProofSearchStatus):
            raise TypeError("status must be ProofSearchStatus")
        for name in ("declared_goals", "hypothesis_steps", "conclusions", "roots",
                     "recorded_steps", "open_goals", "diagnostics", "references"):
            if not isinstance(getattr(self, name), tuple):
                raise TypeError(f"{name} must be a tuple")
        for name in ("hypothesis_steps", "roots", "recorded_steps"):
            if not all(isinstance(step, ProofStep) for step in getattr(self, name)):
                raise TypeError(f"{name} must contain ProofStep objects")
        if any(step.rule is not ProofRule.HYPOTHESIS or step.premises
               for step in self.hypothesis_steps):
            raise ValueError("invalid hypothesis step")
        if not all(isinstance(value, str) and value
                   for value in self.references + self.diagnostics):
            raise ValueError("invalid references or diagnostics")
        if any(value is None or isinstance(value, ProofStep)
               for value in self.declared_goals + self.conclusions):
            raise ValueError("invalid typed goal or conclusion")
        if len(self.roots) != len(self.conclusions):
            raise ValueError("roots and conclusions must correspond")
        if len({id(root) for root in self.roots}) != len(self.roots):
            raise ValueError("duplicate conclusion root")
        recorded_ids = {id(step) for step in self.recorded_steps}
        for root, conclusion in zip(self.roots, self.conclusions):
            if (id(root) not in recorded_ids or type(root.conclusion) is not type(conclusion)
                    or root.conclusion != conclusion):
                raise ValueError("root must match the recorded exact conclusion")
        if self.status is ProofSearchStatus.COMPLETE:
            if not self.roots or self.open_goals:
                raise ValueError("complete result requires roots and no open goals")
            if self.declared_goals and (
                    len(self.declared_goals) != len(self.conclusions)
                    or any(type(a) is not type(b) or a != b for a, b in
                           zip(self.declared_goals, self.conclusions))):
                raise ValueError("complete result must cover all declared goals")
        if self.status is ProofSearchStatus.NOT_SEARCHED and (self.recorded_steps or self.roots):
            raise ValueError("not-searched result cannot contain searched steps")
        if self.status is ProofSearchStatus.SEARCH_FAILED and not self.diagnostics:
            raise ValueError("failed search requires a diagnostic")
        if self.structure_status is not None and not isinstance(self.structure_status, GroupStructureStatus):
            raise TypeError("invalid structure status")
        if self.abstract_structure is not None:
            if (not isinstance(self.abstract_structure, CertifiedAbstractStructure)
                    or self.abstract_structure.group != self.search_request
                    or self.status not in (ProofSearchStatus.PARTIAL, ProofSearchStatus.SEARCH_FAILED)
                    or self.structure_status is GroupStructureStatus.KNOWN):
                raise ValueError("abstract-only evidence cannot certify a named group")

    @property
    def hypotheses(self) -> tuple[object, ...]:
        return tuple(step.conclusion for step in self.hypothesis_steps)


    @property
    def target(self) -> TodaPrimaryGroup:
        """Compatibility view for the single-group publication API."""
        if not is_group_proof_result(self):
            raise AttributeError("result has no single group target")
        return self.search_request

    @property
    def conclusion(self) -> Any | None:
        """Compatibility view; never collapse a multi-conclusion result."""
        if not is_group_proof_result(self):
            raise AttributeError("result has no single group conclusion")
        return self.conclusions[0] if self.conclusions else None

    @property
    def proven_steps(self) -> tuple[ProofStep, ...]:
        """Compatibility view of the actual search record, without copying."""
        if not is_group_proof_result(self):
            raise AttributeError("result has no group search record")
        return self.recorded_steps


def is_group_proof_result(result: object) -> bool:
    """Recognize the single-group API shape, never certify proof evidence.

    Compatibility with the historical API is confined to migration boundaries.
    Scoped and multi-conclusion results must not enter the group-only views.
    """
    if isinstance(result, PartialProofResult):
        return True
    if not isinstance(result, ProofResult):
        return False
    if (not isinstance(result.search_request, TodaPrimaryGroup)
            or result.source_scope is not None or result.hypothesis_steps
            or not isinstance(result.structure_status, GroupStructureStatus)
            or len(result.declared_goals) > 1):
        return False
    if result.status is ProofSearchStatus.COMPLETE:
        return len(result.roots) == len(result.conclusions) == 1
    return not result.roots and not result.conclusions


def normalize_proof_result(result: object) -> ProofResult:
    """Return a common result or project legacy results without certifying them.

    Keep the original record order and node identities. The group search
    record is not reduced to final-root ancestry. Statement records retain
    their original forest and scope-owned hypothesis objects. Existing trust
    boundaries must still be called with their original bridge and scope.
    """
    if isinstance(result, ProofResult):
        return result

    from statement_proof_scope import StatementProof, StatementProofScope

    if isinstance(result, PartialProofResult):
        conclusions = ()
        roots = ()
        if result.status is ProofSearchStatus.COMPLETE:
            root = next((step for step in reversed(result.proven_steps)
                         if type(step.conclusion) is type(result.conclusion)
                         and step.conclusion == result.conclusion), None)
            if root is None:
                raise ValueError("completed result has no exact conclusion root")
            conclusions = (result.conclusion,)
            roots = (root,)
        return ProofResult(
            status=result.status,
            search_request=result.target,
            conclusions=conclusions,
            roots=roots,
            recorded_steps=result.proven_steps,
            open_goals=result.open_goals,
            diagnostics=result.diagnostics,
            references=result.references,
            structure_status=result.structure_status,
            abstract_structure=result.abstract_structure,
        )
    if isinstance(result, StatementProof):
        scope = result.scope
        if not isinstance(scope, StatementProofScope):
            raise TypeError("invalid statement scope")
        if not isinstance(result.roots, tuple) or any(
                not isinstance(root, ProofStep) or root.rule is not ProofRule.INFERENCE
                for root in result.roots):
            raise ValueError("invalid statement roots")
        return ProofResult(
            status=ProofSearchStatus.COMPLETE,
            declared_goals=scope.conclusions,
            hypothesis_steps=tuple(scope.hypothesis_step(h) for h in scope.hypotheses),
            conclusions=scope.conclusions,
            roots=result.roots,
            recorded_steps=result.roots,
            source_scope=scope,
        )
    raise TypeError("expected ProofResult, PartialProofResult or StatementProof")
