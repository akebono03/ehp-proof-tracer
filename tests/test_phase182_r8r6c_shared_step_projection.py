"""Shared display equivalence never replaces a verified scoped ProofStep."""
from collections import Counter
from dataclasses import replace

import pytest

from expression import ScalarSymbol
from phase168_r3_3_proof_narrative_model import ProofNarrativeModel
from phase168_r3_12_body_binding import build_narrative_body_lines
from phase169_r3k_narrative_projection import project_exactness_sentence, project_proven_map_property
from phase168_r3_29_order_projection import project_scoped_step_representatives
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase182_lemma52_closure import (
    build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure,
)
from phase182_lemma52_double import CaseClaim, IndexCase
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep
from statement_proof_scope import verify_statement_proof
from web_statement_proof import _project_verified_forest


def model_for(steps, citations=None):
    return ProofNarrativeModel(
        steps=tuple(steps), citations=(),
        step_citation_numbers=tuple(citations if citations is not None else [()] * len(steps)),
        root_index=None, root_indices=(len(steps) - 1,),
    )


def test_structural_sharing_preserves_ordered_premises_and_exact_leaf_identity():
    rule = InferenceRule('same displayed rule')
    a = ProofStep('A', (), ProofRule.HYPOTHESIS)
    a_other = ProofStep('A', (), ProofRule.HYPOTHESIS)
    g = ProofStep('G', (), ProofRule.GIVEN)
    g_other = ProofStep('G', (), ProofRule.GIVEN)
    x = ProofStep('X', (a, g), ProofRule.INFERENCE, inference_rule=rule)
    x_copy = replace(x)
    y = ProofStep('Y', (x,), ProofRule.INFERENCE, inference_rule=rule)
    y_copy = replace(y, premises=(x_copy,))
    x_other_hypothesis = replace(x, premises=(a_other, g))
    x_other_given = replace(x, premises=(a, g_other))
    x_reversed = replace(x, premises=(g, a))
    x_other_note = replace(x, note='different note')
    x_other_rule = replace(x, inference_rule=replace(rule, name='different rule'))
    x_other_description = replace(x, inference_rule=replace(rule, description='different description'))
    x_other_reference = replace(x, inference_rule=replace(rule, literature_reference=LiteratureReference('different source')))
    x_other_citation = replace(x)
    steps = (a, a_other, g, g_other, x, x_copy, y, y_copy,
             x_other_hypothesis, x_other_given, x_reversed, x_other_note,
             x_other_rule, x_other_description, x_other_reference, x_other_citation)
    model = model_for(steps, [()] * 15 + [(1,)])
    assert project_scoped_step_representatives(model) == (0, 1, 2, 3, 4, 4, 6, 6, 8, 9, 10, 11, 12, 13, 14, 15)
    assert all(actual is original for actual, original in zip(model.steps, steps))


def test_different_index_cases_are_not_shared():
    rule = InferenceRule('case rule')
    a = ProofStep('A', (), ProofRule.HYPOTHESIS)
    i = ScalarSymbol('i')
    x = ProofStep(CaseClaim(i, IndexCase.POSITIVE_STEM, 'X'), (a,), ProofRule.INFERENCE, inference_rule=rule)
    y = replace(x, conclusion=CaseClaim(i, IndexCase.LOW_DIMENSION, 'X'))
    assert project_scoped_step_representatives(model_for((a, x, y))) == (0, 1, 2)


def test_missing_or_reordered_exact_premise_fails_closed():
    a = ProofStep('A', (), ProofRule.HYPOTHESIS)
    x = ProofStep('X', (a,), ProofRule.INFERENCE, inference_rule=InferenceRule('r'))
    with pytest.raises(ValueError, match='exact identity postorder'):
        project_scoped_step_representatives(model_for((replace(a), x)))
    with pytest.raises(ValueError, match='exact identity postorder'):
        project_scoped_step_representatives(model_for((x, a)))
    with pytest.raises(ValueError, match='duplicate ProofStep identities'):
        project_scoped_step_representatives(model_for((a, a, x)))
    with pytest.raises(ValueError, match='scoped narrative forest'):
        project_scoped_step_representatives(replace(model_for((a, x)), root_indices=(), root_index=1))


