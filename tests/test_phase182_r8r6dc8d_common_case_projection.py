"""Verify case projection on the actual independently checked proof forest."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase168_r3_12_body_binding import build_narrative_body_lines
from phase168_r3_29_order_projection import project_narrative_order, project_scoped_step_representatives
from phase169_r3k_narrative_projection import project_exhaustive_case_sentences, direct_premise_citation_numbers
from phase176_r3r55_equality_display_isolated.projection import project_quantified_zero_chains, project_zero_transfer_chains
from phase179_r18_common_finite_order_renderer import projection as finite
from phase182_lemma52_closure import build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure
from phase182_lemma52_double import CaseClaim
from proof import ProofStep, ProofRule, InferenceRule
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
    zh, zs = project_zero_transfer_chains(model, order, body)
    qh, qs = project_quantified_zero_chains(model, order, body)
    return result, model, order, body, dict(suppressed=zh | qh, replaced={**zs, **qs})


def test_live_case_projection_retains_sources_and_shared_case(live):
    result, model, order, body, options = live
    original = model.steps, model.citations, model.step_citation_numbers
    hidden, sentences = project_exhaustive_case_sentences(model, order, body, **options)
    assert hidden == frozenset({83, 84}) and set(sentences) == {85}
    reps = project_scoped_step_representatives(model)
    _, parents, consumers, locate = narrative_graph_context(model, representatives=reps)
    assert {reps[p] for p in parents[85]} == hidden
    assert all(consumers[p] == {85} for p in hidden)
    assert consumers[60] == {69, 83} and 60 not in hidden and 68 not in hidden
    assert all(type(model.steps[p].conclusion) is CaseClaim for p in hidden)
    numbers = tuple(sorted({n for p in hidden for n in direct_premise_citation_numbers(model, model.steps[p], locate_step=locate)}))
    assert numbers == (6, 10)
    markdown = render_model_backed_narrative_markdown(result, model).split('\n証明\n', 1)[1]
    assert sentences[85] == '[R6], [R10]および既に示した各場合の結果より, いずれの場合も $' + body[85].statement_latex + '$.'
    assert markdown.count(sentences[85]) == 1
    assert all(body[p].statement_latex not in markdown for p in hidden)
    assert all(body[p].statement_latex in markdown for p in (60, 68, 69, 67))
    assert all(a is b for a, b in zip(original, (model.steps, model.citations, model.step_citation_numbers)))
    assert len(model.steps) == 223 and len(model.citations) == 13


def test_case_projection_rejects_external_use_and_protected_steps(live):
    _, model, order, body, options = live
    empty = frozenset(), {}
    for index in (83, 84, 85):
        assert project_exhaustive_case_sentences(replace(model, root_indices=model.root_indices + (index,)), order, body, **options) == empty
    for index in (83, 84):
        extra = ProofStep('independent consumer', (model.steps[index],), ProofRule.INFERENCE,
                          inference_rule=InferenceRule('independent consumer'))
        changed = replace(model, steps=model.steps + (extra,),
                          step_citation_numbers=model.step_citation_numbers + ((),),
                          root_indices=model.root_indices + (len(model.steps),))
        assert project_exhaustive_case_sentences(changed, order + (len(model.steps),), body, **options) == empty
    for key in ('suppressed', 'replaced'):
        blocked = dict(options)
        blocked[key] = set(options[key]) | {83}
        assert project_exhaustive_case_sentences(model, order, body, **blocked) == empty


def test_case_projection_rejects_missing_source_and_prior_case(live):
    _, model, order, body, options = live
    empty = frozenset(), {}
    for number in (6, 10):
        changed = replace(model, citations=tuple(replace(c, statement_bodies=()) if c.number == number else c for c in model.citations))
        assert project_exhaustive_case_sentences(changed, order, body, **options) == empty
    for index in (60, 67, 83, 84, 85):
        changed = dict(body)
        changed.pop(index)
        assert project_exhaustive_case_sentences(model, order, changed, **options) == empty
    changed = dict(body)
    changed[83] = SimpleNamespace(statement_latex=body[84].statement_latex)
    assert project_exhaustive_case_sentences(model, order, changed, **options) == empty


def test_case_projection_rejects_invalid_order_and_failed_replay(live, monkeypatch):
    _, model, order, body, options = live
    empty = frozenset(), {}
    other = order[-1]
    assert other not in (83, 84, 85)
    interrupted = tuple(i for i in order if i != other)
    pos = interrupted.index(84)
    interrupted = interrupted[:pos] + (other,) + interrupted[pos:]
    assert project_exhaustive_case_sentences(model, interrupted, body, **options) == empty
    real = finite.replayable_inference
    for index in (83, 84, 85):
        blocked = model.steps[index]
        monkeypatch.setattr(finite, 'replayable_inference', lambda claim, step: step is not blocked and real(claim, step))
        assert project_exhaustive_case_sentences(model, order, body, **options) == empty
