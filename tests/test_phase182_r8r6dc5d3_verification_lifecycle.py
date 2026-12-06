"""A candidate is not a certificate; verify once at each real trust boundary."""
from dataclasses import replace

import pytest

import phase168_r3_41p13_trust_boundary.verification as boundary
import statement_proof_scope as statements
from phase165_r52_partial_proof import ProofResult
from tests.test_phase182_r3_statement_scope import B, H, S, catalog, provider, rule, scope


@pytest.mark.parametrize('return_common', (False, True))
def test_public_direct_reconstruction_replays_once(monkeypatch, return_common):
    task, bridge = scope(), catalog()
    calls = []
    real = boundary.first_matching_inference_step

    def replay(*args, **kwargs):
        assert kwargs.get('replay') is True
        calls.append(args[0])
        return real(*args, **kwargs)

    monkeypatch.setattr(boundary, 'first_matching_inference_step', replay)
    result = statements.reconstruct_statement_proof(task, bridge, provider, return_common=return_common)
    assert isinstance(result, ProofResult if return_common else statements.StatementProof)
    assert len(calls) == 3


@pytest.mark.parametrize('return_common', (False, True))
def test_public_api_rejects_corrupted_candidate(monkeypatch, return_common):
    task, bridge = scope(), catalog()
    candidate = statements._build_statement_proof_candidate(task, bridge, provider)
    bad_root = replace(candidate.roots[0], inference_rule=rule(B, (H, S)))
    roots = (bad_root, candidate.roots[1])
    bad = replace(candidate, roots=roots, recorded_steps=roots)
    monkeypatch.setattr(statements, '_build_statement_proof_candidate', lambda *args: bad)
    with pytest.raises(boundary.UnverifiedProofTree):
        statements.reconstruct_statement_proof(task, bridge, provider, return_common=return_common)


def test_no_transferable_verification_after_registry_change():
    task, bridge = scope(), catalog()
    result = statements.reconstruct_statement_proof(task, bridge, provider, return_common=True)
    assert statements.verify_statement_proof(result, bridge, scope=task) == (3, 1)
    source = bridge.registry.assertion('source')
    bridge.registry._assertions['source'] = replace(source, reference_id='later')
    with pytest.raises(boundary.UnverifiedProofTree, match='GIVEN'):
        statements.verify_statement_proof(result, bridge, scope=task)


@pytest.mark.parametrize('damage', ('inference', 'registry'))
def test_web_verifies_current_candidate_before_model(monkeypatch, damage):
    import web_statement_proof as web
    from web_app import create_app
    original = web._build_lemma52_closure_candidate
    seen, checked = [], []
    real_verify = web.verify_statement_proof

    def verify(result, bridge, *, scope):
        checked.append(result)
        return real_verify(result, bridge, scope=scope)

    def damaged(bridge, *, scope):
        result = original(bridge, scope=scope)
        seen.append(result)
        if damage == 'registry':
            source = bridge.registry.assertion(web.PRIMARY_ID)
            bridge.registry._assertions[web.PRIMARY_ID] = replace(
                source, reference_id=bridge.registry.assertion(scope.citing_assertion_id).reference_id,
            )
            return result
        bad_root = replace(result.roots[0], inference_rule=result.roots[1].inference_rule)
        roots = (bad_root,) + result.roots[1:]
        return replace(result, roots=roots, recorded_steps=roots)

    def forbidden(*args, **kwargs):
        pytest.fail('unverified candidate crossed the model boundary')

    monkeypatch.setattr(web, '_build_lemma52_closure_candidate', damaged)
    monkeypatch.setattr(web, 'verify_statement_proof', verify)
    monkeypatch.setattr(web, 'build_linked_proof_narrative_model', forbidden)
    app = create_app()
    app.config.update(TESTING=True)
    response = app.test_client().get('/statements?chapter=5&statement=lemma-5-2')
    assert len(seen) == len(checked) == 1
    assert response.status_code == 503
    assert b'id="statement-proof-status"' not in response.data
