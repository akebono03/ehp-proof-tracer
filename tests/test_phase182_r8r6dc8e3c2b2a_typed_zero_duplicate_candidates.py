"""Typed candidate selection precedes prose ownership, without proof authority."""
from dataclasses import replace

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import NarrativeCitation, ProofNarrativeModel
from phase178_r12r2_zero_composition_elision.projection import project_zero_composition_elision
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep


def test_no_typed_duplicate_skips_all_prose_binding(monkeypatch):
    import phase168_r3_27_typed_statement_projection as typed
    import phase178_r12r1_suspension_composition_display.projection as notation
    import phase176_r3r10_right_zero_transport_isolated.rule as transport

    def unexpected(*args, **kwargs):
        raise AssertionError('prose binding before typed candidate')

    monkeypatch.setattr(typed, 'typed_sentence', unexpected)
    monkeypatch.setattr(typed, 'zero_generator_sentence', unexpected)
    monkeypatch.setattr(notation, 'unique_body_anchor', unexpected)
    source = ProofStep('source', (), ProofRule.GIVEN)
    a = ProofStep('a', (source,), ProofRule.INFERENCE,
                  inference_rule=InferenceRule(transport.RULE_NAME))
    b = ProofStep('b', (a,), ProofRule.INFERENCE,
                  inference_rule=InferenceRule(transport.RULE_NAME))
    root = ProofStep('root', (b,), ProofRule.INFERENCE)
    model = ProofNarrativeModel((source, a, b, root),
                                (NarrativeCitation(1, LiteratureReference(label='source'), (0,)),),
                                ((1,), (), (), ()), 3, ProofSearchStatus.COMPLETE)
    before = ['reference', '証明', 'old.', '', '□']
    lines = ['reference', '証明', 'new.', '', '□']
    # The rule name alone cannot produce a valid transport or a duplicate.
    assert project_zero_composition_elision(before, lines, model) == (lines, {})
    # Even two replayable transports without sibling duplicates require no prose binding.
    monkeypatch.setattr(transport, 'right_zero_transport_inputs', lambda goal, base: (base,))
    import phase177_r17r4r1_prop25_suspension_elision.projection as validation
    monkeypatch.setattr(validation, 'replayed', lambda step: True)
    assert project_zero_composition_elision(before, lines, model) == (lines, {})
    for invalid in (replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, open_goals=('pending',)),
                    replace(model, citations=())):
        assert project_zero_composition_elision(before, lines, invalid) == (lines, {})
