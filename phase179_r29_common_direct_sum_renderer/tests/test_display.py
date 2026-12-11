"""Check actual searched R28 proof and a general R27 projection, not new facts."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r1_source_first_audit import audit as r1
from phase179_r18_common_finite_order_renderer.tests.test_display import (
    capture_model, citation_identity, math_values, proof_regions,
)
from phase179_r27_cited_direct_sum_isolated.tests.test_rule import case
from phase179_r28_cited_direct_sum_public.tests.test_public import verify_n8_public
from phase179_r29_common_direct_sum_renderer import projection
from web_group_proof_common import _group_proof_statement_latex


def capture(n,k):
    with patch.object(r1,'TARGETS',((4,3),(7,7),(8,7),(9,7))):
        return capture_model(n,k)


def baseline(result, model):
    with patch.object(projection,'project_owned_cited_direct_sum',side_effect=lambda lines,*args:lines):
        return render_model_backed_narrative_markdown(result,model)


def verify_display(row,context,result,model,view):
    root=verify_n8_public(row,context,result)
    assert model.steps[model.root_index] is root
    assert len(model.citations)==4
    evidence=projection.projection_inputs(model)
    assert evidence is not None and evidence[0] is root
    number=evidence[1][0]
    final,fallback=_group_proof_statement_latex(root.conclusion)
    assert fallback is None and final is not None
    expected_block=[f'したがって, [R{number}]より次の写像は同型である.', '',
        r'$\pi_{14}^{7}\oplus\pi_{15}^{15}\xrightarrow{\;\cong\;}\pi_{15}^{8}$,','',
        r'$(\beta,\gamma)\longmapsto E\beta+\sigma_{8}\circ\gamma$.','',
        'この同型による生成元の対応は,','',
        r"$(\sigma',0)\longmapsto E\sigma'$,",'',
        r'$(0,\iota_{15})\longmapsto \sigma_{8}$.','',f'よって, ${final}$.']
    old=baseline(result,model)
    previous=f'[R{number}]を用いて, ${final}$.'
    assert old.count(previous)==old.count(projection.GENERAL_LINE)==1
    expected=old.replace(previous,'\n'.join(expected_block),1).replace(
        projection.GENERAL_LINE,projection.GENERAL_DOMAIN+'$,\n\n$'+projection.GENERAL_MAP+'$.',1)
    steps,citations,numbers=model.steps,citation_identity(model),model.step_citation_numbers
    output=render_model_backed_narrative_markdown(result,model)
    assert output==expected
    assert projection.project_cited_direct_sum(old.splitlines(),model)==output.splitlines()
    assert output.rstrip().endswith('□')
    assert projection.project_cited_direct_sum(output.splitlines(),model)==output.splitlines()
    reference,body=proof_regions(view)
    ref_math,body_math=math_values(reference),math_values(body)
    assert projection.GENERAL_DOMAIN[1:] in ref_math and projection.GENERAL_MAP in ref_math
    for item in (expected_block[2],expected_block[4],expected_block[8],expected_block[10]):
        assert item.split('$')[1] in body_math
    assert body_math[-1]==final
    assert (model.steps,citation_identity(model),model.step_citation_numbers)==(steps,citations,numbers)
    assert all(a is b for a,b in zip(model.steps,steps))
    assert all(any(s is p for s in result.proven_steps) for p in root.premises)
    return output


@pytest.fixture(scope='module')
def actual():
    return capture(8,7)


def test_actual_exact_reference_and_body(actual):
    print(verify_display(*actual))


def test_missing_duplicate_or_changed_display_fails_closed(actual):
    _,_,result,model,_=actual
    old=baseline(result,model).splitlines()
    root,nums=projection.projection_inputs(model)
    final,_=_group_proof_statement_latex(root.conclusion)
    root_line=f'[R{nums[0]}]を用いて, ${final}$.'
    for line in (root_line,projection.GENERAL_LINE):
        pos=old.index(line)
        for altered in (old[:pos]+old[pos+1:],old[:pos]+[line,'']+old[pos:],
                        old[:pos]+['different']+old[pos+1:]):
            assert projection.project_cited_direct_sum(altered,model)==altered
    pos=old.index(root_line)
    altered=old[:pos+1]+['other proof sentence']+old[pos+1:]
    assert projection.project_cited_direct_sum(altered,model)==altered


def test_incomplete_and_missing_citation_guards(actual):
    _,_,result,model,_=actual
    old=baseline(result,model).splitlines()
    root,nums=projection.projection_inputs(model)
    for changed in (replace(model,status=ProofSearchStatus.PARTIAL),
                    replace(model,open_goals=(model.target,)),replace(model,root_index=None)):
        assert projection.project_cited_direct_sum(old,changed)==old
    for node in (root,)+root.premises:
        i,=[i for i,s in enumerate(model.steps) if s is node]
        numbers=list(model.step_citation_numbers)
        numbers[i]=()
        changed=replace(model,step_citation_numbers=tuple(numbers))
        assert projection.project_cited_direct_sum(old,changed)==old
    for number in nums:
        changed=replace(model,citations=tuple(c for c in model.citations if c.number!=number))
        assert projection.project_cited_direct_sum(old,changed)==old
    forged=replace(root,premises=root.premises[:-1])
    steps=list(model.steps)
    steps[model.root_index]=forged
    assert projection.project_cited_direct_sum(old,replace(model,steps=tuple(steps)))==old


def test_existing_complete_and_partial_display_unchanged():
    from phase177_r6_general_suspension_public import provider

    # Keep the historical partial control, not a permanent restriction on n=9.
    for n,k in ((4,3),(9,7)):
        if n == 9:
            with patch.object(provider, 'expand_public_multiple_equality', return_value=()):
                row,_,result,model,_=capture(n,k)
        else:
            row,_,result,model,_=capture(n,k)
        old=baseline(result,model)
        assert render_model_backed_narrative_markdown(result,model)==old
        if n==4:
            assert row['status']=='complete' and row['trust_verified']
        else:
            assert row['status'] in ('partial','search_failed') and not row['trust_verified']


def test_same_component_projection_on_actual_isolated_r27_proofs(case):
    active,target,provider,option,parents,root=case
    lines=projection.direct_sum_lines(root,1)
    assert lines is not None
    n=target.lhs.sphere_dimension
    if n==4:
        assert r'$\pi_{6}^{3}\oplus\pi_{7}^{7}\xrightarrow{\;\cong\;}\pi_{7}^{4}$,' in lines
        assert r'$(0,\iota_{7})\longmapsto \nu_{4}$.' in lines
    else:
        assert r'$\pi_{14}^{7}\oplus\pi_{15}^{15}\xrightarrow{\;\cong\;}\pi_{15}^{8}$,' in lines
        assert r'$(0,\iota_{15})\longmapsto \sigma_{8}$.' in lines
