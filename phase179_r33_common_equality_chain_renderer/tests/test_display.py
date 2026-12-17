"""Actual trusted model and common renderer, without changing proof ancestry."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r18_common_finite_order_renderer.tests.test_display import citation_identity
from phase179_r29_common_direct_sum_renderer.tests.test_display import capture
from phase179_r31_multiple_equality_public.tests.test_public import ancestry
from phase179_r33_common_equality_chain_renderer import projection


@pytest.fixture(scope='module')
def actual():
    return capture(9,7)


def baseline(result,model):
    # Disable the sole automatic chain projection to obtain ordinary prose.
    with patch.object(projection, 'plan_multiple_suspension_chain_steps',
                      return_value=((), {})):
        return render_model_backed_narrative_markdown(result,model)


def test_actual_public_chain_and_redundant_reason(actual):
    row,context,result,model,view=actual
    assert row['status']=='complete' and row['trust_verified']
    assert view.key=='generic-complete-proof' and not result.open_goals
    assert row['target_given_count']==0
    root=model.steps[model.root_index]
    steps,citations,numbers=model.steps,citation_identity(model),model.step_citation_numbers
    assert len(ancestry(root))==19 and len(citations)==6
    old=baseline(result,model)
    new=render_model_backed_narrative_markdown(result,model)
    ref,body=new.split('\n証明\n',1)
    old_ref,old_body=old.split('\n証明\n',1)
    assert ref==old_ref
    scope=projection.root_ancestor_step_indices(model.steps,model.root_index)
    cases=[data for i in scope if (data:=projection.chain_inputs(model,model.steps[i],scope)) is not None]
    assert len(cases)==1
    named,literal,family,image,nodes,nums=cases[0]
    left,right=(s.strip() for s in projection.equation(named).split('='))
    middle=projection.equation(literal).split('=')[0].strip()
    expected=', '.join(f'[R{n}]' for n in nums)+f'より, ${left} = {middle} = {right}$.'
    assert nums==(5,6)
    assert body.count(expected)==1 and expected not in old_body
    assert not any(
        line.startswith(('[R5]より,', '[R6]より,'))
        for line in body.splitlines()
    )
    assert '証明済みの二倍関係が' not in body
    assert 'よって $|' in body and 'この群を生成する.' in body
    assert body.rstrip().endswith('□')
    assert (model.steps,citation_identity(model),model.step_citation_numbers)==(steps,citations,numbers)
    assert all(a is b for a,b in zip(model.steps,steps))
    print('R33_N9_PUBLIC_ROOT=VERIFIED')
    print('R33_N9_CHAIN=ONE_LINE')
    print(new)


def test_incomplete_missing_citation_and_interrupted_block(actual):
    _,_,result,model,_=actual
    project = projection.project_multiple_suspension_chain_steps
    plan = projection.plan_multiple_suspension_chain_steps
    calls = []

    def record(original, order, body, suppressed, protected):
        calls.append((original, tuple(order), dict(body), frozenset(suppressed), frozenset(protected)))
        return plan(original, order, body, suppressed, protected)

    with patch.object(projection, 'plan_multiple_suspension_chain_steps', side_effect=record) as observed:
        render_model_backed_narrative_markdown(result,model)
    observed.assert_called_once()
    (original, order, body, suppressed, protected), = calls
    assert original is model
    hidden, sentences = project(original, order, body, suppressed, protected)
    assert hidden and len(sentences) == 1
    empty = (frozenset(), {})
    for bad in (replace(model,status=ProofSearchStatus.PARTIAL),
                replace(model,open_goals=(model.target,)),
                replace(model,citations=tuple(c for c in model.citations if c.number!=6))):
        assert project(bad, order, body, suppressed, protected) == empty
    scope, _, _, locate = projection.narrative_graph_context(model)
    (data,) = [d for i in scope if (d := projection.chain_inputs(model, model.steps[i], scope)) is not None]
    _, _, _, image, nodes, _ = data
    branch = {locate(node) for node in nodes}
    outside = next(i for i in order if i not in branch and i not in suppressed)
    changed = [i for i in order if i != outside]
    changed.insert(changed.index(locate(image)), outside)
    assert project(model, changed, body, suppressed, protected) == empty


def test_n8_direct_sum_control():
    row,_,result,model,view=capture(8,7)
    assert row['status']=='complete' and row['trust_verified'] and not result.open_goals
    assert len(model.citations)==4
    assert render_model_backed_narrative_markdown(result,model)==baseline(result,model)
