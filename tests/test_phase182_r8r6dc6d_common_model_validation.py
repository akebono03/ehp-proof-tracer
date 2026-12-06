"""Common structural validation, separate from mathematical verification."""
from dataclasses import replace

import pytest

import phase168_r3_12_body_binding as body
from phase165_r52_partial_proof import (
    ProofSearchStatus, make_partial_proof_result, normalize_proof_result,
)
from phase168_r3_3_proof_narrative_model import build_proof_narrative_model
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep
from statement_proof_scope import reconstruct_statement_proof
from tests.test_phase182_r3_statement_scope import A, B, catalog, provider, scope


def sample(kind):
    if kind == 'scoped':
        task, bridge = scope(), catalog()
        result = reconstruct_statement_proof(task, bridge, provider, return_common=True)
        return result, build_linked_proof_narrative_model(result, bridge)
    leaf = ProofStep(A, (), ProofRule.GIVEN, inference_rule=InferenceRule(
        name='source', literature_reference=LiteratureReference('source', locator='source'),
    ))
    root = ProofStep(B, (leaf,), ProofRule.INFERENCE, inference_rule=InferenceRule(name='derive'))
    result = normalize_proof_result(make_partial_proof_result(
        n=3, k=3, status=ProofSearchStatus.COMPLETE, proven_steps=(leaf, root), conclusion=B,
    ))
    return result, build_proof_narrative_model(result)


@pytest.mark.parametrize('kind', ('group', 'scoped'))
def test_common_indices_and_exact_node_binding(kind):
    result, model = sample(kind)
    roots, hypotheses = body.validate_narrative_model(result, model)
    assert roots == model.root_indices and hypotheses == model.hypothesis_indices
    assert all(model.steps[i] is r for i, r in zip(roots, result.roots))
    assert all(model.steps[i] is h for i, h in zip(hypotheses, result.hypothesis_steps))
    with pytest.raises(ValueError, match='exact proof identities'):
        body.validate_narrative_model(result, replace(model, steps=tuple(replace(s) for s in model.steps)))


@pytest.mark.parametrize('kind', ('group', 'scoped'))
@pytest.mark.parametrize('damage', ('roots', 'hypotheses', 'status', 'open_goals', 'diagnostics', 'target'))
def test_native_metadata_rejected(kind, damage):
    result, model = sample(kind)
    changes = dict(roots={'root_indices': ()}, hypotheses={'hypothesis_indices': (0, 0)},
                   status={'status': ProofSearchStatus.PARTIAL}, open_goals={'open_goals': (A,)},
                   diagnostics={'diagnostics': ('unexpected',)}, target={'target': 'foreign'})
    with pytest.raises(ValueError, match='model does not match'):
        body.validate_narrative_model(result, replace(model, **changes[damage]))


@pytest.mark.parametrize('kind', ('group', 'scoped'))
def test_all_citation_checks_precede_any_formatting(monkeypatch, kind):
    result, model = sample(kind)
    assert model.citations
    def forbidden(*args, **kwargs):
        pytest.fail('malformed model must not reach formatting')
    monkeypatch.setattr(body, '_group_proof_statement_latex', forbidden)
    numbers = list(model.step_citation_numbers)
    numbers[-1] = (len(model.citations) + 1,)
    with pytest.raises(ValueError, match='missing or unrelated|disagree'):
        body.build_narrative_body_lines(result, replace(model, step_citation_numbers=tuple(numbers)))
    citation = model.citations[0]
    for damaged in (replace(citation, number=True),
                    replace(citation, step_indices=(False,)),
                    replace(citation, step_indices=citation.step_indices * 2)):
        with pytest.raises(ValueError):
            body.build_narrative_body_lines(result, replace(model, citations=(damaged,) + model.citations[1:]))


def test_matching_malformed_scope_metadata_is_not_accepted():
    result, model = sample('scoped')
    invalid = replace(result, diagnostics=('unexpected',))
    with pytest.raises(ValueError, match='scoped model does not match'):
        body.validate_narrative_model(invalid, replace(model, diagnostics=invalid.diagnostics))


def test_partial_native_keeps_unresolved_state():
    leaf = ProofStep(A, (), ProofRule.GIVEN)
    result = normalize_proof_result(make_partial_proof_result(
        n=3, k=3, status=ProofSearchStatus.PARTIAL, proven_steps=(leaf,), open_goals=(B,),
    ))
    model = build_proof_narrative_model(result)
    assert body.validate_narrative_model(result, model) == ((), ())
    with pytest.raises(ValueError, match='native group model'):
        body.validate_narrative_model(result, replace(model, open_goals=()))


@pytest.mark.parametrize('kind', ('group', 'scoped'))
def test_validation_does_not_replay_inferences(monkeypatch, kind):
    import phase168_r3_41p13_trust_boundary.verification as verification
    result, model = sample(kind)
    def forbidden(*args, **kwargs):
        pytest.fail('display validation must not replay inference')
    monkeypatch.setattr(verification, 'first_matching_inference_step', forbidden)
    assert body.validate_narrative_model(result, model) == (model.root_indices, model.hypothesis_indices)
