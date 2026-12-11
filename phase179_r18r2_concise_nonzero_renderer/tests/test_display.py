"""Compare the actual verified model to its R18 rendering, not guessed prose."""
from dataclasses import replace
from phase179_r18_common_finite_order_renderer import projection as common_projection
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r18_common_finite_order_renderer.tests.test_display import capture_model, proof_regions, math_values
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import verify_completed_ancestry
from phase179_r18r2_concise_nonzero_renderer import projection


@pytest.fixture(scope='module')
def actual():
    row, context, result, model, view = capture_model(6,7)
    verify_completed_ancestry(row,context,result)
    with patch.object(common_projection, 'project_owned_finite_order_chains', side_effect=lambda lines, model, owners: lines):
        old = render_model_backed_narrative_markdown(result,model).splitlines()
    return result,model,view,old


def test_exact_three_lines_and_no_other_changes(actual):
    result,model,view,old = actual
    injection = r'[R2]より, $E: \pi_{12}^{5}\to \pi_{13}^{6}$ は単射.'
    image = r"生成元は非零であり, 単射性より, $E\sigma'''\neq0$."
    double = r"これより, $2\sigma''=E\sigma'''\neq0$."
    order = r"元の位数は群の位数を割り, 二倍元が非零なので, $\operatorname{ord}(\sigma'')=4$."
    merged = r"[R2]より, $E: \pi_{12}^{5}\to \pi_{13}^{6}$ は単射なので, $E\sigma'''\neq0$."
    short_order = r"よって, $\operatorname{ord}(\sigma'')=4$."
    pos = old.index(injection)
    assert old[pos:pos+7] == [injection,'',image,'',double,'',order]
    expected = old[:pos]+[merged,'',double,'',short_order]+old[pos+7:]
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    output = render_model_backed_narrative_markdown(result,model).splitlines()
    assert output == expected
    assert projection.project_concise_nonzero_chain(output,model) == output
    assert (model.steps,model.citations,model.step_citation_numbers) == (steps,citations,numbers)
    assert all(a is b for a,b in zip(model.steps,steps))
    _,body = proof_regions(view)
    combined, = [line for line in body if 'は単射なので' in str(line.segments)]
    assert math_values((combined,)) == (r'E: \pi_{12}^{5}\to \pi_{13}^{6}',r"E\sigma'''\neq0")
    assert any(line.prefix == 'よって, ' and line.statement_latex == r"\operatorname{ord}(\sigma'')=4" for line in body)
    print('PHASE179_R18R2_THREE_SENTENCES=VERIFIED')


def test_fail_closed_for_missing_duplicate_or_separated_lines(actual):
    _,model,_,old = actual
    project = projection.project_concise_nonzero_chain
    assert project(old,replace(model,status=ProofSearchStatus.PARTIAL)) == old
    assert project(old,replace(model,open_goals=(model.target,))) == old
    pos = next(i for i,s in enumerate(old) if '生成元は非零であり' in s)
    for changed in (old[:pos]+old[pos+1:], old[:pos]+[old[pos],'']+old[pos:],
                    old[:pos]+['別の説明.','']+old[pos:]):
        assert project(changed,model) == changed
    # A missing root ancestor or missing source attribution cannot justify a merge.
    assert project(old,replace(model,root_index=None)) == old
    injection_index, = [i for i,s in enumerate(model.steps) if s.inference_rule is not None
                        and s.inference_rule.name == projection.INJECTION_RULE]
    leaf = model.steps[injection_index].premises[0]
    index, = [i for i,s in enumerate(model.steps) if s is leaf]
    numbers = list(model.step_citation_numbers)
    numbers[index] = ()
    assert project(old,replace(model,step_citation_numbers=tuple(numbers))) == old
