"""Cited Proposition 4.4, restricted to the positive identity and two cyclic summands."""
from dataclasses import replace

from expression import GeneratorSymbol, HomotopyElement, IteratedSuspension, MapApplication, Suspension
from homotopy_groups import DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup, TodaPrimaryGroup
from map_facts import EHP_H_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import GoalExpansion
from phase165_r52_r27_r5_literature import TodaProp44UniversalStatement
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, verified_db_step
from phase169_r10e5_composite_generator_image.rule import _endpoints
from phase173_r4_r1_lemma54_source_bridge.source import expand_cited_lemma54_hopf
from phase179_r16_cited_short_exact_nonzero_isolated.rule import unique_cited
from proof import (InferenceRule, LiteratureReference, PremisePattern, ProofRule, ProofStep,
                   Relation, RelationType, apply_inference_match, find_inference_matches_for_rule)

RULE_NAME = 'cited Proposition 4.4 transports free and finite cyclic direct sum'
SOURCE = TodaProp44UniversalStatement()


def direct_sum_inputs(goal):
    """Check concrete geometry and literal suspension syntax, not generator names."""
    if (type(goal) is not Relation or goal.relation_type is not RelationType.EQUALITY
            or type(goal.lhs) is not TodaPrimaryGroup or type(goal.rhs) is not DirectSumGroup
            or len(goal.rhs.summands) != 2):
        return None
    i, n = goal.lhs.group_dimension, goal.lhs.sphere_dimension
    if type(i) is not int or type(n) is not int or n < 3 or i != 2*n-1:
        return None
    free, finite = goal.rhs.summands
    if (type(free) is not FreeCyclicGroup or type(finite) is not FiniteCyclicGroup
            or type(finite.order) is not int or finite.order < 2
            or type(free.generator) is not HomotopyElement
            or _endpoints(free.generator) != (i, n)):
        return None
    image = finite.generator
    if type(image) is IteratedSuspension:
        if type(image.exponent) is not int or image.exponent != 1:
            return None
    elif type(image) is not Suspension:
        return None
    beta = image.expression
    if _endpoints(beta) != (i-1, n-1):
        return None
    return free.generator, beta, finite.order


def identity_generator(element, i):
    return (type(element) is HomotopyElement and type(element.generator) is GeneratorSymbol
            and element.generator.family == 'ι' and type(element.generator.index) is int
            and element.generator.index == i and element.dimension == i
            and element.source == i and element.target == i)


def direct_sum_conclusion(source, lower, diagonal, hopf, *, requested):
    """Conditional mathematical constructor. No proof or citation is created here."""
    data = direct_sum_inputs(requested)
    if data is None or type(source) is not TodaProp44UniversalStatement or source != SOURCE:
        return None
    alpha, beta, order = data
    i, n = requested.lhs.group_dimension, requested.lhs.sphere_dimension
    if lower != Relation(TodaPrimaryGroup(i-1,n-1), FiniteCyclicGroup(order,beta), RelationType.EQUALITY):
        return None
    if (type(diagonal) is not Relation or diagonal.relation_type is not RelationType.EQUALITY
            or diagonal.lhs != TodaPrimaryGroup(i,i) or type(diagonal.rhs) is not FreeCyclicGroup
            or not identity_generator(diagonal.rhs.generator,i)):
        return None
    if hopf != Relation(MapApplication(EHP_H_MAP,alpha), diagonal.rhs.generator, RelationType.EQUALITY):
        return None
    return requested


def source_options(bridge, claim):
    """Reuse existing one-clause Lemma 5.4 inference, not a new Hopf theorem."""
    available = tuple(link.step.conclusion for link in bridge.proof_links
                      if isinstance(link.step, ProofStep) and link.step.rule is ProofRule.GIVEN)
    return tuple(option for option in expand_cited_lemma54_hopf(claim, available)
                 if len(option.subgoals) == 1 and unique_cited(bridge, option.subgoals[0]) is not None)


def replay_source(bridge, claim):
    """Find the exact direct source or replay the existing source-clause rule."""
    direct = unique_cited(bridge, claim)
    if direct is not None:
        return direct
    options = source_options(bridge, claim)
    if len(options) != 1:
        return None
    option = options[0]
    leaf = unique_cited(bridge, option.subgoals[0])
    matches = find_inference_matches_for_rule(option.rule, (leaf,))
    if len(matches) != 1:
        return None
    return apply_inference_match(matches[0])


