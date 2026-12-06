"""Phase 181 R3: live canonical proof projection and negative controls."""
from dataclasses import FrozenInstanceError, replace
from unittest.mock import patch

import pytest

import phase165_r52_r3_web_adapter as adapter
import phase168_r3_41p13_trust_boundary as boundary
from phase165_r52_partial_proof import PartialProofResult, ProofResult, ProofSearchStatus
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from web_completed_group_catalog import completed_groups
from web_group_proof import build_standard_web_group_proof_view
from web_prior_group_proof_links import PriorGroupProofLink, project_prior_group_proof_links


# R1 measured associations: origin n,k; citation; step index; destination n,k.
EXPECTED = {
    (3, 2, 1, 0, 2, 2),
    (3, 3, 7, 24, 2, 2),
    (3, 3, 8, 26, 3, 2),
    (4, 3, 2, 1, 3, 3),
    (5, 3, 5, 9, 3, 3),
    (3, 4, 1, 0, 2, 4),
    (4, 4, 2, 1, 3, 4),
    (5, 4, 1, 0, 4, 4),
    (5, 4, 6, 9, 4, 3),
    (3, 5, 1, 0, 2, 5),
    (3, 5, 4, 10, 5, 3),
    (3, 5, 5, 11, 2, 4),
    (4, 5, 2, 1, 3, 5),
    (5, 5, 1, 0, 4, 5),
    (5, 5, 7, 29, 4, 4),
    (6, 5, 1, 0, 5, 5),
    (2, 6, 1, 0, 3, 5),
    (3, 6, 2, 2, 2, 5),
    (3, 6, 5, 15, 2, 6),
    (4, 6, 2, 1, 3, 6),
    (5, 6, 1, 0, 4, 6),
    (6, 6, 1, 0, 5, 6),
    (7, 6, 1, 0, 6, 6),
    (8, 6, 1, 0, 7, 6),
    (2, 7, 1, 0, 3, 6),
    (3, 7, 1, 0, 5, 5),
    (3, 7, 2, 2, 2, 6),
    (3, 7, 5, 16, 2, 7),
    (4, 7, 3, 4, 3, 7),
    (5, 7, 1, 0, 4, 7),
    (5, 7, 4, 7, 4, 6),
    (6, 7, 1, 0, 5, 7),
    (7, 7, 1, 0, 6, 7),
    (8, 7, 2, 1, 7, 7),
    (9, 7, 4, 7, 7, 7),
}


@pytest.fixture(scope="module")
def measured():
    real_verify = boundary.verify_proof_tree_for_narrative
    real_adapter = adapter.build_partial_web_group_proof_view
    records = {}
    for entry in completed_groups():
        verified = []
        rendered = []

        def verify(result, bridge, **kwargs):
            counts = real_verify(result, bridge, **kwargs)
            verified.append((result, bridge))
            return counts

        def render(result, **kwargs):
            view = real_adapter(result, **kwargs)
            rendered.append((result, kwargs["narrative_model"], view))
            return view

        with patch.object(boundary, "verify_proof_tree_for_narrative", verify), \
             patch.object(adapter, "build_partial_web_group_proof_view", render):
            view = build_standard_web_group_proof_view(n=entry.n, k=entry.k)
        assert len(verified) == len(rendered) == 1
        result, bridge = verified[0]
        supplied, model, supplied_view = rendered[0]
        assert result is supplied and view is supplied_view
        assert isinstance(result, ProofResult)
        assert model.steps[model.root_index] is result.roots[0]
        assert all(a is b for a, b in zip(model.steps, result.recorded_steps))
        assert result.status is ProofSearchStatus.COMPLETE and not result.open_goals
        assert not view.partial_result and view.key == "generic-complete-proof"
        expected = exact_prior_database_result(entry.n, entry.k)
        assert type(expected) is type(result.conclusion) and expected == result.conclusion
        legacy = PartialProofResult(
            target=result.search_request, status=result.status,
            structure_status=result.structure_status, references=result.references,
            proven_steps=result.recorded_steps, open_goals=result.open_goals,
            diagnostics=result.diagnostics, conclusion=result.conclusions[0],
            abstract_structure=result.abstract_structure,
        )
        legacy_model = build_linked_proof_narrative_model(legacy, bridge)
        assert legacy_model == model
        legacy_links = project_prior_group_proof_links(legacy, legacy_model, screened_bridge=bridge)
        legacy_view = real_adapter(legacy, narrative_model=legacy_model, prior_group_links=legacy_links)
        assert legacy_view == view and legacy_view.prior_group_links == view.prior_group_links
        records[(entry.n, entry.k)] = (result, model, bridge, view)
    return records


