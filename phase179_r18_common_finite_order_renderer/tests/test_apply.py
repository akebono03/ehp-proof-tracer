"""Test exact anchor replacement and rejection without importing the math stack."""
import pytest

from phase179_r18_common_finite_order_renderer import apply


@pytest.mark.parametrize('path, source, replacements', (
    (apply.COMMON, 'def _group_proof_statement_latex(statement):\n'+apply.COMMON_ANCHOR+'\n    return None\n  return None\n',
     ((apply.COMMON_ANCHOR, apply.COMMON_REPLACEMENT),)),
    (apply.TYPED, apply.TYPED_ANCHOR+'\n    return None\n',
     ((apply.TYPED_ANCHOR, apply.TYPED_REPLACEMENT),)),
    (apply.MODEL, 'def render_model_backed_narrative_markdown(result, model):\n'+apply.MODEL_ANCHOR+'\n    for index in order:\n'+apply.BODY_ANCHOR+'\n            pass\n'+apply.PARTIAL_ANCHOR+'\n    return None\n',
     ((apply.MODEL_ANCHOR, apply.MODEL_REPLACEMENT), (apply.BODY_ANCHOR, apply.BODY_REPLACEMENT),
      (apply.PARTIAL_ANCHOR, apply.PARTIAL_REPLACEMENT))),
))
def test_exact_scoped_patch(path, source, replacements):
    source = 'import sys\n\n'+source+'\ndef untouched():\n    return 1\n'
    expected = source
    for old,new in replacements:
        expected = expected.replace(old,new)
    assert apply.planned_text(path, source) == expected
    with pytest.raises(RuntimeError):
        apply.planned_text(path, source.replace(replacements[0][0], replacements[0][1]))


def test_reject_unexpected_path():
    with pytest.raises(ValueError):
        apply.planned_text('unrelated.py', 'pass\n')
