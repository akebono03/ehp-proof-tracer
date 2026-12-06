"""Use the common result in the existing narrative model handoff."""
from dataclasses import replace

import pytest

import phase165_r52_partial_proof as results
from phase168_r3_3_proof_narrative_model import build_proof_narrative_model
from proof import ProofRule, ProofStep
from statement_proof_scope import reconstruct_statement_proof
from tests.test_phase182_r3_statement_scope import A, B, catalog, provider, scope


@pytest.fixture
def observed(monkeypatch):
    original = results.normalize_proof_result
    calls = []

    def normalize(result):
        common = original(result)
        calls.append((result, common))
        return common

    monkeypatch.setattr(results, "normalize_proof_result", normalize)
    return calls


def test_common_result_drives_root_and_metadata(observed):
    first = ProofStep(A, (), ProofRule.GIVEN)
    other = ProofStep(B, (), ProofRule.GIVEN)
    last = replace(first)
    result = results.make_partial_proof_result(
        n=3, k=3, status=results.ProofSearchStatus.COMPLETE,
        proven_steps=(first, other, last), conclusion=A,
    )
    model = build_proof_narrative_model(result)
    (supplied, common), = observed
    assert supplied is result
    assert model.steps[model.root_index] is common.roots[0] is last
    assert model.steps == common.recorded_steps
    assert model.status is common.status
    assert model.target is common.search_request
    assert model.root_indices == (model.root_index,) == (2,)
    assert not model.hypothesis_indices


def test_common_result_preserves_incomplete_metadata(observed):
    result = results.make_partial_proof_result(
        n=3, k=3, status=results.ProofSearchStatus.SEARCH_FAILED,
        open_goals=(A,), diagnostics=("unresolved",),
    )
    model = build_proof_narrative_model(result)
    (supplied, common), = observed
    assert supplied is result
    assert model.root_index is None and model.root_indices == ()
    assert model.status is common.status
    assert model.open_goals is common.open_goals
    assert model.diagnostics is common.diagnostics
    assert model.target is common.search_request


def test_common_result_preserves_conditional_root_identity(observed):
    bridge, task = catalog(), scope()
    result = reconstruct_statement_proof(task, bridge, provider)
    model = build_proof_narrative_model(result)
    (supplied, common), = observed
    assert supplied is result
    assert model.status is common.status
    assert model.target is None and model.root_index is None
    assert len(model.root_indices) == len(common.roots)
    assert all(model.steps[i] is root for i, root in zip(model.root_indices, common.roots))
    assert len(model.hypothesis_indices) == len(common.hypothesis_steps)
    assert all(model.steps[i] is h for i, h in zip(model.hypothesis_indices, common.hypothesis_steps))


def test_both_canonical_web_routes_use_common_result(observed):
    from web_app import create_app

    app = create_app()
    app.config.update(TESTING=True)
    client = app.test_client()
    group = client.get("/?n=5&k=3")
    assert group.status_code == 200
    assert b"generic-complete-proof" in group.data
    statement = client.get("/statements?chapter=5&statement=lemma-5-2")
    assert statement.status_code == 200
    assert b'id="statement-proof-status"' in statement.data
    assert any(common.search_request is not None and len(common.roots) == 1
               for _, common in observed)
    assert any(len(common.roots) == 4 and len(common.hypothesis_steps) == 3
               for _, common in observed)
