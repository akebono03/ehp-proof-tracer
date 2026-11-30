"""Repository-independent rendering of typed Toda conclusions.

Phase 165 R27-R39: preserve the former mathematical formatting contract.
"""
from expression import Expression
from homotopy_groups import (
    DirectSumGroup,
    FiniteCyclicGroup,
    FreeCyclicGroup,
    TodaPrimaryGroup,
)
from proof import Relation, RelationType
from toda_human_readable_renderer import (
    render_toda_expression_latex,
    render_toda_group_structure_latex,
    render_toda_target_latex,
)
from toda_presentation import (
    build_toda_group_structure_presentation,
    build_toda_target_presentation,
)
from toda_rules import (
    TodaBracketMembershipStatement,
    TodaBracketMembershipTheoremStatement,
)


def _render_repository_conclusion_value_latex(value) -> str:
    if isinstance(value, Expression):
        return render_toda_expression_latex(value)
    if isinstance(value, TodaPrimaryGroup):
        return render_toda_target_latex(build_toda_target_presentation(value))
    if isinstance(value, (FreeCyclicGroup, FiniteCyclicGroup, DirectSumGroup)):
        return render_toda_group_structure_latex(
            build_toda_group_structure_presentation(value)
        )
    if isinstance(value, int) and not isinstance(value, bool):
        return str(value)
    raise TypeError("unsupported conclusion value for LaTeX rendering")


def render_generated_subgroup_latex(generator_latex: str) -> str:
    """Format a generated subgroup, not a set or a group-order assertion."""
    return rf"\{{{generator_latex}\}}"


def render_repository_conclusion_latex(conclusion) -> str:
    """Render established Relation, membership and Expression forms unchanged."""
    # Render subgroup generation, not an assertion of infinite cyclic order.
    from phase165_r12_r2_quotient_rules import KernelMultipleStatement
    from phase168_r3_27_typed_statement_projection import (
        element_tex, group_tex, map_symbol_tex,
    )
    if type(conclusion) is KernelMultipleStatement:
        mapping = conclusion.map
        source = group_tex(getattr(mapping, "source_group", None))
        target = group_tex(getattr(mapping, "target_group", None))
        symbol = map_symbol_tex(mapping)
        generator = element_tex(conclusion.source_generator)
        if (source is not None and target is not None and symbol is not None
                and generator is not None and type(conclusion.multiple) is int
                and conclusion.multiple >= 1
                and conclusion.domain == mapping.source_group):
            return (rf"\ker({symbol}:{source}\to {target})=" +
                    render_generated_subgroup_latex(f"{conclusion.multiple}{generator}"))
        raise TypeError("unsupported typed kernel multiple for LaTeX rendering")
    if isinstance(conclusion, Relation):
        if conclusion.relation_type is not RelationType.EQUALITY:
            raise ValueError(
                "only equality Relation conclusions are supported in Phase 99-18"
            )
        return (
            _render_repository_conclusion_value_latex(conclusion.lhs)
            + " = "
            + _render_repository_conclusion_value_latex(conclusion.rhs)
        )
    if isinstance(
        conclusion,
        (TodaBracketMembershipStatement, TodaBracketMembershipTheoremStatement),
    ):
        return (
            render_toda_expression_latex(conclusion.element)
            + r" \in "
            + render_toda_expression_latex(conclusion.bracket)
        )
    if isinstance(conclusion, Expression):
        return render_toda_expression_latex(conclusion)
    raise TypeError("unsupported repository conclusion for LaTeX rendering")
