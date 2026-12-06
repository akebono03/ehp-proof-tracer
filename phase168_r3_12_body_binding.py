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


def build_narrative_body_lines(
    result: PartialProofResult | StatementProof | ProofResult,
    model: ProofNarrativeModel,
) -> tuple[NarrativeBodyLine, ...]:
    """Bind renderable conclusions to their exact Proof Tree citation indices.

    Unrenderable conclusions are not replaced with guessed prose. Citation
    membership is validated in both directions; a malformed model fails closed.
    """
    from statement_proof_scope import StatementProof, StatementProofScope
    from phase168_r3_3_proof_narrative_model import scoped_narrative_indices
    scoped = isinstance(result, StatementProof) or (
        isinstance(result, ProofResult) and isinstance(result.source_scope, StatementProofScope)
    )
    if not scoped and not is_group_proof_result(result):
        raise TypeError("result must be PartialProofResult or a valid ProofResult")
    if not isinstance(model, ProofNarrativeModel):
        raise TypeError("model must be ProofNarrativeModel")
    expected = verified_narrative_steps(result)
    if scoped:
        if tuple(map(id, model.steps)) != tuple(map(id, expected)):
            raise ValueError("scoped model must retain exact proof identities")
        roots, hypotheses = scoped_narrative_indices(result, expected)
        if (model.root_indices != roots or model.hypothesis_indices != hypotheses
                or model.root_index is not None or model.target is not None
                or model.status is not ProofSearchStatus.COMPLETE
                or model.open_goals or model.diagnostics or model.abstract_structure is not None):
            raise ValueError("scoped model does not match the verified result")
    elif isinstance(result, ProofResult):
        if tuple(map(id, model.steps)) != tuple(map(id, expected)):
            raise ValueError("native model must retain exact proof identities")
        positions = {id(step): i for i, step in enumerate(expected)}
        roots = tuple(positions[id(root)] for root in result.roots)
        hypotheses = tuple(positions[id(step)] for step in result.hypothesis_steps)
        root_index = roots[0] if roots else None
        if (model.root_index != root_index or model.root_indices != roots
                or model.hypothesis_indices != hypotheses
                or model.status is not result.status or model.target != result.search_request
                or model.open_goals != result.open_goals or model.diagnostics != result.diagnostics
                or model.abstract_structure is not result.abstract_structure):
            raise ValueError("native group model does not match the searched result")
    else:
        if model.steps != expected:
            raise ValueError("model steps must match the verified searched and certified trees")
        # Keep hand-built historical single-root models usable with the legacy
        # result API, without granting that fallback to native ProofResult.
        roots = model.root_indices or (() if model.root_index is None else (model.root_index,))
        hypotheses = ()
        if roots != (() if model.root_index is None else (model.root_index,)):
            raise ValueError("legacy group root indices disagree")
    if len(model.step_citation_numbers) != len(model.steps):
        raise ValueError("step citation mapping has the wrong length")
    if not scoped and result.status is ProofSearchStatus.COMPLETE and model.root_index is None:
        raise ValueError("complete result requires a root step")
    if model.root_index is not None and not 0 <= model.root_index < len(model.steps):
        raise ValueError("root step index is invalid")

    known = {citation.number: citation for citation in model.citations}
    if len(known) != len(model.citations) or set(known) != set(range(1, len(known) + 1)):
        raise ValueError("citation numbers must be unique and contiguous")
    for number, citation in known.items():
        for index in citation.step_indices:
            if not 0 <= index < len(model.steps):
                raise ValueError("citation refers to a nonexistent proof step")
            if number not in model.step_citation_numbers[index]:
                raise ValueError("citation and step map disagree")

    lines = []
    for index, step in enumerate(model.steps):
        numbers = model.step_citation_numbers[index]
        if len(set(numbers)) != len(numbers):
            raise ValueError("a proof step contains duplicate citation numbers")
        for number in numbers:
            if number not in known or index not in known[number].step_indices:
                raise ValueError("step cites a missing or unrelated source")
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
