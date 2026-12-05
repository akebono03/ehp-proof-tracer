"""Phase 169 R3K: presentation-only projection of proven map properties.

The caller supplies canonical ProofSteps and source-linked Narrative Model data.
Nothing here derives a conclusion, interprets the statement semantically, or adds a citation.
"""
from __future__ import annotations

import re

from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
from proof import ProofRule, Relation, RelationType


_PROPERTY_WORDS = {
    "surjective": "全射",
    "injective": "単射",
    "the zero map": "零写像",
    "an isomorphism": "同型",
}
_PROPERTY_PATTERN = re.compile(
    r"\s*(?:\\text\{\s*is\s+"
    r"(surjective|injective|the zero map|an isomorphism)\s*\}"
    r"|is\s+(surjective|injective|the zero map|an isomorphism))\s*$"
)


def project_proven_map_property(step, latex: str, *, typed_arrow=False) -> str | None:
    """Translate a known suffix without changing the map or its proof.

    The renderer uses the returned *whole sentence* only for derived ProofSteps.
    An unknown suffix, an unproved step, or a non-LaTeX field stays unchanged.
    """
    if step.rule is not ProofRule.INFERENCE or not isinstance(latex, str):
        return None
    if typed_arrow:
        # The scoped formatter can express injectivity by a typed arrow.
        # Do not replace its ordinary sphere groups by Toda groups.
        from phase165_r14_r6_generic_iso import MapInjective
        if (isinstance(step.conclusion, MapInjective)
                and latex.count(r"\hookrightarrow") == 1):
            math = latex.replace(r"\hookrightarrow", r"\to", 1)
            return f"${math}$ は単射."
        if r"\Longrightarrow" in latex or r"\forall" in latex:
            return None
    match = _PROPERTY_PATTERN.search(latex)
    if match is None:
        return None
    words = match.group(1) or match.group(2)
    math = latex[:match.start()].rstrip()
    if not math:
        return None
    return f"${math}$ は{_PROPERTY_WORDS[words]}."



def project_exactness_sentence(step, latex: str) -> str | None:
    """Verbalize an already certified EHP window, including symbolic indices."""
    from toda_rules import TodaProp42ExactnessStatement
    if not isinstance(step.conclusion, TodaProp42ExactnessStatement) or not isinstance(latex, str):
        return None
    for suffix in (r"\quad\text{ is exact}", r" \text{ is exact}", r" \quad\text{is exact}"):
        if latex.endswith(suffix):
            sequence = latex[:-len(suffix)].rstrip()
            if sequence:
                return f"${sequence}$ は完全."
    return None


def direct_premise_citation_numbers(model, step) -> tuple[int, ...]:
    """Only exact direct GIVEN premises own these source numbers.

    The caller supplies a validated Narrative Model. Ancestors of a derived
    premise are not citations of the current inference.
    """
    if step.rule is not ProofRule.INFERENCE:
        return ()
    direct = {id(parent) for parent in step.premises if parent.rule is ProofRule.GIVEN}
    return tuple(dict.fromkeys(
        number for index, candidate in enumerate(model.steps)
        if id(candidate) in direct
        for number in model.step_citation_numbers[index]
    ))


def duplicate_group_relation_notice(model, step_index: int, previous_latex: set[str]) -> str | None:
    """Replace a repeated *display* with its source tags, never a new proof.

    Only typed cyclic group relations are eligible, and the root is preserved.
    The caller records a formula in previous_latex only after it has been shown.
    """
    from web_group_proof_common import _group_proof_statement_latex
    step = model.steps[step_index]
    fact = step.conclusion
    if (model.root_index == step_index
            or not isinstance(fact, Relation)
            or fact.relation_type is not RelationType.EQUALITY
            or not isinstance(fact.lhs, TodaPrimaryGroup)
            or not isinstance(fact.rhs, FiniteCyclicGroup)):
        return None
    latex, fallback = _group_proof_statement_latex(fact)
    if fallback is not None or not latex or latex not in previous_latex:
        return None
    numbers = model.step_citation_numbers[step_index]
    if not numbers:
        return ""
    references = ", ".join(f"[R{number}]" for number in numbers)
    return references + "による導出も同じ群構造を示す."
