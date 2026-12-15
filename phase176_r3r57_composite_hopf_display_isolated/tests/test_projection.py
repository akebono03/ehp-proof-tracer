"""Real verified narrative fixture and fail-closed projection guards."""
from dataclasses import replace

import pytest

from phase176_r3r57_composite_hopf_display_isolated.audit import capture
from phase176_r3r57_composite_hopf_display_isolated.projection import project_composite_hopf_chain


@pytest.fixture(scope='module')
def verified():
    # The isolated tests exercise the uncompressed, verified public model.
    from unittest.mock import patch
    from phase176_r3r57_composite_hopf_display_isolated import projection
    from phase176_r3r58_finite_cyclic_lift_display_isolated import projection as lift
    with patch.object(projection, 'project_composite_hopf_chain',
                      lambda markdown, model: (markdown, {})), patch.object(
                          lift, 'project_finite_cyclic_lift',
                          lambda markdown, model: (markdown, {})):
        return capture()


def test_real_chain_and_idempotence(verified):
    _, (_, model, markdown), _ = verified
    shadow, plan = project_composite_hopf_chain(markdown, model)
    assert plan['chain_indices'] == list(range(14,26))
    assert plan['summary'] in shadow
    assert plan['retained_witness'] in shadow
    assert project_composite_hopf_chain(shadow, model) == (shadow,{})


def test_partial_missing_source_and_missing_anchor(verified):
    _, (_, model, markdown), (_, partial_model, partial) = verified
    assert project_composite_hopf_chain(partial, partial_model) == (partial,{})
    missing = replace(model, citations=tuple(replace(c, assertion_ids=()) for c in model.citations))
    assert project_composite_hopf_chain(markdown, missing) == (markdown,{})
    _, plan = project_composite_hopf_chain(markdown, model)
    broken = markdown.replace(plan['retained_witness'], 'unmatched witness')
    assert project_composite_hopf_chain(broken, model) == (broken,{})


def test_ambiguous_or_interrupted_display(verified):
    _, (_, model, markdown), _ = verified
    _, plan = project_composite_hopf_chain(markdown, model)
    witness = plan['retained_witness']
    for changed in (markdown.replace(witness, witness+'\n\n'+witness),
                    markdown.replace(witness, witness+'\n\nOther proof statement.')):
        assert project_composite_hopf_chain(changed, model) == (changed,{})


def test_composite_chain_uses_common_exact_graph_context(verified, monkeypatch):
    from phase168_r3_3_proof_narrative_model import narrative_graph_context
    from phase176_r3r57_composite_hopf_display_isolated import projection

    _, (_, model, markdown), _ = verified
    scope, _, _, _ = narrative_graph_context(model)
    expected = projection.match_chain(model, scope, 25)
    assert expected is not None and expected[1] == tuple(range(14, 26))
    assert expected[2] == (6, 7)
    expected_projection = projection.project_composite_hopf_chain(markdown, model)
    assert expected_projection[1]['chain_indices'] == list(range(14, 26))
    calls = []

    def observe(value):
        calls.append(value)
        return narrative_graph_context(value)

    monkeypatch.setattr(projection, 'narrative_graph_context', observe)
    actual = projection.match_chain(model, scope, 25)
    assert actual == expected and all(a is b for a, b in zip(actual[0], expected[0]))
    assert len(calls) == 1 and calls[0] is model
    calls.clear()
    assert projection.project_composite_hopf_chain(markdown, model) == expected_projection
    assert calls and all(value is model for value in calls)
    monkeypatch.setattr(projection, 'narrative_graph_context', lambda value: None)
    assert projection.match_chain(model, scope, 25) is None
    assert projection.project_composite_hopf_chain(markdown, model) == (markdown, {})


def test_equal_but_unrecorded_composite_source_refuses(verified):
    from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
    from phase176_r3r57_composite_hopf_display_isolated import projection

    _, (_, model, markdown), _ = verified
    scope = root_ancestor_step_indices(model.steps, model.root_index, allow_equal=False)
    steps, indices, _ = projection.match_chain(model, scope, 25)
    source_index = indices[5]
    source = steps[5]
    clone = replace(source)
    assert clone == source and clone is not source
    changed = list(model.steps)
    changed[source_index] = clone
    invalid = replace(model, steps=tuple(changed))
    assert root_ancestor_step_indices(invalid.steps, invalid.root_index) == scope
    assert projection.match_chain(invalid, scope, 25) is None
    assert projection.project_composite_hopf_chain(markdown, invalid) == (markdown, {})
    assert model.steps[source_index] is source


def test_hidden_composite_equation_with_consumer_outside_root_refuses(verified):
    from phase168_r3_3_proof_narrative_model import narrative_graph_context
    from phase176_r3r57_composite_hopf_display_isolated import projection

    _, (_, model, markdown), _ = verified
    scope, _, consumers, _ = narrative_graph_context(model)
    steps, indices, _ = projection.match_chain(model, scope, 25)
    hidden_index = indices[1]
    # A display-only damaged model; never submit this extra node to proof search.
    extra = replace(steps[-1], premises=(steps[1],))
    extra_index = len(model.steps)
    invalid = replace(model, steps=model.steps + (extra,),
                      step_citation_numbers=model.step_citation_numbers + ((),))
    changed_scope, _, changed_consumers, _ = narrative_graph_context(invalid)
    assert changed_scope == scope and extra_index not in scope
    assert changed_consumers[hidden_index] == consumers[hidden_index] | {extra_index}
    assert projection.match_chain(invalid, scope, 25) is None
    assert projection.project_composite_hopf_chain(markdown, invalid) == (markdown, {})
    assert projection.project_composite_hopf_chain(markdown, model)[1]['chain_indices'] == list(indices)
