"""Test-only capture of the real current input to one display projection."""
from importlib import import_module
from unittest.mock import patch

from phase165_r52_partial_proof import ProofSearchStatus
import phase168_r3_5_model_renderer as renderer
from phase176_r3r53_common_kernel_renderer import audit as public
from phase176_r3r54_narrative_audit.audit import snapshot
from phase179_r11r1_generator_notation.historical_compat import historical_kernel_style


STAGES = {
    'project_finite_cyclic_lift': 'phase176_r3r58_finite_cyclic_lift_display_isolated',
    'project_definitional_suspension_elision': 'phase176_r3r59r3_definitional_suspension_elision_isolated',
    'project_citation_premise_elision': 'phase176_r3r60r1_citation_premise_elision_isolated',
}


def capture_live_stage_input(name):
    """Observe, without replacing, the actual search/trust/render pipeline."""
    module = import_module(STAGES[name] + '.projection')
    real_projection = getattr(module, name)
    real_render = renderer.render_model_backed_narrative_markdown
    original_style = public.kernel_style
    observations, renders = [], []

    def observe(markdown, model):
        before = snapshot(model)
        output = real_projection(markdown, model)
        assert snapshot(model) == before
        observations.append((model, markdown))
        return output

    def record(result, model):
        before = snapshot(model)
        markdown = real_render(result, model)
        assert snapshot(model) == before
        renders.append((result, model, markdown))
        return markdown

    with patch.object(renderer, 'render_model_backed_narrative_markdown', record), patch.object(
            public, 'kernel_style', lambda value: historical_kernel_style(value, original_style)), patch.object(
            module, name, observe):
        report, actual, partial_markdown = public.observe()
    (result, model, text), = [r for r in renders if r[0].status is ProofSearchStatus.COMPLETE]
    partial, = [r for r in renders if r[0].status is not ProofSearchStatus.COMPLETE]
    assert text == actual and partial[2] == partial_markdown
    assert len(model.steps) == 62 and len(model.citations) == 10 and not result.open_goals
    (stage_input,) = [text for owner, text in observations if owner is model]
    return report, (result, model, stage_input), partial
