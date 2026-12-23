"""Typed prose and direct citation ownership; no proof-model rewrite."""
from collections import Counter
from types import SimpleNamespace
import re

from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap, TodaEHPExactnessWindow
from map_facts import EHP_H_MAP, EHP_DELTA_MAP
from phase165_r14_r6_generic_iso import MapInjective
from phase169_r3k_narrative_projection import (
    direct_premise_citation_numbers, project_exactness_sentence, project_proven_map_property,
    project_specialization_citation_numbers,
)
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase168_r3_12_body_binding import build_narrative_body_lines
from phase168_r3_29_order_projection import project_scoped_step_representatives
from phase182_lemma52_closure import (
    build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure,
)
from proof import InferenceRule, ProofRule, ProofStep
from statement_proof_scope import verify_statement_proof
from toda_rules import TodaProp42ExactnessStatement


def test_citations_are_exact_direct_given_identities_only():
    given = ProofStep('G', (), ProofRule.GIVEN)
    other = ProofStep('G', (), ProofRule.GIVEN)
    hypothesis = ProofStep('H', (), ProofRule.HYPOTHESIS)
    rule = InferenceRule('r')
    x = ProofStep('X', (given, hypothesis), ProofRule.INFERENCE, inference_rule=rule)
    y = ProofStep('Y', (x,), ProofRule.INFERENCE, inference_rule=rule)
    z = ProofStep('Z', (other, x), ProofRule.INFERENCE, inference_rule=rule)
    model = SimpleNamespace(steps=(given, other, hypothesis, x, y, z),
                            step_citation_numbers=((1,), (2,), (), (), (), ()))
    assert direct_premise_citation_numbers(model, x) == (1,)
    assert direct_premise_citation_numbers(model, y) == ()
    assert direct_premise_citation_numbers(model, z) == (2,)
    assert direct_premise_citation_numbers(model, given) == ()


def test_exactness_and_injection_preserve_math_and_types():
    window = TodaEHPExactnessWindow(TodaPrimaryGroup(6, 3), TodaPrimaryGroup(6, 5),
                                  TodaPrimaryGroup(4, 2), EHP_H_MAP, EHP_DELTA_MAP)
    statement = TodaProp42ExactnessStatement(window)
    step = ProofStep(statement, (), ProofRule.GIVEN)
    sequence = r'\pi_{6}^{3}\xrightarrow{H}\pi_{6}^{5}\xrightarrow{\Delta}\pi_{4}^{2}'
    assert project_exactness_sentence(step, sequence + r' \text{ is exact}') == '$' + sequence + '$ は完全.'
    symbolic = sequence.replace('{6}', '{i+2}').replace('{4}', '{i}')
    assert project_exactness_sentence(step, symbolic + r'\quad\text{ is exact}') == '$' + symbolic + '$ は完全.'
    wrong = ProofStep('not an exact window', (), ProofRule.GIVEN)
    assert project_exactness_sentence(wrong, sequence + r' \text{ is exact}') is None
    rule = InferenceRule('r')
    mapping = MapInjective(TodaSuspensionMap(TodaPrimaryGroup(4, 3), TodaPrimaryGroup(5, 4)))
    injection = ProofStep(mapping, (wrong,), ProofRule.INFERENCE, inference_rule=rule)
    latex = r'E:\pi_{4}(S^{3})\hookrightarrow \pi_{5}(S^{4})'
    assert project_proven_map_property(injection, latex) == r'$E:\pi_{4}(S^{3})\to \pi_{5}(S^{4})$ は単射.'
    assert project_proven_map_property(injection, r'\forall i: ' + latex) is None
    assert project_proven_map_property(wrong, latex) is None


