"""Presentation helper guards; the public proof is checked by audit.py."""
from types import SimpleNamespace

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import ProofNarrativeModel
from phase176_r3r56_cited_source_display_isolated.projection import (
    insert_reference_clause, matches_registered_id, project_cited_sources,
    tag_exact_sentence,
)


def test_exact_and_shared_ids_only():
    assert matches_registered_id('toda:example', 'toda:example')
    assert matches_registered_id('shared:21:toda:example', 'toda:example')
    assert not matches_registered_id('other:21:toda:example', 'toda:example')
    assert not matches_registered_id('shared:x:toda:example', 'toda:example')
    assert not matches_registered_id('shared:21:toda:example:other', 'toda:example')


def test_reference_insert_preserves_other_clause_and_is_idempotent():
    cite = SimpleNamespace(number=2, reference=SimpleNamespace(locator='Lemma 5.7'))
    lines = ['使用する結果', '', '**[R2] Lemma 5.7.**', '', '$b=c$.', '',
             '**[R3] Other.**', '', '証明', '', '$b=c$.', '□']
    insert_reference_clause(lines, cite, '$a=0$.')
    assert lines == ['使用する結果', '', '**[R2] Lemma 5.7.**', '', '$b=c$.', '',
                     '$a=0$.', '', '**[R3] Other.**', '', '証明', '', '$b=c$.', '□']
    before = list(lines)
    insert_reference_clause(lines, cite, '$a=0$.')
    assert lines == before


def test_reference_missing_or_ambiguous_header_is_unchanged():
    cite = SimpleNamespace(number=2, reference=SimpleNamespace(locator='Lemma 5.7'))
    for lines in (['証明', '□'], ['**[R2] Lemma 5.7.**', '**[R2] Lemma 5.7.**', '証明']):
        before = list(lines)
        insert_reference_clause(lines, cite, '$a=0$.')
        assert lines == before


def test_body_tag_does_not_change_reference_or_ambiguous_body():
    lines = ['$a=b$.', '証明', '$a=b$.', '□']
    tag_exact_sentence(lines, '$a=b$.', '[R2]より, $a=b$.')
    assert lines == ['$a=b$.', '証明', '[R2]より, $a=b$.', '□']
    lines = ['証明', '$a=b$.', '$a=b$.']
    before = list(lines)
    tag_exact_sentence(lines, '$a=b$.', '[R2]より, $a=b$.')
    assert lines == before


def test_partial_and_unrooted_model_remain_unchanged():
    markdown = '使用する結果\n\n証明\n\n$a=b$.\n'
    for status in (ProofSearchStatus.COMPLETE, ProofSearchStatus.PARTIAL):
        model = ProofNarrativeModel((), (), (), None, status=status)
        assert project_cited_sources(markdown, model) == markdown


def test_source_emission_helpers_are_owner_bound():
    from phase176_r3r56_cited_source_display_isolated import projection

    citation = SimpleNamespace(number=2, reference=SimpleNamespace(locator='Lemma 5.7'))
    other = SimpleNamespace(number=2, reference=SimpleNamespace(locator='Lemma 5.7'))
    edits = ((citation, '$a=0$.'), (citation, '$a=0$.'))
    assert projection.source_reference_clauses(citation, 'Lemma 5.7', ['$b=c$.'], edits) == ('$a=0$.',)
    assert projection.source_reference_clauses(other, 'Lemma 5.7', [], edits) == ()
    assert projection.source_reference_clauses(citation, 'Other', [], edits) == ()
    assert projection.source_reference_clauses(citation, 'Lemma 5.7', ['$a=0$.'], edits) == ()
    body = {3: ('$a=0$.', '[R2]より, $a=0$.')}
    assert projection.project_source_bound_sentence(3, '$a=0$.', body) == '[R2]より, $a=0$.'
    assert projection.project_source_bound_sentence(2, '$a=0$.', body) == '$a=0$.'
    assert projection.project_source_bound_sentence(3, '$b=0$.', body) == '$b=0$.'


def test_source_emission_on_actual_verified_model():
    from dataclasses import replace
    from unittest.mock import patch
    import phase168_r3_5_model_renderer as renderer
    from phase176_r3r56_cited_source_display_isolated import projection
    from web_group_proof import build_standard_web_group_proof_view

    original = renderer.render_model_backed_narrative_markdown
    captured = []

    def record(result, model):
        markdown = original(result, model)
        captured.append((result, model, markdown))
        return markdown

    def forbidden(*args, **kwargs):
        raise AssertionError('Historical source projection reached production')

    with patch.object(renderer, 'render_model_backed_narrative_markdown', record), patch.object(
            projection, 'project_cited_sources', forbidden):
        view = build_standard_web_group_proof_view(n=3, k=5, require_catalog_match=True)
    assert view.key == 'generic-complete-proof' and len(captured) == 1
    result, model, markdown = captured[0]
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    references, body = projection.plan_source_citation_emissions(model)
    assert references or body
    assert all(any(owner is citation for citation in model.citations) for owner, _ in references)
    assert all(type(i) is int and 0 <= i < len(model.steps) and old != new
               for i, (old, new) in body.items())
    with patch.object(projection, 'project_cited_sources', forbidden):
        assert original(result, model) == markdown
        with patch.object(projection, 'plan_source_citation_emissions', return_value=((), {})):
            assert original(result, model) != markdown
    assert model.steps is steps and model.citations is citations and model.step_citation_numbers is numbers
    assert projection.plan_source_citation_emissions(replace(model, status=ProofSearchStatus.PARTIAL)) == ((), {})
    assert projection.plan_source_citation_emissions(replace(model, root_index=None)) == ((), {})
    missing = replace(model, citations=tuple(replace(c, assertion_ids=()) for c in citations))
    missing_references, missing_body = projection.plan_source_citation_emissions(missing)
    assert missing_body == {}
    # The old source/Hopf path allowed the exact attached Proposition 2.2
    # source rule as evidence; this is now part of the common plan.
    assert all(owner.reference.locator == 'Proposition 2.2'
               for owner, _ in missing_references)
    duplicate = replace(model, citations=citations + (citations[0],))
    assert projection.plan_source_citation_emissions(duplicate) == ((), {})
