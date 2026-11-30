"""Exercise the real repository's cited and ordered-DB premise contracts."""
from dataclasses import replace

import pytest

from expression import MapApplication, Multiple, Suspension
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
from map_facts import EHP_E_MAP
from phase165_r3_recursive_search import _typed_reference_steps
from phase165_r14_r6_generic_iso import MapInjective
from phase165_r52_r9_shared_math import build_shared_typed_bridge, shared_expansion_provider
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import admitted_prior_group_step, exact_prior_database_result, verified_db_step
from phase171_r2j_r4_r7_nonzero_nu_order.source import (
    NonZeroGroupElement, FiniteElementOrder,
    expand_public_order_four_from_nonzero_double,
)
from phase179_r12_lemma514_source_isolated.source import canonical_lemma514
from phase179_r14_cited_short_exact_cardinality_isolated.source import canonical_514
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    INJECTION_RULE, IMAGE_RULE, DOUBLE_RULE, RULE_NAMES,
    cited_injection_rule, cited_image_rule, cited_double_rule,
    expand_cited_short_exact_nonzero, image_from_equality, injection_from_sequence,
    unique_cited, valid_image,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule


def derive(option, parents):
    assert option.subgoals == tuple(p.conclusion for p in parents)
    match, = find_inference_matches_for_rule(option.rule, parents)
    step = apply_inference_match(match)
    assert step.rule is ProofRule.INFERENCE and step.premises == parents
    return step


@pytest.fixture(scope='module')
def public():
    return build_shared_typed_bridge()


@pytest.fixture(params=(0, 1))
def case(public, request):
    index = request.param
    seq = canonical_514()[index]
    eq = canonical_lemma514()[5 if index == 0 else 3]
    target = exact_prior_database_result(6+index, 7)
    assert target.lhs == seq.middle_group
    active = screen_independent_sources_for_derived_goal(public, goal=target)
    prior = admitted_prior_group_step(seq.source_group, proof_target=target, bridge=active)
    assert prior is not None and verified_db_step(prior, proof_target=target, bridge=active)
    assert prior.conclusion.rhs.generator == eq.rhs.expression
    seq_leaf = unique_cited(active, seq)
    eq_leaf = unique_cited(active, eq)
    assert seq_leaf is not None and eq_leaf is not None
    assert seq_leaf.inference_rule.literature_reference.locator == '(5.14)'
    assert eq_leaf.inference_rule.literature_reference.locator == 'Lemma 5.14'
    goal = NonZeroGroupElement(seq.middle_group, eq.lhs)
    image = NonZeroGroupElement(seq.middle_group, MapApplication(EHP_E_MAP, eq.rhs.expression))
    injection = MapInjective(seq.injection)
    return active, target, prior, seq_leaf, eq_leaf, goal, image, injection


def replay(case):
    active, target, prior, seq, eq, goal, image, injection = case

    def option(statement, name, expected):
        matches = tuple(o for o in expand_cited_short_exact_nonzero(
            statement, bridge=active, proof_target=target,
        ) if o.rule.name == name and o.subgoals == expected)
        assert len(matches) == 1
        return matches[0]

    inject_option = option(injection, INJECTION_RULE, (seq.conclusion,))
    inject_step = derive(inject_option, (seq,))
    image_option = option(image, IMAGE_RULE, (prior.conclusion, injection))
    image_step = derive(image_option, (prior, inject_step))
    double_option = option(goal, DOUBLE_RULE, (eq.conclusion, image))
    double_step = derive(double_option, (eq, image_step))
    assert (inject_step.conclusion, image_step.conclusion, double_step.conclusion) == (injection, image, goal)
    return (inject_option, image_option, double_option), (inject_step, image_step, double_step)


def test_real_cited_nonzero_ancestry(case):
    active, target, prior, seq, eq, goal, image, injection = case
    options, steps = replay(case)
    assert steps[0].premises == (seq,)
    assert steps[1].premises == (prior, steps[0])
    assert steps[2].premises == (eq, steps[1])
    assert all(s.rule is ProofRule.GIVEN for s in (prior, seq, eq))
    for claim in (goal, image, injection, target):
        assert not _typed_reference_steps(active, claim)
    # R16 does not add an element-order rule. For a group of cardinality four,
    # the unchanged Phase 171 provider already consumes this exact nonzero goal.
    if target.rhs.order == 4:
        order = FiniteElementOrder(target.lhs, target.rhs.generator, 4)
        old, = expand_public_order_four_from_nonzero_double(order)
        assert old.subgoals[1] == goal
    assert not expand_cited_short_exact_nonzero(target, bridge=active, proof_target=target)
    print('PHASE179_R16_ISOLATED_DOUBLE_NONZERO_N'+str(goal.group.sphere_dimension)+'=VERIFIED')