def test_live_prose_cites_only_owned_or_direct_sources_and_preserves_scope():
    from phase168_r3_3_proof_narrative_model import narrative_graph_context
    from tests.test_phase183_r5b3c_root_equality_chains import assert_root_display, expected_r5_math_counter

    bridge = build_lemma52_closure_bridge()
    scope = lemma52_closure_scope()
    result = reconstruct_lemma52_closure(bridge, scope=scope)
    assert verify_statement_proof(result, bridge, scope=scope) == (204, 16)
    model = build_linked_proof_narrative_model(result, bridge)
    reps = set(project_scoped_step_representatives(model))
    lines = build_narrative_body_lines(result, model)
    body = render_model_backed_narrative_markdown(result, model).split('\n証明\n', 1)[1]
    representatives = project_scoped_step_representatives(model)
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
    _, parents, consumers, locate = narrative_graph_context(model, representatives=representatives)
    expected = Counter()
    direct_exactness = 0
    injections = 0
    for line in lines:
        if line.step_index not in reps or line.step_index in hidden | case_hidden or line.role == 'hypothesis':
            continue
        step = model.steps[line.step_index]
        citations = line.citation_numbers or tuple(dict.fromkeys(
            number for j, candidate in enumerate(model.steps)
            if candidate.rule is ProofRule.GIVEN and any(candidate is p for p in step.premises)
            for number in model.step_citation_numbers[j]
        ))
        sentence = '$' + line.statement_latex + '$.'
        if isinstance(step.conclusion, TodaProp42ExactnessStatement):
            assert line.statement_latex.endswith(r'\quad\text{ is exact}')
            sentence = '$' + line.statement_latex.removesuffix(r'\quad\text{ is exact}') + '$ は完全.'
            assert citations
            direct_exactness += 1
        elif isinstance(step.conclusion, MapInjective) and step.rule is ProofRule.INFERENCE:
            assert r'\hookrightarrow' in line.statement_latex
            sentence = '$' + line.statement_latex.replace(r'\hookrightarrow', r'\to') + '$ は単射.'
            injections += 1
        citations = citations or project_specialization_citation_numbers(
            model, step, hidden if line.step_index in chains else frozenset(),
        )
        sentence = chains.get(line.step_index, sentence)
        if line.step_index in quantified_chains and not sentence.startswith('$'):
            # Derive the permitted citations from the exact hidden ancestors,
            # not the rendered prefix. Each hidden node has one consumer.
            covered = set()
            pending = [line.step_index]
            while pending:
                consumer = pending.pop()
                for parent in parents[consumer]:
                    index = representatives[parent]
                    if index in quantified_hidden and index not in covered:
                        assert consumers[index] == {consumer}
                        covered.add(index)
                        pending.append(index)
            assert len(covered) == 4
            assert not citations
            citations = tuple(sorted({n for index in covered for n in direct_premise_citation_numbers(
                model, model.steps[index], locate_step=locate)}))
            assert citations == (6,)
        if line.step_index in cases:
            # Independently compute citation transfer from actual exclusive branches.
            branches = {representatives[p] for p in parents[line.step_index]}
            assert branches <= case_hidden and len(branches) == 2
            assert all(consumers[p] == {line.step_index} for p in branches)
            assert not citations
            citations = tuple(sorted({n for p in branches for n in direct_premise_citation_numbers(
                model, model.steps[p], locate_step=locate)}))
            assert citations == (6, 10)
            sentence = cases[line.step_index]
        expected[(tuple(citations), sentence[sentence.index('$'):])] += 1
    expected = expected_r5_math_counter(expected, {line.step_index: line for line in lines}, with_citations=True)
    from tests.test_phase183_r6b1_exactness_narrative import expected_r6b1_math_counter
    expected = expected_r6b1_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b2_direct_consequence_narrative import expected_r6b2_math_counter
    expected = expected_r6b2_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b3_case_representative_narrative import expected_r6b3_math_counter
    expected = expected_r6b3_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b4_indeterminacy_narrative import expected_r6b4_math_counter
    expected = expected_r6b4_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b5_primary_membership_narrative import expected_r6b5_math_counter
    expected = expected_r6b5_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b6_hopf_narrative import expected_r6b6_math_counter
    expected = expected_r6b6_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b7_bracket_narrative import expected_r6b7_math_counter
    expected = expected_r6b7_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b10a_bracket_alias import expected_r6b10a_math_counter
    expected = expected_r6b10a_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b10b_representative_alias import expected_r6b10b_math_counter
    expected = expected_r6b10b_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b11a_representative_conclusion_reason import expected_r6b11a_math_counter
    from tests.test_phase183_r6b11b_hopf_conclusion_reason import expected_r6b11b_math_counter
    expected = expected_r6b11a_math_counter(expected, with_citations=True)
    expected = expected_r6b11b_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b11c_projected_coset_reason import expected_r6b11c_math_counter
    expected = expected_r6b11c_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b11d_exactness_conclusion_narrative import expected_r6b11d_math_counter
    expected = expected_r6b11d_math_counter(expected, with_citations=True)
    from tests.test_phase183_r6b12a_low_dimensional_case_narrative import expected_r6b12a_math_counter
    expected = expected_r6b12a_math_counter(expected, with_citations=True)
    actual = Counter()
    for sentence in body.splitlines():
        if '$' not in sentence:
            continue
        prefix, math = sentence.split('$', 1)
        actual[(tuple(int(n) for n in re.findall(r'\[R(\d+)\]', prefix)), '$' + math)] += 1
    assert actual == expected
    assert direct_exactness == 2 and injections >= 2
    assert 'is exact' not in body
    assert '$i>3$ のとき' in body and r'$1\le i\le3$ のとき' in body
    assert 'いずれの場合も' in body
    assert r'任意の $γ\in \pi_{i + 2}(S^{4})$ に対し' in body
    assert r'任意の $δ\in \pi_{i + 1}(S^{3})$ に対し' in body
    assert '二つの不定性部分群はいずれも零' in body
    assert len(model.steps) == 223 and len(model.citations) == 13
    for line in lines:
        if line.role == 'root':
            assert_root_display(body, line.step_index, line.statement_latex)
