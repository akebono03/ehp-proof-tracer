"""Common suppression provenance; synthetic layout guards and actual publication."""
from types import SimpleNamespace

import pytest

from expression import GeneratorSymbol, HomotopyElement
from phase165_r52_partial_proof import ProofSearchStatus
from phase176_r3r55_equality_display_isolated import projection as equality
from proof import ProofRule, Relation


def _element(name):
    return HomotopyElement(name, 4, 5, 4, GeneratorSymbol(name, 4))


def _step(conclusion, premises=(), rule=ProofRule.INFERENCE):
    # This fixture exercises display-policy guards, not proof certification.
    return SimpleNamespace(conclusion=conclusion, premises=premises, rule=rule,
                           inference_rule=object() if rule is ProofRule.INFERENCE else None)


def _model(*, multi=False):
    a, b, c = (_element(name) for name in ('a', 'b', 'c'))
    first = _step(Relation(a, b), rule=ProofRule.GIVEN)
    reverse = _step(Relation(b, a), (first,))
    root = _step(Relation(a, b), (reverse,))
    steps = (first, reverse, root)
    if multi:
        # A second root uses the same retained source; neither root is hidden.
        steps += (_step(Relation(a, c), (first,)),)
    return SimpleNamespace(status=ProofSearchStatus.COMPLETE, open_goals=(), steps=steps,
        root_index=None if multi else 2, root_indices=(2, 3) if multi else (2,),
        hypothesis_indices=(), step_citation_numbers=((1,), (), ()) + (((),) if multi else ()))


@pytest.fixture
def display_math(monkeypatch):
    monkeypatch.setattr(equality, 'rendered_math', lambda rel: 'a=b')


@pytest.mark.parametrize('multi', [False, True])
def test_symmetry_plan_retains_exact_parent_and_protects_roots(display_math, multi):
    model = _model(multi=multi)
    order = tuple(range(len(model.steps)))
    before = tuple(model.steps)
    expected = {1: equality.EqualitySuppression('symmetry_of_retained_equality', (0,), (0,))}
    assert equality.plan_equality_suppression(model, order) == expected
    assert all(a is b for a, b in zip(before, model.steps))
    assert equality.project_redundant_equalities(model, order) == (
        {} if multi else {1: 'symmetry_of_retained_equality'})


@pytest.mark.parametrize('guard', ['protected', 'protected_parent', 'hidden_parent',
    'direct_citation', 'hypothesis', 'wrong_order', 'duplicate_order', 'partial', 'open'])
def test_common_plan_declines_unavailable_or_unverified_shape(display_math, guard):
    model = _model()
    order, hidden, protected = (0, 1, 2), (), ()
    if guard == 'protected':
        protected = (1,)
    elif guard == 'protected_parent':
        protected = (0,)
    elif guard == 'hidden_parent':
        hidden = (0,)
    elif guard == 'direct_citation':
        model.step_citation_numbers = ((1,), (2,), ())
    elif guard == 'hypothesis':
        model.hypothesis_indices = (1,)
    elif guard == 'wrong_order':
        order = (1, 0, 2)
    elif guard == 'duplicate_order':
        order = (0, 1, 1, 2)
    elif guard == 'partial':
        model.status = ProofSearchStatus.PARTIAL
    elif guard == 'open':
        model.open_goals = ('pending',)
    assert equality.plan_equality_suppression(model, order, hidden, protected) == {}


def test_rendered_identity_is_not_sufficient(display_math):
    model = _model()
    a, c = (_element(name) for name in ('a', 'c'))
    model.steps[1].conclusion = Relation(c, a)
    assert equality.plan_equality_suppression(model, (0, 1, 2)) == {}


def test_actual_group_calls_common_plan_with_legacy_reason_counts(monkeypatch):
    from collections import Counter
    from web_app import create_app

    real = equality.plan_equality_suppression
    observed = []

    def capture(model, order, already_hidden=(), protected=()):
        plan = real(model, order, already_hidden, protected)
        positions = {id(step): i for i, step in enumerate(model.steps)}
        assert not set(plan).intersection(set(protected) | set(already_hidden) | {model.root_index})
        for i, entry in plan.items():
            assert entry.premise_indices == tuple(positions[id(p)] for p in model.steps[i].premises)
            assert entry.witness_indices
            assert not set(entry.witness_indices).intersection(plan)
            assert set(entry.witness_indices) <= set(order) - set(already_hidden)
        observed.append(Counter(entry.reason for entry in plan.values()))
        return plan

    def legacy(*args, **kwargs):
        pytest.fail('Production called the old suppression adapter')

    monkeypatch.setattr(equality, 'plan_equality_suppression', capture)
    monkeypatch.setattr(equality, 'project_redundant_equalities', legacy)
    app = create_app()
    app.config.update(TESTING=True)
    response = app.test_client().get('/?n=3&k=5')
    assert response.status_code == 200
    assert observed == [Counter({'symmetry_of_retained_equality': 2,
        'same_cited_suspension_witness': 3, 'composition_of_notation_identity': 4,
        'transitivity_of_notation_identities': 2,
        'retained_equality_followed_by_notation_identity': 1,
        'strict_notation_transport_of_retained_equality': 1,
        'finite_cyclic_structure_repeated_by_root': 1})]
