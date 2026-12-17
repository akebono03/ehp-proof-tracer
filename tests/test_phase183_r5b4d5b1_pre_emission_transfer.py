"""Explicit provenance from the same accepted Prop 2.5 omission branch."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase177_r17r4r1_prop25_suspension_elision import projection
from phase177_r17r4r1_prop25_suspension_elision.tests.test_display import fixture
from phase183_r5b4d5_pre_emission_ownership import PreEmissionTransfer
from proof import ProofRule, ProofStep


@pytest.mark.parametrize('m', [3, 4, 5])
def test_generic_transfer_record(m):
    model = fixture(m)
    order = tuple(range(len(model.steps)))
    saved = (model.steps, model.step_citation_numbers, model.citations)
    expected = (PreEmissionTransfer('prop25_suspension', tuple(range(2, 11)), 11, ()),)
    assert projection.plan_prop25_suspension_elision(model, order) == expected
    assert projection.project_prop25_suspension_elision(model, order) == frozenset(range(2, 11))
    assert (model.steps, model.step_citation_numbers, model.citations) == saved
    assert all(a is b for a, b in zip(model.steps, saved[0]))


def test_prior_hidden_members_are_distinguished():
    model = fixture(3)
    order = tuple(range(len(model.steps)))
    prior = {2, 4}
    expected = PreEmissionTransfer('prop25_suspension', tuple(range(2, 11)), 11, (2, 4))
    assert projection.plan_prop25_suspension_elision(model, order, prior) == (expected,)
    assert projection.project_prop25_suspension_elision(model, order, prior) == frozenset(range(2, 11))
    assert prior == {2, 4}


@pytest.mark.parametrize('guard', ['partial', 'protected', 'cited', 'shared', 'target_hidden'])
def test_declined_branch_has_no_transfer(guard):
    model = fixture(3)
    suppressed, protected = set(), set()
    if guard == 'partial':
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif guard == 'protected':
        protected.add(9)
    elif guard == 'cited':
        numbers = list(model.step_citation_numbers)
        numbers[9] = (1,)
        model = replace(model, step_citation_numbers=tuple(numbers))
    elif guard == 'shared':
        extra = ProofStep(model.steps[9].conclusion, (model.steps[-1], model.steps[9]), ProofRule.INFERENCE)
        model = replace(model, steps=model.steps + (extra,),
                        step_citation_numbers=model.step_citation_numbers + ((),),
                        root_index=len(model.steps))
    elif guard == 'target_hidden':
        suppressed.add(11)
    order = tuple(range(len(model.steps)))
    assert projection.plan_prop25_suspension_elision(model, order, suppressed, protected) == ()
    assert projection.project_prop25_suspension_elision(model, order, suppressed, protected) == frozenset()


def test_actual_group_uses_same_branch_plan(monkeypatch):
    from web_app import create_app

    original = projection.plan_prop25_suspension_elision
    captured = []

    def record(model, order, suppressed=(), protected=()):
        plans = original(model, order, suppressed, protected)
        captured.append(plans)
        return plans

    monkeypatch.setattr(projection, 'plan_prop25_suspension_elision', record)
    app = create_app()
    app.config.update(TESTING=True)
    assert app.test_client().get('/?n=5&k=5').status_code == 200
    assert captured == [(PreEmissionTransfer('prop25_suspension', tuple(range(5, 19)),
                                             19, (6, 9, 11, 16, 18)),)]
