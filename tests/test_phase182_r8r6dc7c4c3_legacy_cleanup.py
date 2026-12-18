"""No legacy text compressor remains, even when the typed plan is rejected."""
from unittest.mock import patch

import pytest

from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r29_common_direct_sum_renderer.tests.test_display import capture
from phase179_r33_common_equality_chain_renderer import projection


@pytest.fixture(scope='module')
def live():
    row, _, result, model, view = capture(9, 7)
    assert row['trust_verified'] and row['status'] == 'complete'
    assert view.key == 'generic-complete-proof'
    return result, model


def test_rejected_plan_never_uses_legacy_text_compression(live):
    result, model = live
    normal = render_model_backed_narrative_markdown(result, model)
    with patch.object(projection, 'plan_multiple_suspension_chain_steps',
                      return_value=((), {})) as plan, patch.object(
                          projection, 'project_multiple_suspension_chain_steps',
                          side_effect=AssertionError('legacy compatibility API invoked')):
        ordinary = render_model_backed_narrative_markdown(result, model)
    plan.assert_called_once()
    assert normal != ordinary
    normal_ref, normal_body = normal.split('\n証明\n', 1)
    ordinary_ref, ordinary_body = ordinary.split('\n証明\n', 1)
    assert normal_ref == ordinary_ref
    assert ordinary_body.rstrip().endswith('□')
    scope = projection.root_ancestor_step_indices(model.steps, model.root_index)
    (data,) = [d for i in scope
               if (d := projection.chain_inputs(model, model.steps[i], scope)) is not None]
    named, literal, _, image, _, numbers = data
    display = projection._chain_display(named, literal, image, numbers)
    assert display is not None
    assert normal_body.count(display[3]) == 1
    assert display[3] not in ordinary_body
    # The rejected plan must retain the actual two source lines.
    assert f'[R{projection.source_number(model, literal)}]より, ${display[1]}$.' in ordinary_body
    assert display[2] in ordinary_body


def test_accepted_plan_never_uses_legacy_text_compression(live):
    result, model = live
    assert 'project_multiple_suspension_chain' not in vars(projection)
    assert 'normalized' not in vars(projection)
    real = projection.plan_multiple_suspension_chain_steps
    plans = []

    def record(*args, **kwargs):
        result = real(*args, **kwargs)
        plans.append(result)
        return result

    with patch.object(projection, 'plan_multiple_suspension_chain_steps', side_effect=record) as plan, patch.object(
            projection, 'project_multiple_suspension_chain_steps',
            side_effect=AssertionError('legacy compatibility API invoked')):
        markdown = render_model_backed_narrative_markdown(result, model)
    plan.assert_called_once()
    ((transfers, sentences),) = plans
    transfer, = transfers
    assert transfer.reason == 'multiple_suspension'
    assert transfer.source_indices and set(sentences) == {transfer.target_index}
    assert markdown.split('\n証明\n', 1)[1].count(next(iter(sentences.values()))) == 1
