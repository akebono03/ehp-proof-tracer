"""Verify exact premise citation bindings in the trusted public proof models."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase176_r3r56_cited_source_display_isolated import projection


@pytest.fixture(scope='module', params=[(3, 3), (5, 3)])
def canonical(request):
    import phase165_r52_r3_web_adapter as adapter
    import phase168_r3_41p13_trust_boundary as trust
    from web_group_proof import build_standard_web_group_proof_view
    n, k = request.param
    captures, checks = [], []
    real_web = adapter.build_partial_web_group_proof_view
    verify = trust.verify_proof_tree_for_narrative

    def record_web(result, **kwargs):
        view = real_web(result, **kwargs)
        captures.append((result, kwargs.get('narrative_model'), view))
        return view

    def record_trust(result, bridge, **kwargs):
        value = verify(result, bridge, **kwargs)
        checks.append(result)
        return value

    with patch.object(adapter, 'build_partial_web_group_proof_view', record_web), \
            patch.object(trust, 'verify_proof_tree_for_narrative', record_trust):
        view = build_standard_web_group_proof_view(n=n, k=k, max_depth=2,
                                                   mode='narrative', citation_source='model')
    assert view.key == 'generic-complete-proof' and len(captures) == len(checks) == 1
    result, model, _ = captures[0]
    assert result.status is ProofSearchStatus.COMPLETE and not result.open_goals
    assert len(model.steps) == len(result.proven_steps) == len(checks[0].proven_steps)
    assert all(a is b for a,b in zip(result.proven_steps, checks[0].proven_steps))
    if (n,k) == (3,3):
        sentence = r'$\Delta: \pi_{5}^{5}\to \pi_{3}^{2}$ は単射.'
        old = sentence
        new = '[R9], [R10]より, ' + sentence
        missing_number, used_number = 9, 10
        locator = 'Proposition 5.1'
        rule = 'cited prior sources and derived diagonal: Toda Proposition 5.1 n=3 Delta injectivity'
        assert len(model.steps) == 60 and len(model.citations) == 11
    else:
        sentence = r"$2\nu_{5} = E^{2}\nu'$."
        old = '[R7]を用いて, ' + sentence
        new = '[R6], [R7]を用いて, ' + sentence
        missing_number, used_number = 6, 7
        locator = 'Chapter V, ν-family definition (after Lemma 5.5)'
        rule = 'specialize cited Toda (5.5) doubled nu-family identity'
        assert len(model.steps) == 16 and len(model.citations) == 7
    citation, = [c for c in model.citations if c.number == missing_number]
    assert citation.reference.locator == locator
    step, = [s for s in model.steps if getattr(s.inference_rule,'name',None) == rule]
    leaf = step.premises[0] if (n,k) == (3,3) else step.premises[0].premises[0]
    j, = [i for i,s in enumerate(model.steps) if s is leaf]
    assert j in citation.step_indices and missing_number in model.step_citation_numbers[j]
    return result, model, old, new, citation, j, used_number


def test_public_body_only_verified_prefix_changes(canonical):
    result, model, old, new, citation, j, used_number = canonical
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    with patch.object(projection, '_project_premise_bindings', side_effect=lambda lines, model, **kwargs: lines):
        before = render_model_backed_narrative_markdown(result, model)
    after = render_model_backed_narrative_markdown(result, model)
    refs, body = before.split('\n証明\n',1)
    refs_after, body_after = after.split('\n証明\n',1)
    assert body.splitlines().count(old) == 1
    assert refs == refs_after
    assert body_after.splitlines() == [new if line == old else line for line in body.splitlines()]
    assert (model.steps, model.citations, model.step_citation_numbers) == (steps, citations, numbers)
    assert all(a is b for a,b in zip(model.steps, steps))


def test_missing_ownership_and_incomplete_fail_closed(canonical):
    _, model, old, new, citation, j, used_number = canonical
    lines = ['使用する結果', '', '証明', '', old, '', '□']
    assert projection.project_cited_premise_bindings(lines, model)[4] == new
    missing = tuple(() if i == j else ns for i,ns in enumerate(model.step_citation_numbers))
    wrong = replace(citation, reference=replace(citation.reference, locator='unrelated'))
    detached = replace(citation, step_indices=tuple(i for i in citation.step_indices if i != j))
    for altered in (replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, root_index=None),
                    replace(model, open_goals=(model.target,)),
                    replace(model, step_citation_numbers=missing),
                    replace(model, citations=tuple(wrong if c is citation else c for c in model.citations)),
                    replace(model, citations=tuple(detached if c is citation else c for c in model.citations))):
        assert projection.project_cited_premise_bindings(lines, altered) == lines


def test_duplicate_body_unrelated_prefix_reference_and_idempotence(canonical):
    _, model, old, new, citation, j, used_number = canonical
    lines = [old, '', '証明', '', old, '', '□']
    expected = [old, '', '証明', '', new, '', '□']
    assert projection.project_cited_premise_bindings(lines, model) == expected
    assert projection.project_cited_premise_bindings(expected, model) == expected
    duplicate = lines[:-1] + [old, '', '□']
    assert projection.project_cited_premise_bindings(duplicate, model) == duplicate
    wrong_tag = next(c.number for c in model.citations if c.number not in (citation.number, used_number))
    unrelated = [old, '', '証明', '', f'[R{wrong_tag}]より, ' + old, '', '□']
    assert projection.project_cited_premise_bindings(unrelated, model) == unrelated
    # Already used source citations need not be repeated on another line.
    used = [old, '', '証明', '', f'[R{citation.number}], [R{used_number}]より, $x=y$.', '', old, '', '□']
    assert projection.project_cited_premise_bindings(used, model) == used


def test_wrong_inference_rule_fails_even_with_connected_ancestry(canonical):
    _, model, old, new, citation, j, used_number = canonical
    rule_name = ('cited prior sources and derived diagonal: Toda Proposition 5.1 n=3 Delta injectivity'
                 if citation.number == 9 else 'specialize cited Toda (5.5) doubled nu-family identity')
    replacements = {}
    changed = []
    for step in model.steps:
        premises = tuple(replacements[id(p)] for p in step.premises)
        rule = step.inference_rule
        if getattr(rule, 'name', None) == rule_name:
            rule = replace(rule, name='unrelated rule')
        revised = replace(step, premises=premises, inference_rule=rule)
        replacements[id(step)] = revised
        changed.append(revised)
    altered = replace(model, steps=tuple(changed))
    lines = ['使用する結果', '', '証明', '', old, '', '□']
    assert projection.project_cited_premise_bindings(lines, altered) == lines


def test_common_owned_binding_requires_actual_premise_owner(canonical):
    _, model, old, new, citation, j, used_number = canonical
    rule_name = ('cited prior sources and derived diagonal: Toda Proposition 5.1 n=3 Delta injectivity'
                 if citation.number == 9 else 'specialize cited Toda (5.5) doubled nu-family identity')
    i, = [k for k, step in enumerate(model.steps) if getattr(step.inference_rule, 'name', None) == rule_name]
    lines = [old, '', '証明', '', old, '', '□']
    owners = {i: (4, old)}
    expected = [old, '', '証明', '', new, '', '□']
    assert projection.project_owned_cited_bindings(lines, model, owners) == expected
    assert lines[4] == old and owners == {i: (4, old)}
    for bad in (None, {}, {i: (0, old)}, {i: (4, 'wrong')}, {i: (5, old)}, {i: (True, old)}):
        assert projection.project_owned_cited_bindings(lines, model, bad) == lines
    duplicate = lines[:-1] + [old, '', '□']
    assert projection.project_owned_cited_bindings(duplicate, model, owners) == duplicate
    assert projection.project_owned_cited_bindings(expected, model, owners) == expected
    missing = tuple(() if k == j else ns for k, ns in enumerate(model.step_citation_numbers))
    for altered in (replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, root_index=None), replace(model, step_citation_numbers=missing)):
        assert projection.project_owned_cited_bindings(lines, altered, owners) == lines
