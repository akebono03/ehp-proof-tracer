"""Synthetic renderer provenance controls; no mathematical claims certified here."""
from dataclasses import replace

import pytest

from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from phase165_r52_partial_proof import (
    ProofSearchStatus, make_partial_proof_result, normalize_proof_result,
)
from phase168_r3_3_proof_narrative_model import (
    NarrativeCitation, build_proof_narrative_model,
)
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep


@pytest.mark.parametrize('native', (False, True))
def test_typed_renderer_cites_direct_given_not_unique_indirect_ancestor(native, monkeypatch):
    import phase168_r3_27_typed_statement_projection as projection

    def zero(m, n):
        return TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(m, n))

    given = ProofStep(zero(3, 2), (), ProofRule.GIVEN)
    direct = ProofStep(zero(4, 2), (given,), ProofRule.INFERENCE,
                       inference_rule=InferenceRule('fixture direct'))
    indirect = ProofStep(zero(5, 3), (direct,), ProofRule.INFERENCE,
                         inference_rule=InferenceRule('fixture indirect'))
    root = ProofStep(zero(4, 3), (direct, indirect), ProofRule.INFERENCE,
                     inference_rule=InferenceRule('fixture root'))
    result = make_partial_proof_result(
        n=3, k=1, status=ProofSearchStatus.COMPLETE,
        proven_steps=(given, direct, indirect, root), conclusion=root.conclusion,
    )
    if native:
        result = normalize_proof_result(result)
    model = replace(
        build_proof_narrative_model(result),
        citations=(NarrativeCitation(1, LiteratureReference('fixture source'), (0,)),),
        step_citation_numbers=((1,), (), (), ()),
    )
    original = projection.typed_sentence

    def sentence(statement, step):
        if step is direct:
            return 'fixture-direct.'
        if step is indirect:
            return 'fixture-indirect.'
        return original(statement, step)

    monkeypatch.setattr(projection, 'typed_sentence', sentence)
    prose = render_model_backed_narrative_markdown(result, model)
    assert '[R1]より, fixture-direct.' in prose
    assert 'fixture-indirect.' in prose.splitlines()
    assert '[R1]より, fixture-indirect.' not in prose
    assert model.step_citation_numbers == ((1,), (), (), ())


def test_compact_reason_keeps_direct_eligibility_without_ancestor_fallback():
    from types import SimpleNamespace
    from phase169_r3k_narrative_projection import project_compact_reason_citation_numbers

    first = ProofStep('first', (), ProofRule.GIVEN)
    second = ProofStep('second', (), ProofRule.GIVEN)
    direct = ProofStep('direct', (first,), ProofRule.INFERENCE,
                       inference_rule=InferenceRule('fixture direct'))
    indirect = ProofStep('indirect', (direct,), ProofRule.INFERENCE,
                         inference_rule=InferenceRule('fixture indirect'))
    mixed = ProofStep('mixed', (second, direct), ProofRule.INFERENCE,
                      inference_rule=InferenceRule('fixture mixed'))
    model = SimpleNamespace(steps=(first, second, direct, indirect, mixed),
                            step_citation_numbers=((1,), (2,), (), (), ()),
                            citations=(NarrativeCitation(1, LiteratureReference('first'), (0,)),
                                       NarrativeCitation(2, LiteratureReference('second'), (1,))))
    assert project_compact_reason_citation_numbers(model, direct) == (1,)
    assert project_compact_reason_citation_numbers(model, indirect) == ()
    assert project_compact_reason_citation_numbers(model, mixed) == ()
    assert project_compact_reason_citation_numbers(model, replace(direct, premises=(replace(first),))) == ()
    assert project_compact_reason_citation_numbers(model, first) == ()
