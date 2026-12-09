"""Exact graph dependencies used by zero-image presentation, not proof authority."""
from dataclasses import replace

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import NarrativeCitation, ProofNarrativeModel
from phase178_r17r3_common_renderer.projection import graph_context
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep


def test_common_elision_dependencies_keep_given_ancestry_and_all_consumers():
    rule = InferenceRule('synthetic display test')
    a = ProofStep('a', (), ProofRule.GIVEN)
    b = ProofStep('b', (), ProofRule.GIVEN)
    middle = ProofStep('middle', (a,), ProofRule.INFERENCE, inference_rule=rule)
    root = ProofStep('root', (middle, b), ProofRule.INFERENCE, inference_rule=rule)
    extra = ProofStep('outside root', (middle,), ProofRule.INFERENCE, inference_rule=rule)
    model = ProofNarrativeModel(
        (a, b, middle, root, extra),
        tuple(NarrativeCitation(i, LiteratureReference(label=str(i)), (j,))
              for i, j in ((1, 1), (2, 0), (3, 2))),
        ((2,), (1,), (3,), (), ()), 3, ProofSearchStatus.COMPLETE,
    )
    lines = ['使用する結果', '', '証明', '□']
    scope, parents, boundary, users, citations, refs = graph_context(lines, model, with_dependencies=True)
    assert graph_context(lines, model) == (scope, parents, boundary)
    assert scope == frozenset({0, 1, 2, 3}) and boundary == 2
    assert parents == ((), (), (0,), (2, 1), (2,))
    assert users == {0: {2}, 1: {3}, 2: {3, 4}, 3: set(), 4: set()}
    assert citations == {c.number: c for c in model.citations}
    assert refs == ((2,), (1,), (2,), (1, 2), (2,))
    # A citation owned by an inference must not be treated as a GIVEN ancestor.
    assert 3 not in refs[2] and 3 not in refs[3]
    # Missing or duplicate citation numbers fail closed in the dependency path.
    for invalid in (replace(model, citations=model.citations[:-1]),
                    replace(model, citations=model.citations + (model.citations[0],))):
        assert graph_context(lines, invalid, with_dependencies=True) is None
        assert graph_context(lines, invalid) == (scope, parents, boundary)
    assert graph_context(lines + ['証明'], model, with_dependencies=True) is None
    for invalid in (replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, open_goals=('pending',)),
                    replace(model, root_index=None, root_indices=(3, 4)),
                    replace(model, steps=(a, b, replace(middle), root, extra)),
                    replace(model, steps=(a, b, middle, root, a)),
                    replace(model, steps=(middle, a, b, root, extra))):
        assert graph_context(lines, invalid, with_dependencies=True) is None
