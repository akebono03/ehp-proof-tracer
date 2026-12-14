"""Historical installer contracts and current public suspension elision."""
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase175_r3r11_cited_hopf_narrative.projection import _rendered_sentence
from phase176_r3r27r1_toda55_quadruple_isolated.source import quadruple_inputs
from phase176_r3r57_composite_hopf_display_isolated.projection import match_chain
from phase176_r3r57_composite_hopf_display_isolated.tests.live_stage_inputs import capture_public_stage
from phase176_r3r59r3_definitional_suspension_elision_isolated.projection import alias_branch


def test_exact_replacements_and_unknown_bytes(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_prior_stage_is_exact_and_restored(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_actual_public_elision():
    model, before, after, plan, actual, disabled = capture_public_stage(
        'project_definitional_suspension_elision')
    scope, parents, _, _ = narrative_graph_context(model)
    steps = model.steps
    _, chain, references = match_chain(model, scope, 25)
    assert plan['chain_indices'] == list(chain) == list(range(14, 26))
    assert references == (6, 7)
    assert (plan['source_index'], plan['source_reference']) == (26, 8)
    assert model.step_citation_numbers[26] == (8,)
    assert (plan['alias_index'], plan['joined_index']) == (51, 52)
    nodes, witnesses = alias_branch(model, scope, 51, 26, parents)
    assert plan['alias_nodes'] == sorted(nodes)
    assert plan['witness_indices'] == sorted(witnesses) == [29, 36, 43]
    assert parents[52] == (25, 51)
    assert (plan['quadruple_index'], plan['consumer_index']) == (56, 58)
    assert parents[56:59] == ((54, 55, 26), (56,), (52, 57))
    assert tuple(p.conclusion for p in steps[56].premises) == quadruple_inputs(steps[56].conclusion)

    first, merged = plan['removed_sentences']
    assert first == _rendered_sentence(steps[14])
    equations = [_rendered_sentence(steps[i])[1:-2] for i in sorted(witnesses)]
    assert merged == '[R8]より, $' + r',\quad '.join(equations) + '$.'
    summary, = [line for line in before.splitlines() if line.startswith('[R6], [R7]を用いて, ')]
    quadruple = '[R9], [R10]を用いて, ' + _rendered_sentence(steps[56])
    new_summary = summary.replace('[R6], [R7]', '[R6], [R7], [R8]', 1)
    new_quadruple = '[R8], ' + quadruple
    assert plan['replacements'] == {summary: new_summary, quadruple: new_quadruple}
    old = '\n\n'.join((first, summary, merged, quadruple))
    assert before.count(old) == 1
    assert after == before.replace(old, new_summary + '\n\n' + new_quadruple, 1)
    # Without this step the later citation projection has no three-source anchor.
    assert disabled == before.rstrip() + '\n'
    assert actual.count(new_summary) == 1 and first not in actual and merged not in actual
    assert '[R9]より, ' + _rendered_sentence(steps[56]) in actual
