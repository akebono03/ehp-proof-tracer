"""Preserve the actual multiple-suspension display and expose its accepted transfer."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase179_r33_common_equality_chain_renderer import projection
from phase183_r5b4d5_pre_emission_ownership import PreEmissionTransfer
from web_app import create_app


EXPECTED = PreEmissionTransfer('multiple_suspension', tuple(range(8, 16)), 16, (15,))


@pytest.fixture(scope='module')
def accepted():
    original = projection.plan_multiple_suspension_chain_steps
    calls = []

    def record(model, order, body_by_step, suppressed=(), protected=()):
        saved = (model.steps, model.citations, model.step_citation_numbers)
        args = (model, tuple(order), dict(body_by_step), frozenset(suppressed), frozenset(protected))
        plans, sentences = original(model, order, body_by_step, suppressed, protected)
        assert (model.steps, model.citations, model.step_citation_numbers) == saved
        assert all(a is b for a, b in zip(model.steps, saved[0]))
        calls.append((args, plans, sentences))
        return plans, sentences

    with patch.object(projection, 'plan_multiple_suspension_chain_steps', side_effect=record):
        app = create_app()
        app.config.update(TESTING=True)
        assert app.test_client().get('/?n=9&k=7').status_code == 200
    assert len(calls) == 1
    return calls[0]


def test_actual_public_transfer(accepted):
    args, plans, sentences = accepted
    assert plans == (EXPECTED,)
    assert set(sentences) == {16}
    assert args[3] == frozenset({15})
    assert projection.project_multiple_suspension_chain_steps(*args) == (
        frozenset(range(8, 15)), sentences,
    )


def test_transfer_keeps_sources_distinct_from_new_omissions(accepted):
    args, _, sentences = accepted
    model, order, body, suppressed, protected = args
    saved = (model.steps, model.citations, model.step_citation_numbers, dict(body))
    plans, replacement = projection.plan_multiple_suspension_chain_steps(*args)
    assert plans == (EXPECTED,) and replacement == sentences
    source = set(plans[0].source_indices)
    assert source.intersection(suppressed) == {15}
    assert source.difference(suppressed) == set(range(8, 15))
    assert 16 not in source
    assert (model.steps, model.citations, model.step_citation_numbers, body) == saved
    assert all(a is b for a, b in zip(model.steps, saved[0]))


@pytest.mark.parametrize('guard', [
    'partial', 'open', 'missing_citation', 'protected', 'protected_hidden',
    'target_hidden', 'interrupted', 'duplicate_order',
])
def test_declined_branch_has_no_transfer(accepted, guard):
    args, _, _ = accepted
    model, order, body, suppressed, protected = args
    if guard == 'partial':
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif guard == 'open':
        model = replace(model, open_goals=(model.target,))
    elif guard == 'missing_citation':
        model = replace(model, citations=tuple(c for c in model.citations if c.number != 6))
    elif guard == 'protected':
        protected = protected | {14}
    elif guard == 'protected_hidden':
        protected = protected | {15}
    elif guard == 'target_hidden':
        suppressed = suppressed | {16}
    elif guard == 'interrupted':
        order = list(order)
        order.remove(7)
        order.insert(order.index(14), 7)
    elif guard == 'duplicate_order':
        order = tuple(order) + (14,)
    assert projection.plan_multiple_suspension_chain_steps(
        model, order, body, suppressed, protected,
    ) == ((), {})
    assert projection.project_multiple_suspension_chain_steps(
        model, order, body, suppressed, protected,
    ) == (frozenset(), {})
