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
    result, model, order, body = live
    hidden, sentences = project_quantified_zero_chains(model, order, body)
    assert len(hidden) == len(sentences) == 1
    middle, = hidden
    final, = sentences
    assert not hidden.intersection(model.root_indices + model.hypothesis_indices)
    assert not model.step_citation_numbers[middle]
    assert isinstance(model.steps[middle].conclusion, UniversalGroupClaim)
    assert model.steps[middle].conclusion.binding == model.steps[final].conclusion.binding
    prefix = body[final].statement_latex.split(r':\quad ')[0] + r':\quad '
    sentence = sentences[final]
    assert sentence.startswith('$' + prefix)
    assert sentence.count(' = ') == 3 and sentence.endswith(' = 0$.')
    assert sentence.count(r'\forall') == 1
    text = render_model_backed_narrative_markdown(result, model).split('\n証明\n', 1)[1]
    assert sentence in text
    for line in body.values():
        if line.role == 'root':
            assert line.statement_latex in text
    # Cited quantified equalities are not suppressed or reassigned.
    for index in order:
        if isinstance(model.steps[index].conclusion, UniversalGroupClaim) and index != middle and index != final:
            assert body[index].statement_latex in text


def test_quantified_chain_rejects_changed_binding_and_protects_consumers(live):
    _, model, order, body = live
    hidden, sentences = project_quantified_zero_chains(model, order, body)
    middle, = hidden
    final, = sentences
    protected = replace(model, root_indices=model.root_indices + (middle,))
    assert project_quantified_zero_chains(protected, order, body) == (frozenset(), {})
    citations = list(model.step_citation_numbers)
    citations[middle] = (1,)
    assert project_quantified_zero_chains(replace(model, step_citation_numbers=tuple(citations)), order, body) == (frozenset(), {})
    changed = dict(body)
    changed[middle] = SimpleNamespace(statement_latex=body[middle].statement_latex.replace(r'\forall\,', r'\forall\,x, '))
    assert project_quantified_zero_chains(model, order, changed) == (frozenset(), {})
    consumer = ProofStep('another consumer', (model.steps[middle],), ProofRule.INFERENCE,
                         inference_rule=InferenceRule('additional consumer'))
    added = replace(model, steps=model.steps + (consumer,),
                    step_citation_numbers=model.step_citation_numbers + ((),),
                    root_indices=model.root_indices + (len(model.steps),))
    assert project_quantified_zero_chains(added, order + (len(model.steps),), body) == (frozenset(), {})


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
    assert text.count('符号を解消して, ') == 2
    assert text.count('2倍が零なので, ') == 2
    assert text.count('単射性より, ') >= 2
    assert '既に示した等式を代入して, ' in text
