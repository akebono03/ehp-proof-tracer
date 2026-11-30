import pytest

from phase179_r18r2_concise_nonzero_renderer import apply


@pytest.mark.parametrize('path, source, anchor, replacement', (
    (apply.MODEL, 'def render_model_backed_narrative_markdown(result, model):\n    if True:\n'+apply.MODEL_ANCHOR+'\n    return lines\n', apply.MODEL_ANCHOR, apply.MODEL_REPLACEMENT),
    (apply.HISTORICAL, 'def test_actual_complete_web_math_and_citations(completed):\n'+apply.TEST_ANCHOR+'\n', apply.TEST_ANCHOR, apply.TEST_REPLACEMENT),
))
def test_scoped_patch(path, source, anchor, replacement):
    source = 'import sys\n\n'+source+'\ndef untouched():\n    return 1\n'
    updated = apply.planned_text(path, source)
    assert updated == source.replace(anchor, replacement)
    with pytest.raises(RuntimeError):
        apply.planned_text(path, updated)
    with pytest.raises(RuntimeError):
        apply.planned_text(path, source.replace(anchor, ' ' * (len(anchor) - len(anchor.lstrip())) + 'pass'))
