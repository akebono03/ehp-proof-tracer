"""Public hook and strict historical-stage contracts."""
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase175_r3r9_lemma57_explicit_public import rule as lemma, source
from phase175_r3r11_cited_hopf_narrative.projection import _rendered_sentence
from phase176_r3r10_right_zero_transport_isolated.rule import right_zero_transport_inputs
from phase176_r3r27r1_toda55_quadruple_isolated import source as formula
from phase176_r3r56_cited_source_display_isolated.projection import source_citation
from phase176_r3r57_composite_hopf_display_isolated.tests.live_stage_inputs import capture_public_stage
from phase176_r3r60r1_citation_premise_elision_isolated.projection import TAG, parse_display
from proof import find_inference_matches_for_rule


def test_exact_replacements_and_unknown_bytes(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_prior_stage_is_exact_and_restored(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_actual_public_elision():
    model, before, after, plan, actual, disabled = capture_public_stage(
        'project_citation_premise_elision')
    scope, parents, users, _ = narrative_graph_context(model)
    steps = model.steps
    assert (plan['zero_source_index'], plan['zero_base_index'], plan['zero_consumer_index']) == (1, 2, 3)
    assert parents[2:4] == ((1,), (2,)) and users[2] == {3}
    assert lemma.exact_lemma57_zero_image_goal(steps[2].conclusion)
    assert right_zero_transport_inputs(steps[3].conclusion, steps[2].conclusion) == (steps[2].conclusion,)
    cited = source_citation(model, scope, 1, source.TodaLemma57ExplicitNuPrimeZero(),
                            source.ASSERTION_ID, source.REFERENCE_ID, 'Lemma 5.7')
    assert cited is model.citations[1]
    assert (plan['family_source_index'], plan['member_index'], plan['formula_source_index'],
            plan['quadruple_index']) == (53, 54, 55, 56)
    assert parents[54] == (53,) and parents[56] == (54, 55, 26)
    assert users[53] == {54} and users[54] == {56}
    assert tuple(p.conclusion for p in steps[56].premises) == formula.quadruple_inputs(steps[56].conclusion)
    equation = source_citation(model, scope, 55, formula.Toda55UniversalQuadrupleStatement(),
                               formula.ASSERTION_ID, formula.REFERENCE_ID, '(5.5)')
    assert equation is model.citations[9] and model.step_citation_numbers[56] == (10,)
    assert model.citations[8].step_indices == (53,)
    for i in (2, 3, 54, 56):
        assert find_inference_matches_for_rule(steps[i].inference_rule, steps[i].premises)

    old, boundary, blocks = parse_display(before)
    new, new_boundary, retained = parse_display(after)
    assert (len(blocks), len(retained), len(model.citations)) == (10, 9, 10)
    mapping = {**{i: i for i in range(1, 9)}, 10: 9}
    assert plan['removed_reference'] == 9 and plan['display_number_map'] == mapping
    assert '$' + source.PARTICULAR_CLAUSE + '$.' in old[slice(*blocks[2])]
    definition = old[blocks[9][0] + 1:blocks[9][1]]
    assert tuple(line for line in definition if line.strip()) == model.citations[8].statement_bodies
    assert old[blocks[9][0]] == '**[R9] Chapter V, iii).**'
    assert new[retained[9][0]] == '**[R9] (5.5).**'
    assert old[:blocks[1][0]] == new[:retained[1][0]]
    for original, display in mapping.items():
        block = old[slice(*blocks[original])]
        block[0] = block[0].replace(f'[R{original}]', f'[R{display}]', 1)
        assert new[slice(*retained[display])] == block

    # Current public notation retains composition signs in both zero-image formulas.
    base = r"[R2]より, $E(\eta_{2} \circ \nu')=0$."
    consumer = '[R2]より, ' + _rendered_sentence(steps[3])
    quadruple = '[R8], [R9], [R10]を用いて, ' + _rendered_sentence(steps[56])
    replacements = {
        consumer: r"[R2]より, $E(\eta_{2} \circ \nu' \circ \eta_{6})=0$.",
        quadruple: '[R10]より, ' + _rendered_sentence(steps[56]),
    }
    assert plan['removed_sentences'] == [base] and plan['replacements'] == replacements
    body = old[boundary + 1:]
    assert all(body.count(line) == 1 for line in (base, consumer, quadruple))
    pos = body.index(base)
    assert body[pos:pos + 3] == [base, '', consumer]
    del body[pos:pos + 2]
    expected = [TAG.sub(lambda m: f'[R{mapping[int(m[1])]}]', replacements.get(line, line))
                for line in body]
    assert new[new_boundary + 1:] == expected
    assert disabled == before.rstrip() + '\n' and actual == after.rstrip() + '\n'
