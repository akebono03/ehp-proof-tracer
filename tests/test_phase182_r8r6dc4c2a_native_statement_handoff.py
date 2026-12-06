"""Native statement handoff must retain the exact verified result object."""
from dataclasses import replace

import pytest

import statement_proof_scope as statements
from phase165_r52_partial_proof import ProofResult, ProofSearchStatus
from phase168_r3_41p13_trust_boundary.verification import UnverifiedProofTree
from phase168_r3_3_proof_narrative_model import build_proof_narrative_model
from proof import ProofRule, ProofStep
from tests.test_phase182_r3_statement_scope import A, H, catalog, provider, scope


def test_native_scope_verification_rejects_forged_metadata_and_record():
    task, bridge = scope(), catalog()
    result = statements.reconstruct_statement_proof(task, bridge, provider, return_common=True)
    assert statements.verify_statement_proof(result, bridge, scope=task) == (3, 1)
    fake_hypothesis = replace(task.hypothesis_step(H))
    assert fake_hypothesis is not task.hypothesis_step(H)
    bad_results = (
        replace(result, hypothesis_steps=(fake_hypothesis,)),
        replace(result, hypothesis_steps=()),
        replace(result, declared_goals=()),
        replace(result, recorded_steps=result.roots + (ProofStep(A, (), ProofRule.GIVEN),)),
        replace(result, source_scope=scope()),
        replace(result, diagnostics=('unexpected diagnostic',)),
        replace(result, status=ProofSearchStatus.PARTIAL),
    )
    for malformed in bad_results:
        with pytest.raises(UnverifiedProofTree):
            statements.verify_statement_proof(malformed, bridge, scope=task)
    with pytest.raises(UnverifiedProofTree):
        statements.verify_statement_proof(result, bridge, scope=scope())
    with pytest.raises(ValueError, match='foreign scoped hypothesis'):
        build_proof_narrative_model(bad_results[0])


def test_legacy_and_native_scoped_models_preserve_same_exact_forest():
    from phase168_r3_4_link_bridge import build_linked_proof_narrative_model

    task, bridge = scope(), catalog()
    result = statements.reconstruct_statement_proof(task, bridge, provider, return_common=True)
    legacy = statements.StatementProof(task, result.roots)
    native_model = build_linked_proof_narrative_model(result, bridge)
    old_model = build_linked_proof_narrative_model(legacy, bridge)
    assert native_model == old_model
    assert tuple(map(id, native_model.steps)) == tuple(map(id, old_model.steps))
    assert all(native_model.steps[i] is root for i, root in zip(native_model.root_indices, result.roots))
    assert all(native_model.steps[i] is h for i, h in zip(native_model.hypothesis_indices, result.hypothesis_steps))


def test_real_web_statement_handoff_never_constructs_legacy_result(monkeypatch):
    import phase182_lemma52_closure as closure
    import web_statement_proof as web
    from web_app import create_app

    produced, verified, modeled, rendered = [], [], [], []
    original_producer = closure.reconstruct_statement_proof
    original_verify = statements.verify_statement_proof
    original_link = web.build_linked_proof_narrative_model
    original_render = web.render_model_backed_narrative_markdown

    def forbid_legacy(*args, **kwargs):
        pytest.fail('canonical native path constructed StatementProof')

    def produce(*args, **kwargs):
        assert kwargs.get('return_common') is True
        result = original_producer(*args, **kwargs)
        produced.append(result)
        return result

    def verify(result, bridge, *, scope):
        counts = original_verify(result, bridge, scope=scope)
        verified.append((result, bridge, scope, counts))
        return counts

    def link(result, bridge):
        assert any(entry[0] is result and entry[1] is bridge for entry in verified)
        model = original_link(result, bridge)
        modeled.append((result, model))
        return model

    def render(result, model):
        assert modeled[-1][0] is result and modeled[-1][1] is model
        rendered.append((result, model))
        return original_render(result, model)

    monkeypatch.setattr(statements.StatementProof, '__init__', forbid_legacy)
    monkeypatch.setattr(closure, 'reconstruct_statement_proof', produce)
    monkeypatch.setattr(statements, 'verify_statement_proof', verify)
    monkeypatch.setattr(web, 'verify_statement_proof', verify)
    monkeypatch.setattr(web, 'build_linked_proof_narrative_model', link)
    monkeypatch.setattr(web, 'render_model_backed_narrative_markdown', render)
    app = create_app()
    app.config.update(TESTING=True)
    response = app.test_client().get('/statements?chapter=5&statement=lemma-5-2')
    assert response.status_code == 200
    assert b'id="statement-proof-status"' in response.data
    result, = produced
    assert isinstance(result, ProofResult)
    assert len(verified) == 2
    assert all(r is result and s is result.source_scope and counts == (204, 16)
               for r, _, s, counts in verified)
    assert verified[0][1] is verified[1][1]
    assert len(modeled) == len(rendered) == 1
    assert modeled[0][0] is rendered[0][0] is result
    model = rendered[0][1]
    assert len(model.steps) == 223
    assert len(model.root_indices) == 4 and len(model.hypothesis_indices) == 3
    assert len(model.citations) == 13
    assert all(citation.statement_bodies for citation in model.citations)
    assert all(model.steps[i] is r for i, r in zip(model.root_indices, result.roots))
    assert all(model.steps[i] is h for i, h in zip(model.hypothesis_indices, result.hypothesis_steps))