def test_live_prose_and_trace_share_the_same_representatives():
    from tests.test_phase183_r5b3c_root_equality_chains import (
        assert_root_display, expected_r5_math_counter,
    )
    bridge = build_lemma52_closure_bridge()
    scope = lemma52_closure_scope()
    result = reconstruct_lemma52_closure(bridge, scope=scope)
    count, givens = verify_statement_proof(result, bridge, scope=scope)
    model = build_linked_proof_narrative_model(result, bridge)
    reps = project_scoped_step_representatives(model)
    unique = tuple(dict.fromkeys(reps))
    assert (len(model.steps), count, givens, len(unique)) == (223, 204, 16, 95)
    assert sum(model.steps[i].rule is ProofRule.INFERENCE for i in unique) == 76
    assert all(reps[i] == i for i in model.hypothesis_indices)
    assert all(reps[i] == i for i, s in enumerate(model.steps) if s.rule is ProofRule.GIVEN)
    nodes, trace, roots, distinct = _project_verified_forest(result, bridge, scope, model, count, givens)
    assert distinct == 76 and len(trace) == 95
    assert tuple(map(id, nodes)) == tuple(id(model.steps[i]) for i in unique)
    assert all(nodes[n-1].conclusion == root.conclusion for n, root in zip(roots, result.roots))
    for row, index in zip(trace, unique):
        assert row.citation_numbers == model.step_citation_numbers[index]
        assert all(p < row.number for p in row.premise_numbers)
    lines = build_narrative_body_lines(result, model)
    body = render_model_backed_narrative_markdown(result, model).split('\n証明\n', 1)[1]
    representatives = reps
    from phase176_r3r55_equality_display_isolated.projection import (
        project_zero_transfer_chains, project_quantified_zero_chains,
    )
    from phase168_r3_29_order_projection import project_narrative_order
    order = tuple(dict.fromkeys(representatives[entry.step_index]
                                for entry in project_narrative_order(model)))
    hidden, chains = project_zero_transfer_chains(model, order, {line.step_index: line for line in lines})
    quantified_hidden, quantified_chains = project_quantified_zero_chains(model, order, {line.step_index: line for line in lines})
    hidden = hidden | quantified_hidden
    chains.update(quantified_chains)
    from phase169_r3k_narrative_projection import project_exhaustive_case_sentences
    case_hidden, cases = project_exhaustive_case_sentences(
        model, order, {line.step_index: line for line in lines},
        suppressed=hidden, replaced=chains,
    )
    expected_sentences = (
        cases.get(line.step_index) or chains.get(line.step_index)
        or project_exactness_sentence(model.steps[line.step_index], line.statement_latex)
        or project_proven_map_property(model.steps[line.step_index], line.statement_latex)
        or '$' + line.statement_latex + '$.'
        for line in lines if line.step_index in unique and line.step_index not in hidden | case_hidden and line.role != 'hypothesis'
    )
    expected = Counter(sentence[sentence.index('$'):] for sentence in expected_sentences)
    expected = expected_r5_math_counter(expected, {line.step_index: line for line in lines})
    from tests.test_phase183_r6b1_exactness_narrative import expected_r6b1_math_counter
    expected = expected_r6b1_math_counter(expected)
    from tests.test_phase183_r6b2_direct_consequence_narrative import expected_r6b2_math_counter
    expected = expected_r6b2_math_counter(expected)
    from tests.test_phase183_r6b3_case_representative_narrative import expected_r6b3_math_counter
    expected = expected_r6b3_math_counter(expected)
    from tests.test_phase183_r6b4_indeterminacy_narrative import expected_r6b4_math_counter
    expected = expected_r6b4_math_counter(expected)
    from tests.test_phase183_r6b5_primary_membership_narrative import expected_r6b5_math_counter
    expected = expected_r6b5_math_counter(expected)
    from tests.test_phase183_r6b6_hopf_narrative import expected_r6b6_math_counter
    expected = expected_r6b6_math_counter(expected)
    from tests.test_phase183_r6b7_bracket_narrative import expected_r6b7_math_counter
    expected = expected_r6b7_math_counter(expected)
    from tests.test_phase183_r6b10a_bracket_alias import expected_r6b10a_math_counter
    expected = expected_r6b10a_math_counter(expected)
    from tests.test_phase183_r6b10b_representative_alias import expected_r6b10b_math_counter
    expected = expected_r6b10b_math_counter(expected)
    from tests.test_phase183_r6b11a_representative_conclusion_reason import expected_r6b11a_math_counter
    from tests.test_phase183_r6b11b_hopf_conclusion_reason import expected_r6b11b_math_counter
    expected = expected_r6b11a_math_counter(expected)
    expected = expected_r6b11b_math_counter(expected)
    from tests.test_phase183_r6b11c_projected_coset_reason import expected_r6b11c_math_counter
    expected = expected_r6b11c_math_counter(expected)
    from tests.test_phase183_r6b11d_exactness_conclusion_narrative import expected_r6b11d_math_counter
    expected = expected_r6b11d_math_counter(expected)
    from tests.test_phase183_r6b12a_low_dimensional_case_narrative import expected_r6b12a_math_counter
    expected = expected_r6b12a_math_counter(expected)
    actual = Counter(line[line.index('$'):] for line in body.splitlines() if '$' in line)
    assert actual == expected
    for line in lines:
        if line.role == 'root':
            assert_root_display(body, line.step_index, line.statement_latex)
    assert '$i>3$ のとき' in body and r'$1\le i\le3$ のとき' in body
    assert 'いずれの場合も' in body
    assert r'任意の $γ\in \pi_{i + 2}(S^{4})$ に対し' in body
    assert r'任意の $δ\in \pi_{i + 1}(S^{3})$ に対し' in body
    assert '二つの不定性部分群はいずれも零' in body
    assert len(model.steps) == 223 and len(model.citations) == 13
    assert all(c.statement_bodies for c in model.citations)