def same_rule(actual, expected):
    """Compare rule metadata apart from freshly constructed guard closures."""
    return (type(actual) is InferenceRule and type(expected) is InferenceRule
            and replace(actual, match_guard=None) == replace(expected, match_guard=None))


def verified_hopf(step, *, bridge):
    if not isinstance(step, ProofStep):
        return False
    expected = replay_source(bridge, step.conclusion)
    if expected is None:
        return False
    if expected.rule is ProofRule.GIVEN:
        return step == expected
    return (step.rule is ProofRule.INFERENCE and step.conclusion == expected.conclusion
            and step.premises == expected.premises and step.note == expected.note
            and step.foundational_reference == expected.foundational_reference
            and same_rule(step.inference_rule, expected.inference_rule))


def cited_direct_sum_rule(goal, lower, diagonal, hopf, *, bridge, proof_target):
    if direct_sum_conclusion(SOURCE, lower, diagonal, hopf, requested=goal) != goal:
        raise ValueError('invalid Proposition 4.4 direct sum premises')
    expected = (SOURCE,lower,diagonal,hopf)

    def guard(premises, bindings):
        if (not isinstance(bridge, RegistryBridgeResult) or goal != proof_target
                or len(premises) != 4 or tuple(p.conclusion for p in premises) != expected):
            return False
        source = unique_cited(bridge,SOURCE)
        return (source is not None and premises[0] == source
                and verified_db_step(premises[1], proof_target=proof_target, bridge=bridge)
                and verified_db_step(premises[2], proof_target=proof_target, bridge=bridge)
                and verified_hopf(premises[3], bridge=bridge))

    return InferenceRule(name=RULE_NAME,
        description=('Specialize Proposition 4.4 using the proved positive Hopf identity. '
                     'Transport the finite cyclic generator by suspension and the free '
                     'identity generator by composition with alpha.'),
        premise_patterns=tuple(PremisePattern(statement_type=type(p),statement_pattern=p) for p in expected),
        conclusion_pattern=goal,match_guard=guard,
        literature_reference=LiteratureReference(label='Toda Proposition 4.4',locator='Proposition 4.4'))


def expand_cited_direct_sum(goal, *, bridge, proof_target):
    data = direct_sum_inputs(goal)
    if (data is None or goal != proof_target or not isinstance(bridge, RegistryBridgeResult)
            or unique_cited(bridge,SOURCE) is None):
        return ()
    alpha, beta, order = data
    i,n = goal.lhs.group_dimension,goal.lhs.sphere_dimension
    lower = admitted_prior_group_step(TodaPrimaryGroup(i-1,n-1),proof_target=proof_target,bridge=bridge)
    diagonal = admitted_prior_group_step(TodaPrimaryGroup(i,i),proof_target=proof_target,bridge=bridge)
    if lower is None or diagonal is None or type(diagonal.conclusion.rhs) is not FreeCyclicGroup:
        return ()
    hopf = Relation(MapApplication(EHP_H_MAP,alpha),diagonal.conclusion.rhs.generator,RelationType.EQUALITY)
    if (direct_sum_conclusion(SOURCE,lower.conclusion,diagonal.conclusion,hopf,requested=goal) != goal
            or replay_source(bridge,hopf) is None):
        return ()
    premises = (SOURCE,lower.conclusion,diagonal.conclusion,hopf)
    return (GoalExpansion(cited_direct_sum_rule(goal,*premises[1:],bridge=bridge,proof_target=proof_target),premises),)


def verified_direct_sum(step, *, bridge, proof_target):
    if (not isinstance(step,ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.conclusion != proof_target or len(step.premises) != 4
            or step.note is not None or step.foundational_reference is not None):
        return False
    options = expand_cited_direct_sum(step.conclusion,bridge=bridge,proof_target=proof_target)
    if len(options) != 1 or not same_rule(step.inference_rule,options[0].rule):
        return False
    matches = find_inference_matches_for_rule(options[0].rule,step.premises)
    return len(matches) == 1 and apply_inference_match(matches[0]).conclusion == step.conclusion
