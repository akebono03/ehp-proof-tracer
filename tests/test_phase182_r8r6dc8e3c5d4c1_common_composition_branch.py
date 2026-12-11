"""Common branch evidence and distinct legacy/typed ownership contracts."""
from dataclasses import replace

from phase169_r10d2_general_family_definition.family_citation import cited_family_reference_sentence
from phase177_r17r6r1_suspension_composition_display import projection as legacy
from phase177_r17r6r1_suspension_composition_display.tests.test_display import branch_fixture
from phase178_r17r3_common_renderer import projection as common
from proof import ProofRule, ProofStep


def test_shared_composition_branch_evidence():
    model = branch_fixture(5)
    clause = cited_family_reference_sentence(model.steps[0].conclusion)
    lines = ['**[R1] source.**', clause, '証明']
    image = model.steps[5]
    quotient = ProofStep('fixture quotient', (image,), ProofRule.INFERENCE)
    root = ProofStep('fixture root', (quotient,), ProofRule.INFERENCE)
    model = replace(model, steps=model.steps + (quotient, root),
                    step_citation_numbers=model.step_citation_numbers + ((), ()), root_index=7)
    scope = frozenset(range(8))
    parents = tuple(tuple(next(i for i, s in enumerate(model.steps) if s is p)
                          for p in step.premises) for step in model.steps)
    context = scope, parents, 2
    branch, leaves, old = legacy.match_composition_branch(model, 5)
    expected = branch, leaves, old, [1]
    check = legacy.composition_branch_evidence
    assert check(lines, model, 5, frozenset(), context) == expected
    assert check(lines, model, 5, frozenset(), context, quotient_index=6) == expected
    for blocked in branch:
        assert check(lines, model, 5, {blocked}, context) is None
        assert check(lines, model, 5, {blocked}, context, quotient_index=6) is None
    for bad_lines in ([lines[0], '', lines[2]], [lines[0], lines[0], lines[2]]):
        assert check(bad_lines, model, 5, frozenset(), context) is None
        assert check(bad_lines, model, 5, frozenset(), context, quotient_index=6) is None
    # Extra consumer of the retained image is permitted only in the ordinary path.
    external = ProofStep('fixture external', (image,), ProofRule.INFERENCE)
    shared = replace(model, steps=model.steps + (external,),
                     step_citation_numbers=model.step_citation_numbers + ((),))
    shared_context = scope, parents + ((5,),), 2
    assert check(lines, shared, 5, frozenset(), shared_context) == expected
    assert check(lines, shared, 5, frozenset(), shared_context, quotient_index=6) is None
    # The common wrapper consumes the same evidence and retains the body.
    body = '$E(f)=g$.'
    assert common._composition_branch_evidence(lines, model, 5, frozenset(), context,
                                               embedded_body=body) == (branch, leaves, old, body, '[R1]より, ' + body)


def test_definition_only_is_not_legacy_quotient_evidence(monkeypatch):
    from types import SimpleNamespace

    model = SimpleNamespace(root_index=3, step_citation_numbers=((), (), (), ()))
    context = frozenset(range(4)), ((), (), (0, 1), (2,)), 0
    branch = frozenset({0, 1, 2})
    old = ('$E(f)=g$.', '$E(h)=j$.')
    calls = []

    def match(candidate, index, *, allow_definition_only=False):
        assert candidate is model and index == 2
        calls.append(allow_definition_only)
        return (branch, frozenset(), old) if allow_definition_only else None

    monkeypatch.setattr(legacy, 'match_composition_branch', match)
    check = legacy.composition_branch_evidence
    assert check(['証明'], model, 2, frozenset(), context) == (branch, frozenset(), old, [])
    assert check(['証明'], model, 2, frozenset(), context, quotient_index=3) is None
    assert calls == [True, False]
