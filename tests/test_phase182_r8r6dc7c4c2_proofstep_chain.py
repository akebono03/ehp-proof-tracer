"""Use the real renderer's step-index plan, not the post-render text search."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r29_common_direct_sum_renderer.tests.test_display import capture
from phase179_r33_common_equality_chain_renderer import projection
from proof import ProofRule, ProofStep


@pytest.fixture(scope='module')
def live():
    row, _, result, model, view = capture(9, 7)
    assert row['trust_verified'] and row['status'] == 'complete'
    assert view.key == 'generic-complete-proof'
    calls = []
    real = projection.project_multiple_suspension_chain_steps

    def record(*args, **kwargs):
        plan = real(*args, **kwargs)
        calls.append((args, kwargs, plan))
        return plan

    def forbidden(*args, **kwargs):
        raise AssertionError('accepted typed plan must bypass the legacy text compressor')

    with patch.object(projection, 'project_multiple_suspension_chain_steps', side_effect=record), patch.object(
            projection, 'project_multiple_suspension_chain', side_effect=forbidden):
        markdown = render_model_backed_narrative_markdown(result, model)
    (args, kwargs, plan), = calls
    assert not kwargs and args[0] is model
    assert plan[0] and len(plan[1]) == 1
    return result, model, markdown, args, plan


def test_public_renderer_emits_the_typed_chain(live):
    result, model, markdown, args, (hidden, sentences) = live
    scope, _, _, locate = narrative_graph_context(model)
    cases = [data for i in scope
             if (data := projection.chain_inputs(model, model.steps[i], scope)) is not None]
    (named, literal, family, image, nodes, numbers), = cases
    assert {locate(literal), locate(image)} <= hidden
    assert set(hidden) <= {locate(node) for node in nodes}
    assert set(sentences) == {locate(named)}
    assert numbers == (5, 6)
    assert markdown.split('\n証明\n', 1)[1].count(sentences[locate(named)]) == 1
    assert all(model.steps[j] in result.proven_steps for j in hidden)
    assert projection.project_multiple_suspension_chain(markdown.splitlines(), model) == markdown.splitlines()


def test_protection_and_external_consumer_reject_plan(live):
    _, model, _, (_, order, body, suppressed, protected), (hidden, sentences) = live
    project = projection.project_multiple_suspension_chain_steps
    empty = (frozenset(), {})
    for j in hidden | set(sentences):
        assert project(model, order, body, suppressed, set(protected) | {j}) == empty
    named_index, = sentences
    named = model.steps[named_index]
    extra = ProofStep(named.conclusion, (named,), ProofRule.INFERENCE)
    changed = replace(model, steps=model.steps + (extra,),
                      step_citation_numbers=model.step_citation_numbers + ((),))
    assert project(changed, order, body, suppressed, protected) == empty


def test_interrupted_display_order_rejects_plan(live):
    _, model, _, (_, order, body, suppressed, protected), (hidden, sentences) = live
    scope, _, _, locate = narrative_graph_context(model)
    (data,) = [data for i in scope
               if (data := projection.chain_inputs(model, model.steps[i], scope)) is not None]
    named, literal, _, image, nodes, _ = data
    branch = {locate(node) for node in nodes}
    outside = next(i for i in order if i not in branch and i not in suppressed)
    changed = [i for i in order if i != outside]
    changed.insert(changed.index(locate(image)), outside)
    assert projection.project_multiple_suspension_chain_steps(
        model, changed, body, suppressed, protected) == (frozenset(), {})


def test_no_display_fails_closed(live, monkeypatch):
    _, model, _, args, _ = live
    monkeypatch.setattr(projection, 'equation', lambda *_: None)
    assert projection.project_multiple_suspension_chain_steps(*args) == (frozenset(), {})
