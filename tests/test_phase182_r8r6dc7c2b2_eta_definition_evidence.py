"""Checked definition evidence, not a second proof or statement formatter."""
from dataclasses import replace

import pytest

from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase168_r3_12_body_binding import build_narrative_body_lines
from phase168_r3_29_order_projection import (
    project_narrative_order, project_scoped_step_representatives,
)
import phase169_r3k_narrative_projection as projection
from phase176_r3r55_equality_display_isolated.projection import project_zero_transfer_chains
from phase182_lemma52_closure import (
    build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure,
)
from statement_proof_scope import verify_statement_proof
from toda_rules import TodaEtaFamilyDefinitionStatement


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
    hidden, chains = project_zero_transfer_chains(model, order, body)
    return result, model, reps, order, body, hidden, chains


def test_checked_definition_nodes_are_exact_premises(live):
    _, model, reps, order, body, hidden, chains = live
    positions = {id(s): i for i, s in enumerate(model.steps)}
    covered = set()
    for i in order:
        if i in hidden or i not in body:
            continue
        step = model.steps[i]
        chain_hidden = hidden if i in chains else frozenset()
        numbers, definitions = projection.project_specialization_citation_evidence(
            model, step, chain_hidden,
        )
        assert numbers == projection.project_specialization_citation_numbers(model, step, chain_hidden)
        for definition in definitions:
            assert isinstance(definition.conclusion, TodaEtaFamilyDefinitionStatement)
            covered.add(reps[positions[id(definition)]])
        if definitions:
            assert numbers
            no_bodies = replace(model, citations=tuple(
                replace(c, statement_bodies=()) for c in model.citations
            ))
            assert projection.project_specialization_citation_evidence(no_bodies, step, chain_hidden) == (numbers, ())
    required = {i for i in order if i not in body and isinstance(model.steps[i].conclusion, TodaEtaFamilyDefinitionStatement)}
    assert len(required) == 2
    assert required <= covered


def test_renderer_only_suppresses_warning_when_evidence_is_used(live, monkeypatch):
    from phase171_r20r13_eta_sentence_layout import projection as layout
    from tests.test_phase183_r5b3c_root_equality_chains import assert_root_display
    result, model, _, _, body, _, _ = live
    warning = '（数式表示未対応の中間推論は詳細な証明記録に保持しています。）'
    emitted = []
    formatter = layout.format_complete_proof_sentences

    def capture(lines, model, **kwargs):
        emitted.append(list(lines))
        return formatter(lines, model, **kwargs)

    monkeypatch.setattr(layout, 'format_complete_proof_sentences', capture)
    markdown = render_model_backed_narrative_markdown(result, model)
    assert warning not in markdown
    for i in model.root_indices:
        assert_root_display(markdown, i, body[i].statement_latex)
    real = projection.project_specialization_citation_evidence

    def no_coverage(model, step, hidden=frozenset()):
        numbers, _ = real(model, step, hidden)
        return numbers, ()

    monkeypatch.setattr(projection, 'project_specialization_citation_evidence', no_coverage)
    original = render_model_backed_narrative_markdown(result, model)
    assert warning in original
    # The warning is intentionally unowned; all sectioned/owned compression
    # must decline. Verify the former equality at the raw emission boundary.
    assert len(emitted) == 2
    raw = list(emitted[1])
    at = raw.index(warning)
    assert raw[at+1] == ''
    del raw[at:at+2]
    assert raw == emitted[0]
    assert '### (1) の証明' not in original
    assert all(body[i].statement_latex in original for i in model.root_indices)
