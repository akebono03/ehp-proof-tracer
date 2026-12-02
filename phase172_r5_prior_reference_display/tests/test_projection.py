"""Check the current public model and display-only prior DB headings."""
from __future__ import annotations

from dataclasses import replace
from unittest.mock import patch

import pytest

from homotopy_groups import (
    DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup,
    TodaPrimaryGroupZeroStatement,
)
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase169_r10e4_ordered_db_prior.db_prior import DB_LOCATOR_PREFIX, group_coordinates
from phase172_r5_prior_reference_display import projection
from phase172_r5_prior_reference_display.projection import display_prior_reference_locator
from proof import LiteratureReference
from toda_human_readable_renderer import render_toda_public_group_relation_latex


@pytest.fixture(scope="module")
def verified_pi63():
    import phase165_r52_r3_web_adapter as adapter
    import phase168_r3_41p13_trust_boundary as trust
    from web_group_proof import build_standard_web_group_proof_view

    captures, checks = [], []
    real_web = adapter.build_partial_web_group_proof_view
    verify = trust.verify_proof_tree_for_narrative

    def record_web(result, **kwargs):
        view = real_web(result, **kwargs)
        captures.append((result, kwargs.get('narrative_model'), view))
        return view

    def record_trust(result, bridge, **kwargs):
        value = verify(result, bridge, **kwargs)
        checks.append(result)
        return value

    with patch.object(adapter, 'build_partial_web_group_proof_view', record_web), \
            patch.object(trust, 'verify_proof_tree_for_narrative', record_trust):
        view = build_standard_web_group_proof_view(
            n=3, k=3, max_depth=2, mode='narrative', citation_source='model',
        )
    assert view.key == 'generic-complete-proof'
    assert len(captures) == len(checks) == 1
    result, model, _ = captures[0]
    assert result.status is ProofSearchStatus.COMPLETE and not result.open_goals
    assert len(model.steps) == len(result.proven_steps) == len(checks[0].proven_steps) == 60
    assert len(model.citations) == 11
    assert all(a is b for a, b in zip(result.proven_steps, checks[0].proven_steps))
    return result, model


def prior_citations(model):
    return tuple(c for c in model.citations
                 if (c.reference.locator or c.reference.label).startswith(DB_LOCATOR_PREFIX))


@pytest.fixture
def prior(verified_pi63):
    _, model = verified_pi63
    citation, = [c for c in prior_citations(model)
                 if group_coordinates(model.steps[c.step_indices[0]].conclusion) == (5, 2)]
    return model, citation


def test_verified_prior_headings_identify_typed_groups_and_metadata(verified_pi63):
    result, model = verified_pi63
    citations = prior_citations(model)
    assert citations
    for citation in citations:
        step = model.steps[citation.step_indices[0]]
        n, k = group_coordinates(step.conclusion)
        latex = render_toda_public_group_relation_latex(step.conclusion)
        assert latex
        assert display_prior_reference_locator(citation, model) == f"先行DB ${latex}$, (k={k})"
        assert step.inference_rule.literature_reference.locator == citation.reference.locator
        if (n, k) == (5, 2):
            assert display_prior_reference_locator(citation, model) == (
                r"先行DB $\pi_{7}^{5} = \mathbb{Z}/2\{\eta_{5}^{2}\}$, (k=2)"
            )
            assert 'Proposition 5.3' in citation.reference.locator
    assert any(group_coordinates(model.steps[c.step_indices[0]].conclusion) == (5, 2)
               for c in citations)
    assert result.proven_steps == model.steps


def test_public_reference_headings_change_without_rewriting_source(verified_pi63):
    result, model = verified_pi63
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    with patch.object(projection, 'display_prior_reference_locator', return_value=None):
        before = render_model_backed_narrative_markdown(result, model)
    after = render_model_backed_narrative_markdown(result, model)
    reference, body = before.split('\n証明\n', 1)
    reference_after, body_after = after.split('\n証明\n', 1)
    assert body_after == body
    assert '[R9], [R10]より, ' + r'$\Delta: \pi_{5}^{5}\to \pi_{3}^{2}$ は単射.' in body
    assert body.rstrip().endswith('□')
    expected = reference
    for citation in prior_citations(model):
        locator = citation.reference.locator or citation.reference.label
        old = f'**[R{citation.number}] {locator}.**'
        new = f'**[R{citation.number}] {display_prior_reference_locator(citation, model)}.**'
        assert expected.count(old) == 1
        expected = expected.replace(old, new, 1)
    assert expected == reference_after
    assert 'DB prior: sphere.csv' not in reference_after
    assert (model.steps, model.citations, model.step_citation_numbers) == (steps, citations, numbers)
    assert all(a is b for a, b in zip(steps, model.steps))
    assert all(a is b for a, b in zip(citations, model.citations))


