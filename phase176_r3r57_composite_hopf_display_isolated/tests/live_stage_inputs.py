"""Test-only capture of verified public rendering and its real projection boundaries."""
from contextlib import ExitStack
from dataclasses import replace
from importlib import import_module
from unittest.mock import patch

from phase165_r52_partial_proof import ProofSearchStatus
import phase165_r52_r3_web_adapter as adapter
import phase168_r3_5_model_renderer as renderer
from phase175_r3r11_cited_hopf_narrative.projection import _rendered_sentence
from phase176_r3r53_common_kernel_renderer import audit as public
from phase176_r3r54_narrative_audit.audit import inspect_markdown, snapshot
from phase179_r11r1_generator_notation.historical_compat import historical_kernel_style


STAGES = {
    'project_finite_cyclic_lift': 'phase176_r3r58_finite_cyclic_lift_display_isolated',
    'project_definitional_suspension_elision': 'phase176_r3r59r3_definitional_suspension_elision_isolated',
    'project_citation_premise_elision': 'phase176_r3r60r1_citation_premise_elision_isolated',
}


def _model_state(model):
    return (snapshot(model), model.root_indices, model.hypothesis_indices, model.status,
            model.open_goals, tuple(id(step.inference_rule) for step in model.steps))


def _capture_stages(names):
    """Call through to the actual search, trust check, renderer and Web adapter."""
    real_render = renderer.render_model_backed_narrative_markdown
    real_adapter = adapter.build_partial_web_group_proof_view
    original_style = public.kernel_style
    calls, renders, views = [], [], []

    def observer(name, project):
        def observe(markdown, model):
            before = _model_state(model)
            output, plan = project(markdown, model)
            assert _model_state(model) == before
            calls.append((name, model, markdown, output, plan))
            return output, plan
        return observe

    def record(result, model):
        before = _model_state(model)
        markdown = real_render(result, model)
        assert _model_state(model) == before
        renders.append((result, model, markdown))
        return markdown

    def record_view(result, **kwargs):
        model = kwargs['narrative_model']
        before = _model_state(model)
        view = real_adapter(result, **kwargs)
        assert _model_state(model) == before
        views.append((result, model, view))
        return view

    with ExitStack() as patches:
        patches.enter_context(patch.object(renderer, 'render_model_backed_narrative_markdown', record))
        patches.enter_context(patch.object(adapter, 'build_partial_web_group_proof_view', record_view))
        patches.enter_context(patch.object(
            public, 'kernel_style', lambda value: historical_kernel_style(value, original_style)))
        for name in names:
            module = import_module(STAGES[name] + '.projection')
            patches.enter_context(patch.object(module, name, observer(name, getattr(module, name))))
        report, actual, partial_markdown = public.observe()

    complete, = [r for r in renders if r[0].status is ProofSearchStatus.COMPLETE]
    partial, = [r for r in renders if r[0].status is ProofSearchStatus.PARTIAL]
    result, model, text = complete
    assert len(renders) == 2 and text == actual and partial[2] == partial_markdown
    assert len(model.steps) == 62 and len(model.citations) == 10 and not result.open_goals
    assert [call[0] for call in calls] == list(names)
    assert all(owner is model for _, owner, _, _, _ in calls)
    (view_result, view_model, view), = views
    assert view_result is result and view_model is model
    assert (view.n, view.k, view.mode) == (3, 5, 'narrative')
    assert view.key == report['web_key'] == 'generic-complete-proof'
    assert view.rendered_lines == adapter._build_group_proof_rendered_lines(actual)
    return report, complete, partial, calls


def capture_live_stage_input(name):
    """Keep the original single-stage fixture API for the isolated tests."""
    report, (result, model, _), partial, calls = _capture_stages((name,))
    return report, (result, model, calls[0][2]), partial


def capture_public_stage(name):
    """Check the connected three-stage sequence and disable only the requested hook."""
    report, (result, model, actual), partial, calls = _capture_stages(tuple(STAGES))
    partial_result, partial_model, partial_text = partial
    assert (report['trust_inference_count'], report['trust_given_count']) == (51, 11)
    assert report['lift_replayed'] and report['codomain_prior_verified']
    assert model.root_indices == (61,) and model.root_index == 61 and not model.open_goals
    assert [c.number for c in model.citations] == list(range(1, 11))
    assert len(partial_model.steps) == 60
    assert all(a is b for a, b in zip(result.proven_steps, model.steps, strict=True))
    assert all(a is b for a, b in zip(partial_model.steps, model.steps))
    assert partial_result.open_goals == (model.steps[61].conclusion,)
    state, prefix_state = _model_state(model), _model_state(partial_model)

    root = '以上より, ' + _rendered_sentence(model.steps[model.root_index])
    texts = [calls[0][2]]
    for stage, _, start, end, changes in calls:
        assert start == texts[-1] and start != end and changes, stage
        texts.append(end)
    assert actual == texts[-1].rstrip() + '\n'
    for text, count, refs in zip(texts, (18, 21, 19, 18), (10, 10, 10, 9), strict=True):
        display = inspect_markdown(text, ())
        assert len(display['body_rows']) == count
        assert list(display['references']) == list(range(1, refs + 1))
        assert not display['references_without_explicit_body_use']
        assert display['empty_reference_bodies'] == [1, 4, 5]
        assert not display['identities'] and not display['repeated_equations']
        assert not display['reversed_equations']
        assert text.count(root) == 1 and display['body_rows'][-2]['text'] == root

    (_, _, before, after, plan), = [call for call in calls if call[0] == name]
    module = import_module(STAGES[name] + '.projection')
    project = getattr(module, name)
    assert project(before, model) == (after, plan)
    assert project(after, model) == (after, {})
    assert project(partial_text, partial_model) == (partial_text, {})
    assert project(before, replace(model, citations=())) == (before, {})
    with patch.object(module, name, lambda markdown, model: (markdown, {})):
        disabled = renderer.render_model_backed_narrative_markdown(result, model)
        assert disabled != actual
        assert renderer.render_model_backed_narrative_markdown(partial_result, partial_model) == partial_text
    assert _model_state(model) == state and _model_state(partial_model) == prefix_state
    return model, before, after, plan, actual, disabled
