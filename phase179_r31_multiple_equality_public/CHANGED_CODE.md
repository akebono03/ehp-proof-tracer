# R31 変更コード

## 既存 provider の import 全体

```python
from __future__ import annotations

from expression import Composition, GeneratorSymbol, HomotopyElement, IteratedSuspension, Multiple, Sum, Suspension
from phase165_r14_r6_generic_iso import GeneratorImage
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10b_registered_stable_family_binding.family_registry import registered_stable_family_pair
from phase175_r4r7_prop25_typed_composition.rule import typed_endpoints
from phase177_r5_general_suspension_equality_isolated.rule import (
    expand_iterated_notation_equality, expand_suspension_image_equality,
    suspension_image_input,
)
from proof import Relation, RelationType
from relation_rules import (
    equality_preserved_under_multiple_inference_rule,
    equality_transitivity_inference_rule,
    suspension_preserves_equality_inference_rule,
)
```

## 追加位置

`expand_public_suspension_equality` の直前に追加し、既存関数全体を置換する。

```python
def expand_public_multiple_equality(goal: object) -> tuple[GoalExpansion, ...]:
    """Propose the equality before multiplying; never cancel a multiple."""
    if (type(goal) is not Relation or goal.relation_type is not RelationType.EQUALITY
            or goal.source is not None or goal.note is not None
            or type(goal.lhs) is not Multiple or type(goal.rhs) is not Multiple):
        return ()
    lhs, rhs = goal.lhs, goal.rhs
    if (type(lhs.coefficient) is not int or type(rhs.coefficient) is not int
            or lhs.coefficient != rhs.coefficient or lhs.coefficient == 0
            or lhs.expression == rhs.expression):
        return ()
    span = typed_endpoints(lhs.expression)
    if span is None or typed_endpoints(rhs.expression) != span:
        return ()
    return (GoalExpansion(
        equality_preserved_under_multiple_inference_rule(lhs.coefficient),
        (Relation(lhs.expression, rhs.expression),),
    ),)


def expand_public_suspension_equality(goal: object, available: tuple[object, ...] = ()) -> tuple[GoalExpansion, ...]:
    """Reuse R5 and existing congruence/transitivity; no new inference rule."""
    if not isinstance(available, tuple):
        raise TypeError('available must be tuple')
    if (type(goal) is not Relation or goal.relation_type is not RelationType.EQUALITY
            or goal.source is not None or goal.note is not None or goal.lhs == goal.rhs):
        return ()
    lhs, rhs = goal.lhs, goal.rhs
    span = typed_endpoints(lhs)
    if span is None or typed_endpoints(rhs) != span:
        return ()
    notation = expand_iterated_notation_equality(goal)
    if notation:
        return notation
    options = []
    if type(lhs) is IteratedSuspension and type(lhs.exponent) is int and lhs.exponent == 2:
        x = lhs.expression
        if middle_candidates(x, rhs, available):
            nested = Suspension(Suspension(x))
            options.append(GoalExpansion(equality_transitivity_inference_rule(),
                                         (Relation(lhs, nested), Relation(nested, rhs))))
    elif type(lhs) is Suspension:
        if type(rhs) is Suspension:
            premise = Relation(lhs.expression, rhs.expression)
            if premise.lhs != premise.rhs:
                options.append(GoalExpansion(suspension_preserves_equality_inference_rule(), (premise,)))
        if type(lhs.expression) is Suspension:
            x = lhs.expression.expression
            for y in middle_candidates(x, rhs, available):
                middle = Suspension(y)
                if middle != rhs and middle != lhs:
                    options.append(GoalExpansion(equality_transitivity_inference_rule(),
                                                 (Relation(lhs, middle), Relation(middle, rhs))))
        options.extend(expand_suspension_image_equality(goal))
    options.extend(expand_public_multiple_equality(goal))
    return tuple(options)
```

## R29 過去状態の表示テスト

モジュールの既存 import は変更しない。テスト関数全体を置換する。

```python
def test_existing_complete_and_partial_display_unchanged():
    from phase177_r6_general_suspension_public import provider

    # Keep the historical partial control, not a permanent restriction on n=9.
    for n,k in ((4,3),(9,7)):
        if n == 9:
            with patch.object(provider, 'expand_public_multiple_equality', return_value=()):
                row,_,result,model,_=capture(n,k)
        else:
            row,_,result,model,_=capture(n,k)
        old=baseline(result,model)
        assert render_model_backed_narrative_markdown(result,model)==old
        if n==4:
            assert row['status']=='complete' and row['trust_verified']
        else:
            assert row['status'] in ('partial','search_failed') and not row['trust_verified']
```

## 新規テスト（ファイル全体）

```python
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

```

## R31R1: changes.py の基準定数と変更関数全文

```python
HEAD = '340c936f48ade6a19054021b28a42846c5cb69ce'
SOURCE_PINS = {
    'phase177_r6_general_suspension_public/provider.py': 'd996b74261f3bd6cc439cb6baaf70579b8435bc9',
    'phase179_r29_common_direct_sum_renderer/tests/test_display.py': 'ba8ab0d0384597883b88e869884374d1cb31a026',
    'relation_rules.py': '0da057f35b7ebd51b31c247e04bc4b15b1dcff9e',
    'phase165_r52_r9_shared_math.py': '33defea178a3a33207688aee4bfa4ae1fc5da34c',
}

def plan():
    if git('rev-parse', 'HEAD') != HEAD or git('rev-parse', 'origin/develop') != HEAD:
        raise SystemExit('HEAD_MISMATCH: expected committed R30 baseline ' + HEAD)
    if git('status', '--porcelain', '--untracked-files=no'):
        raise SystemExit('TRACKED_WORKTREE_NOT_CLEAN')
    for path, expected in SOURCE_PINS.items():
        if git('rev-parse', 'HEAD:' + path) != expected:
            raise SystemExit('SOURCE_PIN_MISMATCH: ' + path)
    print('R31R1_SOURCE_PINS=VERIFIED')
    original, crlf = read(PROVIDER)
    new = replace_once(original, OLD_IMPORT, NEW_IMPORT, str(PROVIDER)+' import')
    new = replace_once(new, OLD_FUNCTION, HELPER + NEW_FUNCTION, str(PROVIDER)+' function')
    historical, hist_crlf = read(HISTORICAL)
    # The historical control may already have been corrected on the local R29R1 route.
    # Never rewrite an unknown function; fail closed rather than remove its assertions.
    updated = replace_once(historical, OLD_HIST, NEW_HIST, str(HISTORICAL)+' historical function')
    ast.parse(new); ast.parse(updated)
    return ((PROVIDER, new, crlf), (HISTORICAL, updated, hist_crlf))
```