def test_unrelated_literature_reference_keeps_original_locator(verified_pi63):
    _, model = verified_pi63
    unrelated = [c for c in model.citations if c not in prior_citations(model)]
    assert unrelated
    for citation in unrelated:
        assert display_prior_reference_locator(citation, model) is None


def test_forged_prior_marker_is_not_presented_as_database(prior):
    model, citation = prior
    index = citation.step_indices[0]
    changed_steps = list(model.steps)
    changed_steps[index] = replace(changed_steps[index], note='unverified')
    altered = replace(model, steps=tuple(changed_steps))
    assert display_prior_reference_locator(citation, altered) is None


def test_mismatched_coordinates_or_locator_fail_closed(prior):
    model, citation = prior
    forged = replace(citation, reference=LiteratureReference(
        label='DB prior: sphere.csv (n=8, k=2)',
        locator='DB prior: sphere.csv (n=8, k=2)',
    ))
    assert display_prior_reference_locator(forged, model) is None
    for changed in (replace(citation, step_indices=()),
                    replace(citation, assertion_ids=('invented',)),
                    replace(citation, reference_ids=('invented',)),
                    replace(citation, statement_bodies=('invented',))):
        assert display_prior_reference_locator(changed, model) is None


def test_missing_reference_ownership_and_incomplete_model_fail_closed(prior):
    model, citation = prior
    index = citation.step_indices[0]
    numbers = list(model.step_citation_numbers)
    numbers[index] = ()
    for altered in (replace(model, step_citation_numbers=tuple(numbers)),
                    replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, open_goals=(model.target,))):
        assert display_prior_reference_locator(citation, altered) is None


def test_no_prior_without_real_step_or_root(prior):
    model, citation = prior
    for altered in (replace(model, root_index=None), replace(model, steps=()),
                    replace(model, root_index=len(model.steps))):
        assert display_prior_reference_locator(citation, altered) is None


@pytest.mark.parametrize('kind', ['zero', 'finite', 'free', 'direct_sum', 'unsupported'])
def test_typed_group_shapes_without_database_lookup(prior, kind):
    # Synthetic connected display model only; the real trust gate is exercised
    # in verified_pi63. These substitutions are not admitted mathematical facts.
    model, citation = prior
    original = model.steps[citation.step_indices[0]]
    relation = original.conclusion
    generator = relation.rhs.generator
    generator_latex = r'\eta_{5}^{2}'
    finite = FiniteCyclicGroup(2, generator)
    free = FreeCyclicGroup(generator)
    if kind == 'zero':
        statement = TodaPrimaryGroupZeroStatement(relation.lhs)
        rhs = '0'
    elif kind == 'finite':
        statement = replace(relation, rhs=finite)
        rhs = r'\mathbb{Z}/2\{' + generator_latex + r'\}'
    elif kind == 'free':
        statement = replace(relation, rhs=free)
        rhs = r'\mathbb{Z}\{' + generator_latex + r'\}'
    elif kind == 'direct_sum':
        statement = replace(relation, rhs=DirectSumGroup((free, finite)))
        rhs = (r'\mathbb{Z}\{' + generator_latex + r'\} \oplus '
               + r'\mathbb{Z}/2\{' + generator_latex + r'\}')
    else:
        statement = replace(relation, rhs=object())
        rhs = None
    leaf = replace(original, conclusion=statement)
    root = replace(model.steps[model.root_index], premises=(leaf,))
    cited = replace(citation, step_indices=(0,))
    synthetic = replace(model, steps=(leaf, root), root_index=1,
                        citations=(cited,), step_citation_numbers=((cited.number,), ()))
    with patch('phase169_r10e4_ordered_db_prior.db_prior.exact_prior_database_result',
               side_effect=AssertionError('display must not query DB')):
        actual = display_prior_reference_locator(cited, synthetic)
    if rhs is None:
        assert actual is None
    else:
        assert actual == r'先行DB $\pi_{7}^{5} = ' + rhs + '$, (k=2)'
