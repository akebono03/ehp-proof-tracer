"""Common source projection is independent of the generic formatting mode."""
from dataclasses import replace

import pytest

import phase168_r3_37c_reference_projection as projection
from phase182_lemma52_closure import build_lemma52_closure_bridge
from phase182_lemma52_hopf import REVIEWED
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep
from unified_statement_registry import UnifiedStatementRegistry


@pytest.mark.parametrize('scoped', (False, True))
@pytest.mark.parametrize('damage', ('scope', 'content', 'scope_and_content'))
def test_invalid_reviewed_source_cannot_use_generic_fallback(monkeypatch, scoped, damage):
    bridge = build_lemma52_closure_bridge()
    source_id = REVIEWED[0][0]
    key = 'phase182:typed:' + source_id
    registry = UnifiedStatementRegistry()
    for reference in bridge.registry._references.values():
        registry.add_reference(reference)
    for assertion in bridge.registry._assertions.values():
        if assertion.assertion_id == key:
            if damage in ('scope', 'scope_and_content'):
                assertion = replace(assertion, scope=('invalid reviewed scope',))
            if damage in ('content', 'scope_and_content'):
                assertion = replace(assertion, content='unreviewed content')
        registry.add_assertion(assertion)

    def forbidden(*args, **kwargs):
        pytest.fail('reviewed source must not enter a generic formatter')

    monkeypatch.setattr(projection, 'typed_sentence', forbidden)
    monkeypatch.setattr(projection, '_group_proof_statement_latex', forbidden)
    monkeypatch.setattr(projection, '_verified_source_sentence', forbidden)
    assert projection.project_reference_bodies(registry, (key,), scoped=scoped) == ()


def test_reviewed_source_has_one_projection_in_both_modes():
    bridge = build_lemma52_closure_bridge()
    keys = tuple('phase182:typed:' + row[0] for row in REVIEWED)
    for key in keys:
        plain = projection.project_reference_bodies(bridge.registry, (key,))
        assert len(plain) == 1
        assert projection.project_reference_bodies(bridge.registry, (key,), scoped=True) == plain


@pytest.mark.parametrize('kind', (ProofRule.GIVEN, ProofRule.INFERENCE, ProofRule.HYPOTHESIS))
@pytest.mark.parametrize('source_scope', (None, object()))
def test_rule_reference_policy_uses_source_scope_and_step_kind(kind, source_scope):
    reference = LiteratureReference('test source', locator='test source')
    step = ProofStep('claim', (), kind, inference_rule=InferenceRule(
        name='test rule', literature_reference=reference,
    ))
    expected = reference if source_scope is None or kind is ProofRule.GIVEN else None
    assert projection.project_step_rule_reference(step, source_scope=source_scope) is expected


def test_missing_rule_reference_does_not_create_source():
    step = ProofStep('claim', (), ProofRule.GIVEN)
    assert projection.project_step_rule_reference(step) is None
    assert projection.project_step_rule_reference(step, source_scope=object()) is None
