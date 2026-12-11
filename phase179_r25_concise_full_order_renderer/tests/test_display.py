"""Check actual R24 complete proof and exact common renderer projection."""
from dataclasses import replace
from phase179_r18_common_finite_order_renderer import projection as common_projection
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r18_common_finite_order_renderer.tests.test_display import (
    capture_model, citation_identity, math_values, proof_regions,
)
from phase179_r24_finite_cyclic_full_order_public.tests.test_public import verify_n7_public
from phase179_r25_concise_full_order_renderer import projection
from web_group_proof_common import _group_proof_statement_latex


@pytest.fixture(scope='module')
def actual():
    row, context, result, model, view = capture_model(7, 7)
    counts = verify_n7_public(row, context, result)
    assert counts['root_ancestry_count'] == 11 and row['model_citation_count'] == 4
    with patch.object(common_projection, 'project_owned_finite_order_chains', side_effect=lambda lines, model, owners: lines):
        old = render_model_backed_narrative_markdown(result, model).splitlines()
    return result, model, view, old


def expected_block():
    eq = r"[R4]より, $2\sigma' = E\sigma''$."
    injection = r'[R2]より, $E: \pi_{13}^{6}\to \pi_{14}^{7}$ は単射.'
    image = r"$\operatorname{ord}(E\sigma'')=4$."
    double = r"$\operatorname{ord}(2\sigma')=4$."
    order = r"$\operatorname{ord}(\sigma')=8$."
    old = [eq, '', injection, '', image, '', double, '', order]
    new = [injection[:-1] + 'なので, ' + image, '',
           eq[:-1] + ' なので, ' + double, '', 'よって, ' + order]
    return old, new


def test_actual_exact_three_sentences(actual):
    result, model, view, old = actual
    before, after = expected_block()
    order, = [s for s in model.steps if s.inference_rule is not None
              and s.inference_rule.name == projection.ORDER_RULE]
    equality = order.premises[1].premises[0]
    assert _group_proof_statement_latex(equality.conclusion) == (r"2\sigma' = E\sigma''", None)
    pos = old.index(before[0])
    assert old[pos:pos+len(before)] == before
    expected = old[:pos]+after+old[pos+len(before):]
    steps, numbers, citations = model.steps, model.step_citation_numbers, citation_identity(model)
    output = render_model_backed_narrative_markdown(result, model).splitlines()
    assert output == expected
    assert projection.project_concise_full_order_chain(output, model) == output
    assert (model.steps, model.step_citation_numbers, citation_identity(model)) == (steps, numbers, citations)
    assert all(a is b for a,b in zip(model.steps, steps))
    ref, body = proof_regions(view)
    merged, = [line for line in body if 'は単射なので' in str(line.segments)]
    assert math_values((merged,)) == (r'E: \pi_{13}^{6}\to \pi_{14}^{7}', r"\operatorname{ord}(E\sigma'')=4")
    transferred, = [line for line in body if r"\operatorname{ord}(2\sigma')=4" in math_values((line,))]
    assert math_values((transferred,)) == (r"2\sigma' = E\sigma''", r"\operatorname{ord}(2\sigma')=4")
    assert any(line.prefix == 'よって, ' and line.statement_latex == r"\operatorname{ord}(\sigma')=8" for line in body)
    print('PHASE179_R25_THREE_SENTENCES=VERIFIED')


def test_missing_duplicate_separated_or_reordered_lines_fail_closed(actual):
    _, model, _, old = actual
    before, _ = expected_block()
    project = projection.project_concise_full_order_chain
    pos = old.index(before[0])
    for i in (0,2,4,6,8):
        at = pos+i
        for modified in (old[:at]+old[at+1:], old[:at]+[old[at],'']+old[at:],
                         old[:at+1]+['別の説明.','']+old[at+1:] if i != 8 else old[:at]+['別の説明.','']+old[at:]):
            assert project(modified, model) == modified
    compact = old[:pos]+[before[0].replace(" = ", "=")]+old[pos+1:]
    assert project(compact, model) == compact
    reordered = old[:pos]+before[2:4]+before[:2]+before[4:]+old[pos+len(before):]
    assert project(reordered, model) == reordered


def test_incomplete_root_and_citation_guards(actual):
    _, model, _, old = actual
    project = projection.project_concise_full_order_chain
    for changed in (replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, open_goals=(model.target,)), replace(model, root_index=None)):
        assert project(old, changed) == old
    order, = [s for s in model.steps if s.inference_rule is not None
              and s.inference_rule.name == projection.ORDER_RULE]
    _, double = order.premises
    eq, image = double.premises
    prior, injection = image.premises
    seq, = injection.premises
    for leaf in (seq, eq, prior):
        index, = [i for i,s in enumerate(model.steps) if s is leaf]
        numbers = list(model.step_citation_numbers)
        numbers[index] = ()
        assert project(old, replace(model, step_citation_numbers=tuple(numbers))) == old
    for inferred in (injection, image, double, order):
        index, = [i for i,s in enumerate(model.steps) if s is inferred]
        numbers = list(model.step_citation_numbers)
        numbers[index] = (1,)
        assert project(old, replace(model, step_citation_numbers=tuple(numbers))) == old


def test_n6_existing_renderer_unchanged():
    _, _, result, model, view = capture_model(6, 7)
    output = render_model_backed_narrative_markdown(result, model).splitlines()
    assert projection.project_concise_full_order_chain(output, model) == output
    assert any('は単射なので' in line for line in output)
    assert any(r"\operatorname{ord}(\sigma'')=4" in line for line in output)
