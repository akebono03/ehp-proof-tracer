"""Phase 165 R52-R3: common WebGroupProofView for partial proof states.

The adapter does not search for evidence, infer mathematical statements or
promote unproved goals into proven steps. Complete proof narratives use the
verified ProofNarrativeModel renderer without a post-render override.
"""
from __future__ import annotations

from phase165_r52_partial_proof import PartialProofResult, ProofResult, ProofSearchStatus, is_group_proof_result, render_partial_proof_markdown
from phase168_r3_3_proof_narrative_model import ProofNarrativeModel
from web_group_proof_common import (
    WebGroupProofStepView,
    WebGroupProofView,
    _build_group_proof_rendered_lines,
    _group_proof_rule_name,
    _group_proof_statement_latex,
)


def build_partial_web_group_proof_view(
    result: PartialProofResult | ProofResult,
    *,
    max_depth: int = 2,
    mode: str = "narrative",
    narrative_model: ProofNarrativeModel | None = None,
    prior_group_links: tuple = (),
) -> WebGroupProofView:
    """Adapt searched steps; render a supplied proof model without rewriting it.

    Navigation metadata is supplied only by the canonical screened handoff.
    """
    if not is_group_proof_result(result):
        raise TypeError("result must be PartialProofResult or a single-group ProofResult")
    if isinstance(max_depth, bool) or not isinstance(max_depth, int):
        raise TypeError("max_depth must be an int")
    if max_depth < 0:
        raise ValueError("max_depth must be nonnegative")
    if mode not in ("trace", "outline", "narrative"):
        raise ValueError("mode must be trace, outline, or narrative")
    if narrative_model is not None and not isinstance(narrative_model, ProofNarrativeModel):
        raise TypeError("narrative_model must be ProofNarrativeModel or None")
    if isinstance(result, ProofResult) and mode != "trace" and narrative_model is None:
        raise ValueError("native group publication requires a narrative model")
    if prior_group_links and (narrative_model is None or mode == "trace"
                              or result.status is not ProofSearchStatus.COMPLETE):
        raise ValueError("prior group links require a complete model narrative")

    n = result.target.sphere_dimension
    dimension = result.target.group_dimension
    k = dimension - n
    target_latex = rf"\pi_{{{dimension}}}^{{{n}}}"
    if result.status is ProofSearchStatus.COMPLETE:
        target_statement = result.conclusion
    else:
        target_statement = next(
            (
                item for item in reversed(result.open_goals)
                if getattr(item, "lhs", None) == result.target
                or getattr(item, "group", None) == result.target
            ),
            None,
        )
    if target_statement is not None:
        statement_latex, fallback_type = _group_proof_statement_latex(target_statement)
        if statement_latex is not None and fallback_type is None:
            target_latex = statement_latex

    steps = []
    display_steps = (
        narrative_model.steps
        if narrative_model is not None and mode != "trace"
        else result.proven_steps
    )
    for step in display_steps:
        statement_latex, fallback_type_name = _group_proof_statement_latex(step.conclusion)
        steps.append(WebGroupProofStepView(
            depth=0,
            statement_latex=statement_latex,
            fallback_type_name=fallback_type_name,
            rule_name=_group_proof_rule_name(step),
            role_name="derived",
        ))

    if mode == "trace":
        rendered_lines = ()
    else:
        coset_layouts = []
        if narrative_model is None:
            # Preserve the existing legacy/compatibility narrative route.
            markdown = render_partial_proof_markdown(result)
            from phase173_r4_r15r9_shared_abstract_renderer.projection import (
                render_certified_abstract_section,
            )
            abstract_markdown = render_certified_abstract_section(result)
            if abstract_markdown:
                markdown = markdown.rstrip() + "\n\n" + abstract_markdown + "\n"
        else:
            from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
            markdown = render_model_backed_narrative_markdown(result, narrative_model, coset_layouts=coset_layouts)
        rendered_lines = _build_group_proof_rendered_lines(markdown, coset_layouts=tuple(coset_layouts))

    return WebGroupProofView(
        n=n,
        k=k,
        conclusion_latex=target_latex,
        theorem=None,
        phase="165 R52-R3",
        key=("generic-complete-proof" if result.status is ProofSearchStatus.COMPLETE else "generic-partial-proof"),
        steps=tuple(steps),
        max_depth=max_depth,
        mode=mode,
        rendered_lines=rendered_lines,
        partial_result=(result.status is not ProofSearchStatus.COMPLETE),
        abstract_structure_certified=(result.abstract_structure is not None),
        prior_group_links=prior_group_links,
    )
