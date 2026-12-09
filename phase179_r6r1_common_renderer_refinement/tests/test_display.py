"""Check the real verified Web model, display-only invariants, and fail-closed guards."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r6_zero_domain_image_public_connection.audit import observe
from phase179_r6r1_common_renderer_refinement import projection
from phase179_r6r1_common_renderer_refinement.installer import ANCHOR, HOOK, updated_source
from proof import ProofRule, ProofStep

# Actual source spelling is checked using typed ownership, not a literal root key.
ZERO = r'$\pi_{9}^{2} = 0$.'
IMAGE = r'$E:\pi_{9}^{2}\to \pi_{10}^{3}$ は零写像.'


def test_installer_scopes_one_hook_and_keeps_eol():
    source = 'import os\n\ndef render_model_backed_narrative_markdown(result, model):\n    if True:\n' + ANCHOR + '    return lines\n\ndef untouched():\n    return 1\n'
    for eol in ('\n','\r\n'):
        raw = source.replace('\n',eol).encode()
        changed = updated_source(raw)
        assert changed == source.replace(ANCHOR,ANCHOR+HOOK).replace('\n',eol).encode()
        with pytest.raises(RuntimeError):
            updated_source(changed)
    with pytest.raises(RuntimeError):
        updated_source(source.replace(ANCHOR,'        pass\n').encode())


@pytest.fixture(scope='module')
def actual():
    import phase165_r52_r3_web_adapter as adapter
    captured = []
    real = adapter.build_partial_web_group_proof_view

    def capture(result, **kwargs):
        view = real(result, **kwargs)
        captured.append((result, kwargs.get('narrative_model'), view))
        return view

    with patch.object(adapter,'build_partial_web_group_proof_view',capture):
        data = observe()
    assert len(captured) == 1
    result, model, view = captured[0]
    assert data['status'] == 'complete' and data['trust_verified'] is True
    assert data['r5_rule_used_in_root_ancestry'] and data['r5_verified_prior']
    assert data['open_goal_count'] == data['target_given_count'] == 0
    assert len(result.proven_steps) == len(model.steps) == 19
    assert len(model.citations) == 5 and data['model_citation_count'] == 5
    # Obtain the historical pre-elision prose for the compatibility API tests.
    with patch.object(projection,'project_typed_zero_inference_elision_indices',return_value=frozenset()), \
            patch.object(projection,'project_zero_reason_lines',side_effect=lambda lines,*args,**kwargs:lines):
        baseline = render_model_backed_narrative_markdown(result,model).splitlines()
        old_view = real(result,max_depth=2,mode='narrative',narrative_model=model)
    return result,model,view,old_view,baseline,data


def test_real_public_display_and_unchanged_tree(actual):
    result,model,view,old_view,baseline,data = actual
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    images = [i for i,s in enumerate(steps) if s.inference_rule is not None
              and s.inference_rule.name in (projection.TRANSPORT, projection.lemma_rule.RULE_NAME)]
    assert len(images) == 3
    formulas = [projection.zero_generator_sentence(steps[i]) for i in images]
    assert all(formulas) and len(set(formulas)) == 3
    tagged = ['[R4]より, '+s for s in formulas]
    assert all(baseline.count(s) == 1 for s in tagged)
    prior = '[R5]より, '+ZERO
    old_image = '[R5]より, '+IMAGE
    new_image = 'よって, '+IMAGE
    assert baseline.count(prior) == baseline.count(old_image) == 1
    expected = []
    for i,line in enumerate(baseline):
        if line in tagged[:2] or (line == '' and i and baseline[i-1] in tagged[:2]):
            continue
        expected.append(new_image if line == old_image else line)
    output = render_model_backed_narrative_markdown(result,model).splitlines()
    assert output == expected
    assert projection.project_zero_reason_lines(output,model) == output
    assert output[:output.index('証明')] == baseline[:baseline.index('証明')]
    assert output.count(tagged[-1]) == output.count(prior) == output.count(new_image) == 1
    assert all(s not in output for s in tagged[:2])
    assert output[-1] == '□'
    assert (model.steps,model.citations,model.step_citation_numbers) == (steps,citations,numbers)
    assert all(a is b for a,b in zip(model.steps,steps))
    assert view.key == old_view.key == 'generic-complete-proof'
    # Compare actual public Web render lines, independently of the Markdown assertions.
    boundary = next(i for i,line in enumerate(view.rendered_lines) if line.kind == 'separator')
    body = view.rendered_lines[boundary+1:]
    assert all(not any(line.statement_latex == formula[1:-2] for line in body) for formula in formulas[:2])
    assert sum(line.statement_latex == formulas[-1][1:-2] and line.prefix == '[R4]より, ' for line in body) == 1
    assert sum(line.statement_latex == IMAGE.split('$')[1] and line.prefix == 'よって, ' for line in body) == 1
    assert sum(line.statement_latex == ZERO[1:-2] and line.prefix == '[R5]より, ' for line in body) == 1
    print('PHASE179_R6R1_ROOT_PROVEN_STEP_COUNT=19')
    print('PHASE179_R6R1_MODEL_CITATION_COUNT=5')
    print('PHASE179_R6R1_TRUST_VERIFIED=True')
    print('PHASE179_R6R1_TREE_AND_REFERENCES_UNCHANGED=VERIFIED')
    print('PHASE179_R6R1_ZERO_CHAIN_ELISION=VERIFIED')
    print('PHASE179_R6R1_ZERO_DOMAIN_CONNECTOR=VERIFIED')
    print('\n'.join(output))


def test_projection_fails_closed_for_shared_protected_and_incomplete(actual):
    _,model,_,_,baseline,_ = actual
    project = projection.project_zero_reason_lines
    assert project(baseline,replace(model,status=ProofSearchStatus.PARTIAL)) == baseline
    assert project(baseline,replace(model,open_goals=(model.steps[-1].conclusion,))) == baseline
    images = [i for i,s in enumerate(model.steps) if s.inference_rule is not None
              and s.inference_rule.name in (projection.TRANSPORT,projection.lemma_rule.RULE_NAME)]
    base, intermediate, final = images
    formula = '[R4]より, '+projection.zero_generator_sentence(model.steps[intermediate])
    for index in images:
        assert formula in project(baseline,model,{index})
    extra = ProofStep('other consumer',(model.steps[intermediate],),ProofRule.INFERENCE)
    shared = replace(model,steps=model.steps+(extra,),step_citation_numbers=model.step_citation_numbers+((),))
    assert formula in project(baseline,shared)
    pos = baseline.index(formula)
    duplicate = baseline[:pos]+[formula,'']+baseline[pos:]
    assert project(duplicate,model).count(formula) == 2
    # If the actual cited clause is missing, the base must not disappear.
    boundary = baseline.index('証明')
    no_clause = [line for i,line in enumerate(baseline) if not (i<boundary and line.startswith('$E('))]
    base_line = '[R4]より, '+projection.zero_generator_sentence(model.steps[base])
    assert base_line in project(no_clause,model)
    # The connective is only legal immediately after the real prior zero-group line.
    prior = '[R5]より, '+ZERO
    old_image = '[R5]より, '+IMAGE
    missing = [line for line in baseline if line != prior]
    assert old_image in project(missing,model)
    pos = baseline.index(old_image)
    intervening = baseline[:pos]+['別の説明.','']+baseline[pos:]
    assert old_image in project(intervening,model)
    image_index, = [i for i,s in enumerate(model.steps) if s.inference_rule is not None
                    and s.inference_rule.name == projection.ZERO_DOMAIN]
    assert old_image in project(baseline,model,{image_index})
