"""Reject direct complete structure claims for the same concrete target group.

This is a source-admission policy, not a group-isomorphism decision or source
truth certificate. General schemas, partial decompositions and auxiliary
statements remain subject to the existing independent source checks.
"""
from expression import Zero
from homotopy_groups import (
    DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup,
    TodaPrimaryGroup, TodaPrimaryGroupZeroStatement,
)
from proof import Relation, RelationType


def _concrete_group(value: object) -> TodaPrimaryGroup | None:
    if (type(value) is TodaPrimaryGroup
            and type(value.group_dimension) is int
            and type(value.sphere_dimension) is int):
        return value
    return None


def _complete_cyclic_structure(value: object) -> bool:
    if type(value) in (FreeCyclicGroup, FiniteCyclicGroup):
        return True
    if type(value) is DirectSumGroup:
        return (isinstance(value.summands, tuple)
                and all(_complete_cyclic_structure(item) for item in value.summands))
    return False


def _zero(value: object) -> bool:
    return (type(value) is int and value == 0) or type(value) is Zero


def _complete_claim_group(statement: object) -> TodaPrimaryGroup | None:
    if type(statement) is TodaPrimaryGroupZeroStatement:
        return _concrete_group(statement.group)
    if type(statement) is not Relation:
        return None
    left, right = statement.lhs, statement.rhs
    if statement.relation_type is RelationType.EQUALITY:
        for group, structure in ((left, right), (right, left)):
            concrete = _concrete_group(group)
            if concrete is not None and (_complete_cyclic_structure(structure) or _zero(structure)):
                return concrete
    if statement.relation_type is RelationType.ZERO and _zero(right):
        return _concrete_group(left)
    return None


def same_target_group_allows(content: object, *, goal: object) -> bool:
    """Deny another complete concrete claim about the goal's group.

    Exact statement exclusions remain in the screens. No equivalence of
    generators or validity of cyclic orders is asserted here. A direct sum
    containing unresolved group terms is not a complete cyclic presentation.
    """
    target = _complete_claim_group(goal)
    return target is None or _complete_claim_group(content) != target
