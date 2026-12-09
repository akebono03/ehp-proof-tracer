"""Early typed zero-transport suppression, independent of the historical API."""
from dataclasses import replace

import pytest

from expression import Composition, GeneratorSymbol, HomotopyElement, Zero
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
from phase165_r14_r6_generic_iso import GeneratorImage
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import NarrativeCitation, ProofNarrativeModel
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase175_r3r9_lemma57_explicit_public.rule import lemma57_explicit_zero_rule
from phase175_r3r9_lemma57_explicit_public.source import (
    ASSERTION_ID, REFERENCE_ID, PARTICULAR_CLAUSE, TodaLemma57ExplicitNuPrimeZero,
)
from phase176_r3r10_right_zero_transport_isolated.rule import right_zero_transport_rule
from phase178_r12r2_zero_composition_elision import projection
from proof import (
    ProofRule, ProofStep, LiteratureReference, find_inference_matches_for_rule,
    apply_inference_match,
)


@pytest.fixture
def fixture():
    prior = exact_prior_database_result(2, 4)
    assert prior is not None
    a, b = prior.rhs.generator.left, prior.rhs.generator.right
    c = HomotopyElement('η₆', 6, source=7, target=6, generator=GeneratorSymbol('η', 6))
    d = HomotopyElement('η₇', 7, source=8, target=7, generator=GeneratorSymbol('η', 7))

    def image(degree, expression):
        return GeneratorImage(TodaSuspensionMap(TodaPrimaryGroup(degree, 2),
                                               TodaPrimaryGroup(degree + 1, 3)), expression, Zero())

    def prove(rule, premise):
        match, = find_inference_matches_for_rule(rule, (premise,))
        return apply_inference_match(match)

    leaf = ProofStep(TodaLemma57ExplicitNuPrimeZero(), (), ProofRule.GIVEN)
    base_value = image(6, Composition(a, b))
    base = prove(lemma57_explicit_zero_rule(base_value), leaf)
    x = image(7, Composition(a, Composition(b, c)))
    y = image(7, Composition(Composition(a, b), c))
    z = image(8, Composition(a, Composition(b, Composition(c, d))))
    first = prove(right_zero_transport_rule(x, base_value), base)
    duplicate = prove(right_zero_transport_rule(y, base_value), base)
    child = prove(right_zero_transport_rule(z, y), duplicate)
    # The root is a synthetic display fixture, not an asserted theorem.
    root = ProofStep('fixture root', (first, child), ProofRule.INFERENCE)
    steps = (leaf, base, first, duplicate, child, root)
    cite = NarrativeCitation(1, LiteratureReference(label='fixture', locator='Lemma 5.7'),
                             (0,), (ASSERTION_ID,), (REFERENCE_ID,))
    model = ProofNarrativeModel(steps, (cite,), ((1,), (), (), (), (), ()),
                                5, ProofSearchStatus.COMPLETE)
    lines = ['使用する結果', '', '**[R1] Lemma 5.7.**', '',
             '$' + PARTICULAR_CLAUSE + '$.', '', '証明', '']
    return model, lines


def plan(model, lines, *, order=None, suppressed=frozenset(), protected=frozenset()):
    order = tuple(range(len(model.steps))) if order is None else order
    evidence = {i: ((), ()) for i in order}
    return projection.project_typed_zero_elision_indices(
        lines, model, order, suppressed=suppressed, protected=protected,
        specialization_evidence=evidence,
    )


def test_independent_plan_keeps_all_proof_steps(fixture, monkeypatch):
    model, lines = fixture
    original = tuple(lines)
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers

    def forbidden(*args, **kwargs):
        raise AssertionError('the historical paragraph projector was called')

    monkeypatch.setattr(projection, 'project_zero_composition_elision', forbidden)
    assert plan(model, lines) == frozenset({1, 3})
    assert tuple(lines) == original
    assert model.steps is steps and model.citations is citations and model.step_citation_numbers is numbers


@pytest.mark.parametrize('index', (1, 2, 3, 4))
def test_existing_display_plans_are_protected(fixture, index):
    model, lines = fixture
    assert not plan(model, lines, suppressed={index})
    assert not plan(model, lines, protected={index})
    assert not plan(model, lines, order=tuple(i for i in range(6) if i != index))


def test_invalid_or_ambiguous_graph_and_order_fail_closed(fixture):
    model, lines = fixture
    for invalid in (
        replace(model, status=ProofSearchStatus.PARTIAL),
        replace(model, open_goals=('pending',)),
        replace(model, root_index=None),
        replace(model, root_index=99),
        replace(model, citations=()),
        replace(model, step_citation_numbers=model.step_citation_numbers[:-1]),
        replace(model, steps=model.steps[:-1] + (replace(model.steps[-1], premises=(replace(model.steps[2]), model.steps[4])),)),
    ):
        assert not plan(invalid, lines)
    assert not plan(model, lines, order=(0, 1, 3, 2, 4, 5))
    assert not plan(model, lines, order=(0, 1, 2, 3, 3, 4, 5))
    # Two actual siblings qualifying as retained representatives are ambiguous.
    leaf, base, first, duplicate, child, root = model.steps
    extra = replace(first)
    revised_root = replace(root, premises=(first, extra, child))
    ambiguous = replace(model, steps=(leaf, base, first, extra, duplicate, child, revised_root),
                        root_index=6, step_citation_numbers=((1,), (), (), (), (), (), ()))
    assert not plan(ambiguous, lines)


@pytest.mark.parametrize('index', (2, 3, 4))
def test_consumers_outside_root_scope_veto_transport_elision(fixture, index):
    model, lines = fixture
    extra = ProofStep('outside consumer', (model.steps[index],), ProofRule.INFERENCE)
    shared = replace(model, steps=model.steps + (extra,),
                     step_citation_numbers=model.step_citation_numbers + ((),))
    assert not plan(shared, lines, order=tuple(range(6)))


def test_reference_coverage_and_exclusive_base(fixture):
    model, lines = fixture
    # In the canonical renderer the existing source projection inserts the
    # registered clause into this exact header even when it has no raw body.
    pending_reference = [line for line in lines if line != '$' + PARTICULAR_CLAUSE + '$.']
    assert plan(model, pending_reference) == frozenset({1, 3})
    assert not plan(model, [line for line in lines if not line.startswith('**[R1] ')])
    bad_cite = replace(model.citations[0], reference_ids=('unrelated reference',))
    bad = replace(model, citations=(bad_cite,))
    assert 1 not in plan(bad, pending_reference)
    extra = ProofStep('outside base consumer', (model.steps[1],), ProofRule.INFERENCE)
    shared = replace(model, steps=model.steps + (extra,),
                     step_citation_numbers=model.step_citation_numbers + ((),))
    assert plan(shared, lines, order=tuple(range(6))) == frozenset({3})


def test_canonical_web_route_uses_independent_early_plan(monkeypatch):
    from web_group_proof import build_standard_web_group_proof_view
    original = projection.project_typed_zero_elision_indices
    seen = []

    def observed(*args, **kwargs):
        hidden = original(*args, **kwargs)
        seen.append(hidden)
        return hidden

    def forbidden(*args, **kwargs):
        raise AssertionError('historical paragraph projector is still in production')

    monkeypatch.setattr(projection, 'project_typed_zero_elision_indices', observed)
    monkeypatch.setattr(projection, 'project_zero_composition_elision', forbidden)
    view = build_standard_web_group_proof_view(n=3, k=6, require_catalog_match=True)
    assert view.key == 'generic-complete-proof'
    assert seen == [frozenset({7, 16})]
    assert view.rendered_lines
