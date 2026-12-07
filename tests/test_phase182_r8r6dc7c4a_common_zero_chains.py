"""Shared zero-chain projection retains proof and display boundaries."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_12_body_binding import build_narrative_body_lines
from phase168_r3_29_order_projection import project_narrative_order, project_scoped_step_representatives
from phase176_r3r55_equality_display_isolated import projection
from phase179_r18_common_finite_order_renderer import projection as finite
from phase182_lemma52_closure import (
    build_lemma52_closure_bridge, lemma52_closure_scope, reconstruct_lemma52_closure,
)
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
    return model, order, body


@pytest.mark.parametrize('project', [projection.project_zero_transfer_chains,
                                    projection.project_quantified_zero_chains])
def test_shared_chain_requires_replay_and_complete_model(live, project, monkeypatch):
    model, order, body = live
    hidden, sentences = project(model, order, body)
    assert hidden and sentences
    assert project(replace(model, status=None), order, body) == (frozenset(), {})
    assert project(replace(model, open_goals=('pending',)), order, body) == (frozenset(), {})
    assert project(model, order + order[:1], body) == (frozenset(), {})
    assert project(model, tuple(reversed(order)), body) == (frozenset(), {})
    monkeypatch.setattr(finite, 'replayable_inference', lambda *_: False)
    assert project(model, order, body) == (frozenset(), {})
    assert model.status is ProofSearchStatus.COMPLETE


def test_both_compatibility_entries_call_same_engine(monkeypatch):
    calls = []

    def record(model, order, body, *, quantified):
        calls.append((model, order, body, quantified))
        return frozenset(), {}

    monkeypatch.setattr(projection, '_project_zero_chains', record)
    model, order, body = object(), (), {}
    assert projection.project_zero_transfer_chains(model, order, body) == (frozenset(), {})
    assert projection.project_quantified_zero_chains(model, order, body) == (frozenset(), {})
    assert calls == [(model, order, body, False), (model, order, body, True)]
