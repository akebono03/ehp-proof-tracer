"""A typed chain is selected independently of its display representation."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r29_common_direct_sum_renderer.tests.test_display import capture
from phase179_r33_common_equality_chain_renderer import projection
from proof import ProofRule, ProofStep


@pytest.fixture(scope='module')
def live():
    row, _, result, model, view = capture(9, 7)
    assert row['trust_verified'] and row['status'] == 'complete'
    assert view.key == 'generic-complete-proof'
    scope = root_ancestor_step_indices(model.steps, model.root_index, allow_equal=False)
    matches = [(i, data) for i in scope
               if (data := projection.chain_inputs(model, model.steps[i], scope)) is not None]
    (i, data), = matches
    return result, model, scope, i, data


def test_typed_chain_does_not_render_equations(live, monkeypatch):
    _, model, scope, i, expected = live

    def forbidden(*args, **kwargs):
        raise AssertionError('typed chain selection must not render equations')

    monkeypatch.setattr(projection, 'equation', forbidden)
    monkeypatch.setattr(projection, '_group_proof_statement_latex', forbidden)
    actual = projection.chain_inputs(model, model.steps[i], scope)
    assert actual == expected
    assert all(a is b for a, b in zip(actual[:4], expected[:4]))


def test_display_guard_remains_fail_closed(live, monkeypatch):
    result, model, scope, i, expected = live
    inputs = []
    real = projection.project_multiple_suspension_chain

    def record(lines, received_model):
        inputs.append((list(lines), received_model))
        return real(lines, received_model)

    with patch.object(projection, 'project_multiple_suspension_chain_steps',
                      return_value=(frozenset(), {})), patch.object(
            projection, 'project_multiple_suspension_chain', side_effect=record):
        render_model_backed_narrative_markdown(result, model)
    (baseline, received_model), = inputs
    assert received_model is model
    assert real(baseline, model) != baseline
    monkeypatch.setattr(projection, 'equation', lambda *_: None)
    assert projection.chain_inputs(model, model.steps[i], scope) == expected
    assert projection.project_multiple_suspension_chain(baseline, model) == baseline


def test_external_consumer_of_chain_is_protected(live):
    _, model, scope, i, expected = live
    named = expected[0]
    extra = ProofStep(named.conclusion, (named,), ProofRule.INFERENCE)
    changed = replace(model, steps=model.steps + (extra,),
                      step_citation_numbers=model.step_citation_numbers + ((),))
    assert projection.chain_inputs(changed, changed.steps[i], scope) is None


def test_typed_chain_uses_common_transitivity(live, monkeypatch):
    _, model, scope, i, _ = live
    calls = []

    def reject(*claims):
        calls.append(claims)
        return False

    monkeypatch.setattr(projection, 'is_transitivity', reject)
    assert projection.chain_inputs(model, model.steps[i], scope) is None
    named = model.steps[i].premises[2]
    assert calls == [(named.conclusion, *(p.conclusion for p in named.premises))]