def test_forged_or_missing_cited_leaves_rejected(case):
    active, target, prior, seq, eq, goal, image, injection = case
    options, steps = replay(case)
    for index, leaf in ((0, seq), (2, eq)):
        option = options[index]
        parents = steps[index].premises
        for forged in (ProofStep(leaf.conclusion, (), ProofRule.GIVEN),
                       replace(leaf, note='forged'), replace(leaf, rule=ProofRule.INFERENCE),
                       replace(leaf, premises=(prior,))):
            assert not find_inference_matches_for_rule(option.rule, (forged,)+parents[1:])
        link, = [l for l in active.proof_links if l.step == leaf]
        for modified in (replace(active, proof_links=tuple(l for l in active.proof_links if l != link)),
                         replace(active, proof_links=active.proof_links+(link,))):
            statement = steps[index].conclusion
            assert not any(o.rule.name == option.rule.name for o in expand_cited_short_exact_nonzero(
                statement, bridge=modified, proof_target=target))
            if index == 0:
                rule = cited_injection_rule(injection, seq.conclusion, bridge=modified)
            else:
                rule = cited_double_rule(goal, eq.conclusion, image, bridge=modified, proof_target=target)
            assert not find_inference_matches_for_rule(rule, parents)


def test_forged_db_or_inference_ancestors_rejected(case):
    active, target, prior, seq, eq, goal, image, injection = case
    options, steps = replay(case)
    for forged in (ProofStep(prior.conclusion, (), ProofRule.GIVEN),
                   replace(prior, note='forged'), replace(prior, rule=ProofRule.INFERENCE),
                   ProofStep(prior.conclusion, (seq,), ProofRule.INFERENCE)):
        assert not find_inference_matches_for_rule(options[1].rule, (forged, steps[0]))
    for forged in (ProofStep(injection, (), ProofRule.INFERENCE),
                   replace(steps[0], rule=ProofRule.GIVEN),
                   replace(steps[0], premises=(eq,)),
                   replace(steps[0], premises=(replace(seq, note='forged'),))):
        assert not find_inference_matches_for_rule(options[1].rule, (prior, forged))
    for forged in (ProofStep(image, (), ProofRule.INFERENCE),
                   replace(steps[1], rule=ProofRule.GIVEN),
                   replace(steps[1], premises=(replace(prior, note='forged'),steps[0])),
                   replace(steps[1], premises=(prior,replace(steps[0], premises=(eq,))))):
        assert not find_inference_matches_for_rule(options[2].rule, (eq, forged))
    for option, step in zip(options, steps):
        for i in range(len(step.premises)):
            assert not find_inference_matches_for_rule(option.rule, step.premises[:i]+step.premises[i+1:])
    # The actual target group can never be adopted as its own prior.
    assert not expand_cited_short_exact_nonzero(image, bridge=active, proof_target=prior.conclusion)


def test_wrong_geometry_generator_and_coefficient_rejected(case):
    active, target, prior, seq, eq, goal, image, injection = case
    statement = seq.conclusion
    assert injection_from_sequence(replace(statement, injection=statement.projection)) is None
    assert injection_from_sequence(replace(statement, middle_group=statement.source_group)) is None
    assert not valid_image(image, replace(prior.conclusion, rhs=replace(prior.conclusion.rhs, order=1)), injection)
    assert not valid_image(image, replace(prior.conclusion, rhs=replace(prior.conclusion.rhs, order=True)), injection)
    assert not valid_image(image, replace(prior.conclusion, rhs=replace(
        prior.conclusion.rhs, generator=eq.conclusion.lhs.expression)), injection)
    assert not valid_image(image, prior.conclusion, MapInjective(TodaSuspensionMap(
        statement.source_group, TodaPrimaryGroup(20, 10))))
    wrong = replace(eq.conclusion, rhs=Suspension(eq.conclusion.lhs.expression))
    assert image_from_equality(goal, wrong) is None
    for coefficient in (0, 1, 3, True):
        altered = Multiple(coefficient, eq.conclusion.lhs.expression)
        assert image_from_equality(replace(goal, element=altered), replace(eq.conclusion, lhs=altered)) is None
    assert image_from_equality(replace(goal, group=statement.source_group), eq.conclusion) is None
    assert not expand_cited_short_exact_nonzero(goal, bridge=active, proof_target=None)


def test_default_provider_remains_unconnected(case):
    from phase179_r17_cited_short_exact_nonzero_public.historical import (
        without_r16_public_connection,
    )

    active, target, prior, seq, eq, goal, image, injection = case
    with without_r16_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        assert not any(o.rule.name in RULE_NAMES for o in provider(goal))
        assert not any(o.rule.name in RULE_NAMES for o in provider(injection))
        assert not any(o.rule.name in RULE_NAMES for o in provider(image))
