"""Typed candidate, replay, and actual trusted public proof (not seeded replay)."""
from dataclasses import replace
from unittest.mock import patch


from expression import HomotopyElement, Multiple, Suspension
from phase165_r3_recursive_search import _typed_reference_steps
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase177_r6_general_suspension_public import provider
from phase179_r29_common_direct_sum_renderer.tests.test_display import capture
from proof import ProofRule, Relation, RelationType, apply_inference_match, find_inference_matches_for_rule

RULE = 'equality preserved under multiple'


def test_general_typed_candidate_and_replay():
    x = HomotopyElement('x', 4, 7, 4)
    y = HomotopyElement('y', 5, 8, 5)
    premise = Relation(y, Suspension(x))
    for coefficient in (1, 2, -3, 7):
        target = Relation(Multiple(coefficient, y), Multiple(coefficient, Suspension(x)))
        option, = provider.expand_public_multiple_equality(target)
        assert option.rule.name == RULE and option.subgoals == (premise,)
        assert any(o.rule.name == RULE and o.subgoals == (premise,)
                   for o in provider.expand_public_suspension_equality(target))
        assert not find_inference_matches_for_rule(option.rule, ())
        reverse, = provider.expand_public_multiple_equality(Relation(target.rhs, target.lhs))
        assert reverse.subgoals == (Relation(premise.rhs, premise.lhs),)


def test_reject_unsupported_equalities():
    x = HomotopyElement('x', 4, 7, 4)
    y = HomotopyElement('y', 4, 7, 4)
    z = HomotopyElement('z', 5, 8, 5)
    valid = Relation(Multiple(2, x), Multiple(2, y))
    for goal in (Relation(x, y), Relation(Multiple(2,x), Multiple(3,y)),
                 Relation(Multiple(True,x), Multiple(1,y)),
                 Relation(Multiple(1,x), Multiple(True,y)),
                 Relation(Multiple(0,x), Multiple(0,y)),
                 Relation(Multiple(2,x), Multiple(2,z)),
                 Relation(Multiple(2,x), Multiple(2,x)),
                 replace(valid, note='not canonical'),
                 replace(valid, relation_type=RelationType.ZERO)):
        assert not provider.expand_public_multiple_equality(goal)


def ancestry(root):
    seen = set()
    def walk(step):
        if id(step) in seen:
            return
        seen.add(id(step))
        yield step
        for parent in step.premises:
            yield from walk(parent)
    return tuple(walk(root))


def test_actual_n9_verified_public_ancestry():
    row, context, result, model, view = capture(9, 7)
    target = exact_prior_database_result(9, 7)
    assert context['goal'] == result.conclusion == target
    assert row['status'] == 'complete' and row['web_key'] == 'generic-complete-proof'
    assert row['trust_verified'] is True
    assert row['open_goal_count'] == row['target_given_count'] == 0
    assert not result.open_goals and model.root_index is not None
    assert not _typed_reference_steps(context['bridge'], target)
    root = model.steps[model.root_index]
    assert root.conclusion == target and root.rule is ProofRule.INFERENCE
    nodes = ancestry(root)
    assert all(any(s is accepted for accepted in result.proven_steps) for s in nodes)
    sigma9 = target.rhs.generator
    # Construct the exact typed source generator without relying on a display name.
    from expression import GeneratorSymbol
    sigma8 = HomotopyElement('σ₈', 8, 15, 8, GeneratorSymbol('σ', 8))
    alias = Relation(Multiple(2, sigma9), Multiple(2, Suspension(sigma8)))
    matches = [s for s in nodes if s.inference_rule is not None and s.inference_rule.name == RULE
               and s.conclusion in (alias, Relation(alias.rhs, alias.lhs))]
    assert matches, 'No verified integer-multiple equality in the accepted root ancestry'
    for step in matches:
        assert step.rule is ProofRule.INFERENCE
        assert len(step.premises) == 1
        assert step.premises[0].conclusion == Relation(step.conclusion.lhs.expression, step.conclusion.rhs.expression)
        match, = find_inference_matches_for_rule(step.inference_rule, step.premises)
        assert apply_inference_match(match).conclusion == step.conclusion
    given = [s for s in nodes if s.rule is ProofRule.GIVEN]
    locators = {s.inference_rule.literature_reference.locator for s in given
                if s.inference_rule is not None and s.inference_rule.literature_reference is not None}
    assert 'Lemma 5.14' in locators
    assert 'Chapter V, σ-family definition (after Lemma 5.14)' in locators
    assert all(s.conclusion != target for s in given)
    print('R31_N9_PUBLIC_ROOT=VERIFIED')
    print('R31_N9_ANCESTRY_COUNT='+str(len(nodes)))
    print('R31_N9_CITATIONS='+str(len(model.citations)))


def test_historical_connection_disabled():
    with patch.object(provider, 'expand_public_multiple_equality', return_value=()):
        row, _, result, _, _ = capture(9, 7)
    assert row['status'] == 'partial' and not row['trust_verified']
    assert result.open_goals


def test_n8_control():
    row, _, result, model, _ = capture(8, 7)
    assert row['status'] == 'complete' and row['trust_verified']
    assert row['open_goal_count'] == row['target_given_count'] == 0
    assert row['proven_step_count'] == 5 and len(model.citations) == 4
    assert not result.open_goals
