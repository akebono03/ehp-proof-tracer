"""Keep Prop 2.5 equality-chain display and record the exact accepted branch."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase177_r17r4r1_prop25_suspension_elision.projection import project_prop25_suspension_elision
from phase177_r17r4r2_prop25_equality_chain import projection
from phase177_r17r4r2_prop25_equality_chain.tests.test_display import chain_fixture
from phase183_r5b4d5_pre_emission_ownership import PreEmissionTransfer
from proof import ProofRule, ProofStep


@pytest.mark.parametrize('m', [3, 4, 5])
@pytest.mark.parametrize('reverse', [False, True])
def test_generic_transfer(m, reverse):
    model = chain_fixture(m, reverse)
    order = tuple(range(len(model.steps)))
    prior = project_prop25_suspension_elision(model, order)
    saved = (model.steps, model.citations, model.step_citation_numbers)
    target = order[-1]
    members = tuple(range(11, target))
    plans, sentences = projection.plan_prop25_equality_chain(model, order, prior)
    assert plans == (PreEmissionTransfer('prop25_equality', members, target, ()),)
    assert set(sentences) == {target}
    assert projection.project_prop25_equality_chain(model, order, prior) == (frozenset(members), sentences)
    assert (model.steps, model.citations, model.step_citation_numbers) == saved
    assert all(a is b for a, b in zip(model.steps, saved[0]))


def test_previously_hidden_symmetry():
    model = chain_fixture(3, True)
    order = tuple(range(len(model.steps)))
    prior = project_prop25_suspension_elision(model, order) | {order[-2]}
    plans, sentences = projection.plan_prop25_equality_chain(model, order, prior)
    assert plans == (PreEmissionTransfer('prop25_equality', (11, 12, 13), 14, (13,)),)
    assert projection.project_prop25_equality_chain(model, order, prior) == (frozenset({11, 12, 13}), sentences)
    assert prior == frozenset(range(2, 11)) | {13}


@pytest.mark.parametrize('guard', ['partial', 'protected', 'cited', 'shared', 'target_hidden'])
def test_declined_chain_has_no_transfer(guard):
    model = chain_fixture(3, True)
    prior = set(project_prop25_suspension_elision(model, tuple(range(len(model.steps)))))
    protected = set()
    if guard == 'partial':
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif guard == 'protected':
        protected.add(12)
    elif guard == 'cited':
        numbers = list(model.step_citation_numbers)
        numbers[13] = (1,)
        model = replace(model, step_citation_numbers=tuple(numbers))
    elif guard == 'shared':
        extra = ProofStep(model.steps[12].conclusion, (model.steps[-1], model.steps[12]), ProofRule.INFERENCE)
        model = replace(model, steps=model.steps + (extra,),
                        step_citation_numbers=model.step_citation_numbers + ((),),
                        root_index=len(model.steps))
    elif guard == 'target_hidden':
        prior.add(14)
    order = tuple(range(len(model.steps)))
    assert projection.plan_prop25_equality_chain(model, order, prior, protected) == ((), {})
    assert projection.project_prop25_equality_chain(model, order, prior, protected) == (frozenset(), {})


def test_actual_group_uses_same_chain_plan(monkeypatch):
    from web_app import create_app

    original = projection.plan_prop25_equality_chain
    captured = []

    def record(model, order, suppressed=(), protected=()):
        plans, sentences = original(model, order, suppressed, protected)
        captured.append(plans)
        return plans, sentences

    monkeypatch.setattr(projection, 'plan_prop25_equality_chain', record)
    app = create_app()
    app.config.update(TESTING=True)
    assert app.test_client().get('/?n=5&k=5').status_code == 200
    assert captured == [(PreEmissionTransfer('prop25_equality', (19, 20, 21), 22, (21,)),)]
