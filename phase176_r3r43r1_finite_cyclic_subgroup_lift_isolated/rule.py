"""Typed finite cyclic subgroup lift at H -> Delta; no public wiring."""
from __future__ import annotations

from math import gcd

from expression import MapApplication, Multiple
from homotopy_groups import FiniteCyclicGroup, TodaDeltaMap, TodaHopfInvariantMap, TodaPrimaryGroup
from map_facts import EHP_DELTA_MAP, EHP_H_MAP
from phase165_r12_r2_quotient_rules import CyclicStructureStatement, KernelMultipleStatement
from phase165_r12_r11_prop42_unified import prop42_exactness_indices
from phase165_r12_r12_ehp_consequences import EHPImageEqualsKernelStatement
from phase165_r14_r6_generic_iso import MapInjective
from phase165_r3_recursive_search import GoalExpansion
from phase171_r2j_r2_cyclic_hopf_surjective.source import _coordinates
from phase169_r10e4_ordered_db_prior.db_prior import group_coordinates, verified_db_step
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from proof import InferenceRule, PremisePattern, ProofRule, Relation, RelationType
from toda_rules import TodaProp42ExactnessStatement

RULE_NAME = "injective Hopf lift of a finite cyclic subgroup through exactness"


def finite_cyclic_subgroup_lift_inputs(
    goal: object, exactness: object, codomain: object, kernel: object, image: object,
) -> tuple[object, ...] | None:
    """Validate five independent obligations without treating them as proofs."""
    if (type(goal) is not CyclicStructureStatement
            or type(goal.group) is not TodaPrimaryGroup
            or type(goal.order) is not int or goal.order < 1
            or type(exactness) is not EHPImageEqualsKernelStatement
            or type(codomain) is not Relation
            or codomain.relation_type is not RelationType.EQUALITY
            or type(codomain.lhs) is not TodaPrimaryGroup
            or type(codomain.rhs) is not FiniteCyclicGroup
            or type(kernel) is not KernelMultipleStatement
            or type(image) is not Relation
            or image.relation_type is not RelationType.EQUALITY
            or type(image.lhs) is not MapApplication
            or type(image.rhs) is not Multiple
            or type(image.rhs.coefficient) is not int):
        return None
    window = exactness.window
    indices = prop42_exactness_indices(TodaProp42ExactnessStatement(window))
    if indices is None or indices[2] != "h_delta":
        return None
    if (window.first_map != EHP_H_MAP or window.second_map != EHP_DELTA_MAP
            or window.source_term != goal.group or window.middle_term != codomain.lhs):
        return None
    a, b, c = window.source_term, window.middle_term, window.target_term
    if (a.sphere_dimension < 2 or b.group_dimension < b.sphere_dimension
            or c.sphere_dimension < 2 or c.group_dimension < c.sphere_dimension):
        return None
    m, q = codomain.rhs.order, kernel.multiple
    if (type(m) is not int or m < 1 or type(q) is not int or q < 1
            or goal.order != m // gcd(m, q)):
        return None
    generator = codomain.rhs.generator
    if (_coordinates(goal.generator) != (a.group_dimension, a.sphere_dimension)
            or _coordinates(generator) != (b.group_dimension, b.sphere_dimension)):
        return None
    delta = TodaDeltaMap(b, c)
    if (type(kernel.map) is not TodaDeltaMap or kernel.map != delta
            or kernel.domain != b or kernel.source_generator != generator):
        return None
    # Strict typed identity only; an alias or equal-looking label is not evidence.
    expected_image = Relation(MapApplication(EHP_H_MAP, goal.generator),
                              Multiple(q, generator), RelationType.EQUALITY)
    if image != expected_image:
        return None
    return MapInjective(TodaHopfInvariantMap(a, b)), exactness, codomain, kernel, image


def finite_cyclic_subgroup_lift_rule(
    goal: CyclicStructureStatement, exactness: EHPImageEqualsKernelStatement,
    codomain: Relation, kernel: KernelMultipleStatement, image: Relation,
    *, bridge=None, proof_target=None,
) -> InferenceRule:
    """An injective H identifies its source with the proved subgroup <qb>."""
    required = finite_cyclic_subgroup_lift_inputs(goal, exactness, codomain, kernel, image)
    if required is None:
        raise ValueError("not a typed finite cyclic subgroup lift")

    cited_context = (isinstance(bridge, RegistryBridgeResult)
                     and group_coordinates(proof_target) is not None)

    def image_verified(step):
        if step.rule is ProofRule.INFERENCE:
            return True
        if not cited_context or step.rule is not ProofRule.GIVEN:
            return False
        linked = linked_cited_steps(bridge, image)
        return len(linked) == 1 and step == linked[0]

    def guard(premises, bindings):
        return (len(premises) == 5
                and all(premises[j].rule is ProofRule.INFERENCE for j in (0, 1, 3))
                and image_verified(premises[4])
                and (premises[2].rule is ProofRule.INFERENCE
                     or (bridge is not None and proof_target is not None
                         and verified_db_step(premises[2], proof_target=proof_target, bridge=bridge)))
                and tuple(step.conclusion for step in premises) == required
                and finite_cyclic_subgroup_lift_inputs(
                    goal, *(step.conclusion for step in premises[1:])) == required)

    return InferenceRule(
        name=RULE_NAME,
        description=("For injective H, exactness Im(H)=Ker(Delta), a cyclic "
                     "codomain of order m generated by b, Ker(Delta)=<qb>, "
                     "and H(a)=qb imply that a generates the source and has "
                     "order m/gcd(m,q). All five premises are independent."),
        premise_patterns=tuple(
            PremisePattern(proof_rule=(None if (j == 2 and bridge is not None
                                       and proof_target is not None) or (j == 4 and cited_context)
                                       else ProofRule.INFERENCE),
                           statement_type=type(item), statement_pattern=item)
            for j, item in enumerate(required)
        ),
        conclusion_pattern=goal,
        match_guard=guard,
    )


def expand_finite_cyclic_subgroup_lift(
    goal: object, exactness: object, codomain: object, kernel: object, image: object,
    *, bridge=None, proof_target=None,
) -> tuple[GoalExpansion, ...]:
    """Construct an isolated candidate from explicit typed witnesses only."""
    required = finite_cyclic_subgroup_lift_inputs(goal, exactness, codomain, kernel, image)
    if required is None:
        return ()
    return (GoalExpansion(
        finite_cyclic_subgroup_lift_rule(goal, exactness, codomain, kernel, image,
                                         bridge=bridge, proof_target=proof_target),
        required,
    ),)
