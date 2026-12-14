"""Finite-order display ownership and the two historical rule-family contracts."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase179_r18_common_finite_order_renderer import projection as common
from phase179_r18_common_finite_order_renderer.tests.test_display import capture_model
from phase179_r18r2_concise_nonzero_renderer import projection as nonzero
from phase179_r25_concise_full_order_renderer import projection as full_order


@pytest.fixture(scope='module', params=[(6, nonzero), (7, full_order)])
def actual_chain(request):
    n, legacy = request.param
    captures = []
    original = common.project_owned_finite_order_chains

    def record(lines, model, owners):
        result = original(lines, model, owners)
        captures.append((list(lines), model, dict(owners), result))
        return result

    with patch.object(common, 'project_owned_finite_order_chains', side_effect=record):
        capture_model(n, 7)
    assert len(captures) == 1
    return legacy, captures[0]


def test_owned_finite_chain_matches_historical_projection(actual_chain):
    legacy, (lines, model, owners, output) = actual_chain
    project = (legacy.project_concise_nonzero_chain if legacy is nonzero
               else legacy.project_concise_full_order_chain)
    assert output != lines
    assert output == project(lines, model)
    assert common.project_owned_finite_order_chains(lines, model, owners) == output
    assert common.project_owned_finite_order_chains(output, model, owners) == output
    assert common.project_owned_finite_order_chains(lines, model, {}) == lines
    assert common.project_owned_finite_order_chains(lines, model, None) == lines


def test_owned_finite_chain_rejects_missing_wrong_and_duplicate_owners(actual_chain):
    legacy, (lines, model, owners, output) = actual_chain
    order, = [i for i, step in enumerate(model.steps)
              if step.inference_rule is not None and step.inference_rule.name == legacy.ORDER_RULE]
    pos, sentence = owners[order]
    missing = dict(owners)
    del missing[order]
    assert common.project_owned_finite_order_chains(lines, model, missing) == lines
    for invalid in ({**owners, order: (pos+1, sentence)},
                    {**owners, order: (pos, 'forged')},
                    {**owners, -1: (pos, sentence)}):
        assert common.project_owned_finite_order_chains(lines, model, invalid) == lines
    changed = list(lines)
    changed.insert(pos, 'unrelated paragraph')
    assert common.project_owned_finite_order_chains(changed, model, owners) == changed
    assert common.project_owned_finite_order_chains(lines, replace(model, root_index=None), owners) == lines
    assert common.project_owned_finite_order_chains(lines, replace(model, open_goals=(model.target,)), owners) == lines


def test_full_order_keeps_independent_consumer_guard(actual_chain):
    legacy, (lines, model, owners, _) = actual_chain
    if legacy is not full_order:
        # The nonzero rule does not move the separately cited equality.
        return
    order, = [step for step in model.steps
              if step.inference_rule is not None and step.inference_rule.name == legacy.ORDER_RULE]
    _, double = order.premises
    extra = replace(double, note='separate recorded consumer')
    modified = replace(model, steps=model.steps + (extra,),
                       step_citation_numbers=model.step_citation_numbers + ((),))
    assert common.project_owned_finite_order_chains(lines, modified, owners) == lines
    assert legacy.project_concise_full_order_chain(lines, modified) == lines