def test_all_33_verified_models_match_r1_associations(measured):
    actual = set()
    total = 0
    for (n, k), (result, model, bridge, view) in measured.items():
        steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
        links = project_prior_group_proof_links(result, model, screened_bridge=bridge)
        assert isinstance(links, tuple)
        total += len(links)
        for link in links:
            actual.add((n, k, link.citation_number, link.step_index, link.n, link.k))
            destination = measured[(link.n, link.k)][0].conclusion
            source = steps[link.step_index].conclusion
            assert type(source) is type(destination) and source == destination
        assert model.steps is steps and model.citations is citations
        assert model.step_citation_numbers is numbers
        assert view.rendered_lines
    assert len(measured) == 33
    assert sum(len(record[1].steps) for record in measured.values()) == 553
    assert sum(len(record[1].citations) for record in measured.values()) == 161
    assert total == len(actual) == 35
    assert actual == EXPECTED
    assert len({row[-2:] for row in actual}) == 24


def test_representative_link_and_no_destination_search(measured, monkeypatch):
    import phase165_r55_nk_only_goal as search
    result, model, bridge, _ = measured[(9, 7)]

    def forbidden(*args, **kwargs):
        pytest.fail("link projection must not run proof search")

    monkeypatch.setattr(search, "search_group_from_registered_goal", forbidden)
    links = project_prior_group_proof_links(result, model, screened_bridge=bridge)
    assert links == (PriorGroupProofLink(4, 7, 7, 7),)
    with pytest.raises(FrozenInstanceError):
        links[0].n = 100


def test_partial_and_unmatched_model_fail_closed(measured):
    result, model, bridge, _ = measured[(9, 7)]
    assert project_prior_group_proof_links(result, replace(model, status=ProofSearchStatus.PARTIAL), screened_bridge=bridge) == ()
    assert project_prior_group_proof_links(result, replace(model, root_index=None), screened_bridge=bridge) == ()
    assert project_prior_group_proof_links(result, measured[(8, 7)][1], screened_bridge=bridge) == ()
    copies = tuple(replace(step) for step in model.steps)
    assert project_prior_group_proof_links(result, replace(model, steps=copies), screened_bridge=bridge) == ()


def test_citation_ownership_and_reference_mismatch_fail_closed(measured):
    result, model, bridge, _ = measured[(9, 7)]
    citation = model.citations[3]
    wrong_ref = replace(citation, reference=model.citations[0].reference)
    wrong_index = replace(citation, step_indices=(model.root_index,))
    for changed in (wrong_ref, wrong_index, replace(citation, step_indices=(7, 7))):
        citations = model.citations[:3] + (changed,) + model.citations[4:]
        assert project_prior_group_proof_links(result, replace(model, citations=citations), screened_bridge=bridge) == ()
    numbers = list(model.step_citation_numbers)
    numbers[7] = ()
    assert project_prior_group_proof_links(result, replace(model, step_citation_numbers=tuple(numbers)), screened_bridge=bridge) == ()


def test_unmeasured_citations_and_ordinary_literature_are_not_links(measured):
    result, model, bridge, _ = measured[(8, 7)]
    links = project_prior_group_proof_links(result, model, screened_bridge=bridge)
    assert links == (PriorGroupProofLink(2, 1, 7, 7),)
    assert all((link.n, link.k) != (15, 0) for link in links)
    result, model, bridge, _ = measured[(2, 1)]
    assert project_prior_group_proof_links(result, model, screened_bridge=bridge) == ()


def test_db_step_must_be_revalidated(measured, monkeypatch):
    import web_prior_group_proof_links as projection
    result, model, bridge, _ = measured[(9, 7)]
    monkeypatch.setattr(projection, "verified_db_step", lambda *args, **kwargs: False)
    assert projection.project_prior_group_proof_links(result, model, screened_bridge=bridge) == ()
