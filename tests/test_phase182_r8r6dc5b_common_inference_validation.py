"""Common inference validation: preserve exact identity and replay policy."""
from dataclasses import replace

import pytest

import phase164_r8_proofstep_factory as factory
import phase165_r3_recursive_search as search
import phase168_r3_41p13_trust_boundary.verification as verification
from proof import InferenceMatch, InferenceRule, PremisePattern, ProofRule, ProofStep
from proof_origin_capture import capture_search_origins
from statement_proof_scope import reconstruct_statement_proof
from tests.test_phase182_r3_statement_scope import A, H, S, Claim, catalog, provider, scope


@pytest.mark.parametrize('replay', (False, True))
def test_real_matcher_and_rule_guard(replay):
    premise = ProofStep(Claim('input'), (), ProofRule.GIVEN)
    rule = InferenceRule(
        'fixture',
        premise_patterns=(PremisePattern(statement_type=Claim, statement_pattern=Claim('input')),),
        conclusion_pattern=Claim('output'),
    )
    step = factory.first_matching_inference_step(rule, (premise,), Claim('output'), replay=replay)
    assert step is not None and step.rule is ProofRule.INFERENCE
    assert step.inference_rule is rule and step.premises[0] is premise
    assert factory.first_matching_inference_step(rule, (premise,), Claim('wrong'), replay=replay) is None
    blocked = replace(rule, match_guard=lambda premises, bindings: False)
    assert factory.first_matching_inference_step(blocked, (premise,), Claim('output'), replay=replay) is None
    assert factory.first_matching_inference_step(rule, (), Claim('output'), replay=replay) is None


@pytest.mark.parametrize('replay', (False, True))
@pytest.mark.parametrize('kind', ('short', 'long', 'reordered', 'equal_copy'))
def test_exact_premise_identity_and_arity(monkeypatch, replay, kind):
    a = ProofStep('a', (), ProofRule.GIVEN)
    b = ProofStep('b', (), ProofRule.GIVEN)
    a_copy = replace(a)
    assert a_copy == a and a_copy is not a
    premises = (a, b)
    wrong = {'short': (a,), 'long': (a, b, a), 'reordered': (b, a),
             'equal_copy': (a_copy, b)}[kind]
    rule = InferenceRule('fixture', conclusion_builder=lambda steps: 'goal')
    monkeypatch.setattr(factory, 'find_inference_matches_for_rule',
                        lambda rule, available: (InferenceMatch(rule, wrong),))
    assert factory.first_matching_inference_step(rule, premises, 'goal', replay=replay) is None


@pytest.mark.parametrize('replay', (False, True))
def test_equal_but_different_conclusion_type_is_rejected(replay):
    rule = InferenceRule('fixture', conclusion_builder=lambda steps: True)
    assert True == 1
    assert factory.first_matching_inference_step(rule, (), 1, replay=replay) is None
    assert factory.first_matching_inference_step(rule, (), True, replay=replay).conclusion is True


@pytest.mark.parametrize('replay', (False, True))
def test_first_success_does_not_apply_later_candidate(monkeypatch, replay):
    calls = []
    def build(steps):
        calls.append(steps)
        if len(calls) > 1:
            pytest.fail('later candidate must not be applied')
        return 'goal'
    rule = InferenceRule('fixture', conclusion_builder=build)
    match = InferenceMatch(rule, ())
    monkeypatch.setattr(factory, 'find_inference_matches_for_rule',
                        lambda rule, premises: (match, match))
    result = factory.first_matching_inference_step(rule, (), 'goal', replay=replay)
    assert result.conclusion == 'goal' and calls == [()]


def test_search_and_replay_preserve_distinct_application_order(monkeypatch):
    a = ProofStep('a', (), ProofRule.GIVEN)
    b = ProofStep('b', (), ProofRule.GIVEN)
    def build(steps):
        if steps[0] is b:
            raise ValueError('earlier incompatible candidate')
        return 'goal'
    rule = InferenceRule('fixture', conclusion_builder=build)
    monkeypatch.setattr(factory, 'find_inference_matches_for_rule',
                        lambda rule, premises: (InferenceMatch(rule, (b, a)), InferenceMatch(rule, (a, b))))
    root = factory.first_matching_inference_step(rule, (a, b), 'goal')
    assert root.premises[0] is a and root.premises[1] is b
    with pytest.raises(verification.UnverifiedProofTree, match='inference replay failed') as caught:
        verification.verify_proof_forest((root,), lambda step: step is a or step is b)
    assert isinstance(caught.value.__cause__, ValueError)


def test_replay_does_not_record_factory_origin_and_rejects_tampering():
    premise = ProofStep(Claim('input'), (), ProofRule.GIVEN)
    rule = InferenceRule(
        'fixture',
        premise_patterns=(PremisePattern(statement_type=Claim, statement_pattern=Claim('input')),),
        conclusion_pattern=Claim('output'),
    )
    with capture_search_origins() as observation:
        step = factory.first_matching_inference_step(rule, (premise,), Claim('output'))
        assert observation.factory_output_count == 1 and observation.contains_factory_step(step)
        assert verification.verify_proof_forest((step,), lambda s: s is premise) == (1, 1)
        assert observation.factory_output_count == 1
        with pytest.raises(verification.UnverifiedProofTree, match='matching derivation'):
            verification.verify_proof_forest((replace(step, conclusion=Claim('false')),), lambda s: s is premise)
        assert observation.factory_output_count == 1


def test_both_search_modes_and_verifier_use_common_function(monkeypatch):
    real = factory.first_matching_inference_step
    calls = []
    def observed(rule, premises, conclusion, **kwargs):
        result = real(rule, premises, conclusion, **kwargs)
        calls.append((kwargs.get('replay', False), premises, result))
        return result
    monkeypatch.setattr(search, 'first_matching_inference_step', observed)
    monkeypatch.setattr(verification, 'first_matching_inference_step', observed)
    bridge = catalog()
    source = bridge.proof_links[0].step
    # Ordinary unscoped search, using the same typed prior source fixture.
    rule = InferenceRule('ordinary fixture',
                         premise_patterns=(PremisePattern(statement_type=type(S), statement_pattern=S),),
                         conclusion_pattern=A)
    result = search.reconstruct_registered_goal(
        A, bridge, 'target', lambda goal: (search.GoalExpansion(rule, (S,)),),
        lookup_mode='typed_reference_publication',
    )
    assert result.premises[0] is source and calls[-1] == (False, (source,), result)
    assert verification.verify_proof_forest((result,), lambda s: s is source) == (1, 1)
    assert calls[-1][0] is True
    calls.clear()
    task = scope()
    result = reconstruct_statement_proof(task, bridge, provider, return_common=True)
    assert result.roots[0].premises[0] is task.hypothesis_step(H)
    assert result.roots[0].premises[1] is source
    assert any(not replay for replay, _, _ in calls)
    assert any(replay for replay, _, _ in calls)
