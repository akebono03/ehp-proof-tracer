"""Validated, proof-step-indexed narrative body projection.

This module never infers citations from mathematical text or rule names.
"""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from statement_proof_scope import StatementProof

from dataclasses import dataclass

from phase165_r52_partial_proof import PartialProofResult, ProofResult, ProofSearchStatus, is_group_proof_result
from phase168_r3_3_proof_narrative_model import ProofNarrativeModel, verified_narrative_steps
from proof import ProofRule
from web_group_proof_common import _group_proof_statement_latex


@dataclass(frozen=True)
class NarrativeBodyLine:
    step_index: int
    statement_latex: str
    citation_numbers: tuple[int, ...]
    role: str


def validate_narrative_model(
    result: PartialProofResult | StatementProof | ProofResult,
    model: ProofNarrativeModel,
) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Validate display bindings, not mathematical proof validity.

    Native results and scoped legacy results use the same common metadata and
    exact node identities. Historical group models retain their old value and
    single-root compatibility. No inference replay or source authentication
    is performed here; auxiliary evidence retains the existing guarded walk.
    """
    from statement_proof_scope import StatementProofScope
    from phase165_r52_partial_proof import normalize_proof_result
    from phase168_r3_3_proof_narrative_model import scoped_narrative_indices

    if not isinstance(model, ProofNarrativeModel):
        raise TypeError("model must be ProofNarrativeModel")
    common = normalize_proof_result(result)
    scoped = isinstance(common.source_scope, StatementProofScope)
    if not scoped and not is_group_proof_result(common):
        raise TypeError("result must be PartialProofResult or a valid ProofResult")
    expected = verified_narrative_steps(common)
    if isinstance(result, PartialProofResult):
        if model.steps != expected:
            raise ValueError("model steps must match the verified searched and certified trees")
        # Retain the historical manually constructed model API. In particular,
        # its optional metadata and value-based steps are not native evidence.
        legacy_roots = () if model.root_index is None else (model.root_index,)
        roots = model.root_indices or legacy_roots
        hypotheses = ()
        if roots != legacy_roots:
            raise ValueError("legacy group root indices disagree")
    else:
        identity_error = ("scoped model must retain exact proof identities" if scoped
                          else "native model must retain exact proof identities")
        if len(model.steps) != len(expected) or any(a is not b for a, b in zip(model.steps, expected)):
            raise ValueError(identity_error)
        positions = {id(step): i for i, step in enumerate(expected)}
        roots = tuple(positions[id(root)] for root in common.roots)
        hypotheses = tuple(positions[id(step)] for step in common.hypothesis_steps)
        if scoped:
            if scoped_narrative_indices(common, expected) != (roots, hypotheses):
                raise ValueError("scoped narrative indices differ from common result")
            # Keep the current complete-scope publication contract. A model
            # agreeing with a malformed scoped result must not bypass it.
            if (common.status is not ProofSearchStatus.COMPLETE
                    or common.search_request is not None or common.open_goals
                    or common.diagnostics or common.abstract_structure is not None):
                raise ValueError("scoped model does not match the verified result")
        root_index = None if scoped or not roots else roots[0]
        if (model.root_index != root_index or model.root_indices != roots
                or model.hypothesis_indices != hypotheses
                or model.status is not common.status or model.target != common.search_request
                or model.open_goals != common.open_goals or model.diagnostics != common.diagnostics
                or model.abstract_structure is not common.abstract_structure):
            raise ValueError("scoped model does not match the verified result" if scoped
                             else "native group model does not match the searched result")
    if not scoped and common.status is ProofSearchStatus.COMPLETE and model.root_index is None:
        raise ValueError("complete result requires a root step")
    if model.root_index is not None and (type(model.root_index) is not int
                                        or not 0 <= model.root_index < len(model.steps)):
        raise ValueError("root step index is invalid")
    if any(type(i) is not int or not 0 <= i < len(model.steps)
           for i in roots + hypotheses + model.root_indices + model.hypothesis_indices):
        raise ValueError("root or hypothesis step index is invalid")

    if len(model.step_citation_numbers) != len(model.steps):
        raise ValueError("step citation mapping has the wrong length")
    if any(type(citation.number) is not int for citation in model.citations):
        raise ValueError("citation numbers must be unique and contiguous")
    known = {citation.number: citation for citation in model.citations}
    if len(known) != len(model.citations) or set(known) != set(range(1, len(known) + 1)):
        raise ValueError("citation numbers must be unique and contiguous")
    for number, citation in known.items():
        for index in citation.step_indices:
            if type(index) is not int or not 0 <= index < len(model.steps):
                raise ValueError("citation refers to a nonexistent proof step")
            if number not in model.step_citation_numbers[index]:
                raise ValueError("citation and step map disagree")
        if len(set(citation.step_indices)) != len(citation.step_indices):
            raise ValueError("citation contains duplicate proof step indices")
    for index, numbers in enumerate(model.step_citation_numbers):
        if any(type(number) is not int for number in numbers):
            raise ValueError("step cites a missing or unrelated source")
        if len(set(numbers)) != len(numbers):
            raise ValueError("a proof step contains duplicate citation numbers")
        for number in numbers:
            if number not in known or index not in known[number].step_indices:
                raise ValueError("step cites a missing or unrelated source")
    return roots, hypotheses


def build_narrative_body_lines(
    result: PartialProofResult | StatementProof | ProofResult,
    model: ProofNarrativeModel,
) -> tuple[NarrativeBodyLine, ...]:
    """Bind renderable conclusions after validating the entire model.

    Unrenderable conclusions are not replaced with guessed prose.
    """
    from statement_proof_scope import StatementProof, StatementProofScope

    roots, hypotheses = validate_narrative_model(result, model)
    scoped = isinstance(result, StatementProof) or (
        isinstance(result, ProofResult) and isinstance(result.source_scope, StatementProofScope)
    )
    lines = []
    for index, step in enumerate(model.steps):
        numbers = model.step_citation_numbers[index]
        latex, fallback_type = (_group_proof_statement_latex(step.conclusion, scoped=True)
                                if scoped else _group_proof_statement_latex(step.conclusion))
        if latex is None or fallback_type is not None:
            if scoped and index in roots + hypotheses:
                raise ValueError("scoped hypothesis or conclusion is not renderable")
            continue
        role = "given" if step.rule is ProofRule.GIVEN else (
            "hypothesis" if index in hypotheses else
            "root" if index in roots else "inference"
        )
        lines.append(NarrativeBodyLine(index, latex, numbers, role))
    return tuple(lines)
