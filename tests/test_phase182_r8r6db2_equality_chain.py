"""Typed quantified equality display and proof-supported sign resolution."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase168_r3_12_body_binding import build_narrative_body_lines
from phase168_r3_29_order_projection import project_narrative_order, project_scoped_step_representatives
from phase176_r3r55_equality_display_isolated.projection import (
    project_quantified_zero_chains, project_equality_reason,
)
from phase182_lemma52_closure import (
    build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure,
)
from phase182_lemma52_double import UniversalGroupClaim
from proof import ProofRule, ProofStep, InferenceRule
from statement_proof_scope import verify_statement_proof


@pytest.fixture(scope='module')
def live():
    bridge = build_lemma52_closure_bridge()
    scope = lemma52_closure_scope()
    result = reconstruct_lemma52_closure(bridge, scope=scope)
    assert verify_statement_proof(result, bridge, scope=scope) == (204, 16)
    model = build_linked_proof_narrative_model(result, bridge)
    reps = project_scoped_step_representatives(model)
    order = tuple(dict.fromkeys(reps[e.step_index] for e in project_narrative_order(model)))
    body = {line.step_index: line for line in build_narrative_body_lines(result, model)}
    return result, model, order, body


def test_live_quantified_chain_preserves_binding_and_citations(live):
    from phase168_r3_3_proof_narrative_model import narrative_graph_context
    from phase169_r3k_narrative_projection import direct_premise_citation_numbers
    from tests.test_phase183_r5b3c_root_equality_chains import assert_root_display

    result, model, order, body = live
    hidden, sentences = project_quantified_zero_chains(model, order, body)
    assert len(hidden) == 4 and len(sentences) == 1
    final, = sentences
    reps = project_scoped_step_representatives(model)
    _, parents, consumers, locate = narrative_graph_context(model, representatives=reps)
    assert not hidden.intersection(reps[i] for i in model.root_indices + model.hypothesis_indices)
    assert all(consumers[i] <= hidden | {final} for i in hidden)
    assert all(model.steps[i].rule is ProofRule.INFERENCE for i in hidden)
    assert all(not model.step_citation_numbers[i] for i in hidden)
    assert all(isinstance(model.steps[i].conclusion, UniversalGroupClaim) for i in hidden)
    assert all(model.steps[i].conclusion.binding == model.steps[final].conclusion.binding for i in hidden)
    citations = sorted({n for i in hidden for n in direct_premise_citation_numbers(
        model, model.steps[i], locate_step=locate)})
    assert citations == [6]
    prefix = body[final].statement_latex.split(r':\quad ')[0] + r':\quad '
    sentence = sentences[final]
    assert sentence.startswith('[R6]および既に示した零等式より, $' + prefix)
    assert sentence.count(' = ') == 3 and sentence.endswith(' = 0$.')
    assert sentence.count(r'\forall') == 1
    text = render_model_backed_narrative_markdown(result, model).split('\n証明\n', 1)[1]
    from tests.test_phase183_r6b2_direct_consequence_narrative import EXPECTED, LEMMA
    before, after, keys, _ = EXPECTED[LEMMA][2]
    assert keys == (78,79) and sentence == before[0] and final == keys[0]
    from tests.test_phase183_r6b4_indeterminacy_narrative import EXPECTED as R6B4
    assert R6B4[0][0][1] == after and R6B4[0][2] == (73, 78, 79)
    from tests.test_phase183_r6b10a_bracket_alias import expected_r6b10a_sentence
    assert text.splitlines().count(expected_r6b10a_sentence(R6B4[0][1])) == 1
    assert after not in text.splitlines() and sentence not in text.splitlines()
    assert all('$' + body[i].statement_latex + '$' not in text for i in hidden)
    for line in body.values():
        if line.role == 'root':
            assert_root_display(text, line.step_index, line.statement_latex)
    for index in order:
        if isinstance(model.steps[index].conclusion, UniversalGroupClaim) and index not in hidden | {final}:
            if index in (79, 80):
                latex = body[index].statement_latex
                binding, relation = latex.removeprefix(r'\forall\,').split(r':\quad ', 1)
                public = next(row for _, row, keys, _ in R6B4 if index in keys)
                assert f'任意の ${binding}$ に対し' in public
                assert f'${relation}$' in public
                assert text.splitlines().count(expected_r6b10a_sentence(public)) == 1
            else:
                assert body[index].statement_latex in text
    assert len(model.steps) == 223 and len(model.citations) == 13


def test_quantified_chain_rejects_changed_binding_and_protects_consumers(live):
    from phase168_r3_3_proof_narrative_model import narrative_graph_context
    from phase179_r18_common_finite_order_renderer import projection as finite
    from unittest.mock import patch

    _, model, order, body = live
    hidden, sentences = project_quantified_zero_chains(model, order, body)
    assert len(hidden) == 4 and len(sentences) == 1
    final, = sentences
    reps = project_scoped_step_representatives(model)
    _, parents, consumers, _ = narrative_graph_context(model, representatives=reps)
    middle, = [i for i in hidden if set(reps[p] for p in parents[i]) <= hidden
               and len(parents[i]) == 2]
    empty = (frozenset(), {})
    protected = replace(model, root_indices=model.root_indices + (middle,))
    assert project_quantified_zero_chains(protected, order, body) == empty
    citations = list(model.step_citation_numbers)
    citations[middle] = (1,)
    assert project_quantified_zero_chains(replace(model, step_citation_numbers=tuple(citations)), order, body) == empty
    changed = dict(body)
    changed[middle] = SimpleNamespace(statement_latex=body[middle].statement_latex.replace(r'\forall\,', r'\forall\,x, '))
    assert project_quantified_zero_chains(model, order, changed) == empty

    # If an individual equation is also needed elsewhere, preserve it and
    # the other individual equations: only the old intermediate is hidden.
    for index in sorted(hidden):
        consumer = ProofStep('another consumer', (model.steps[index],), ProofRule.INFERENCE,
                             inference_rule=InferenceRule('additional consumer'))
        added = replace(model, steps=model.steps + (consumer,),
                        step_citation_numbers=model.step_citation_numbers + ((),),
                        root_indices=model.root_indices + (len(model.steps),))
        plan = project_quantified_zero_chains(added, order + (len(model.steps),), body)
        if index == middle:
            assert plan == empty
        else:
            assert plan == (frozenset({middle}), {final: '$' + sentences[final].split('$', 1)[1]})
    individual = hidden - {middle}
    fallback = (frozenset({middle}), {final: '$' + sentences[final].split('$', 1)[1]})
    for index in individual:
        assert project_quantified_zero_chains(
            replace(model, root_indices=model.root_indices + (index,)), order, body) == fallback
    no_source_body = replace(model, citations=tuple(
        replace(c, statement_bodies=()) if c.number == 6 else c for c in model.citations))
    assert project_quantified_zero_chains(no_source_body, order, body) == fallback
    # An unrelated display between chain nodes must prevent consolidation.
    first = min(order.index(i) for i in hidden)
    intruder = order[-1]
    assert intruder not in hidden | {final}
    interrupted = tuple(i for i in order if i != intruder)
    interrupted = interrupted[:first + 1] + (intruder,) + interrupted[first + 1:]
    assert project_quantified_zero_chains(model, interrupted, body) == fallback
    real = finite.replayable_inference
    blocked = model.steps[min(individual)]
    with patch.object(finite, 'replayable_inference', side_effect=lambda claim, node: (
            False if node is blocked else real(claim, node))):
        assert project_quantified_zero_chains(model, order, body) == fallback


def test_sign_and_substitution_reasons_require_actual_premises(live):
    result, model, order, body = live
    reasons = {i: project_equality_reason(model.steps[i]) for i in order}
    assert list(reasons.values()).count('符号を解消して, ') == 2
    assert list(reasons.values()).count('2倍が零なので, ') == 2
    assert list(reasons.values()).count('単射性より, ') == 1
    assert list(reasons.values()).count('既に示した等式を代入して, ') >= 1
    for i, reason in reasons.items():
        if reason:
            step = model.steps[i]
            assert project_equality_reason(replace(step, premises=())) is None
            assert project_equality_reason(replace(step, rule=ProofRule.GIVEN)) is None
    text = render_model_backed_narrative_markdown(result, model).split('\n証明\n', 1)[1]
    assert text.count('符号を解消して, ') == 0
    assert text.count('2倍が零なので, ') == 0
    from tests.test_phase183_r6b2_direct_consequence_narrative import EXPECTED as R6B2, LEMMA
    from tests.test_phase183_r6b10b_representative_alias import expected_r6b10b_sentence
    from tests.test_phase183_r6b11a_representative_conclusion_reason import expected_r6b11a_sentence
    from tests.test_phase183_r6b11b_hopf_conclusion_reason import expected_r6b11b_sentence
    for i in (1, 3):
        before, after, _, _ = R6B2[LEMMA][i]
        assert all(row not in text.splitlines() for row in before)
        assert text.splitlines().count(expected_r6b11b_sentence(expected_r6b11a_sentence(expected_r6b10b_sentence(after)))) == 1
    assert text.count('単射性より, ') >= 2
    from tests.test_phase183_r6b1_exactness_narrative import EXPECTED, LEMMA_ROUTE
    from tests.test_phase183_r6b11d_exactness_conclusion_narrative import EDIT as exactness
    assert tuple(edit[1] for edit in EXPECTED[LEMMA_ROUTE]) == exactness["before"]
    assert all(row not in text.splitlines() for row in exactness["before"])
    assert text.splitlines().count(exactness["after"]) == 1
    from tests.test_phase183_r5b3c_root_equality_chains import assert_root_display
    assert_root_display(text, 222, body[222].statement_latex)
