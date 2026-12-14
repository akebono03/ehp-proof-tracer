"""Public hook and strict historical-stage contracts."""
import pytest

from phase176_r3r60r2_public_citation_premise_elision.apply import (
    ROOT, PINS, previous_source, updated_source, planned_changes, previous_stage,
)
from phase176_r3r60r2_public_citation_premise_elision.audit import observe


def test_exact_replacements_and_unknown_bytes(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_prior_stage_is_exact_and_restored(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_actual_public_elision():
    report = observe()
    assert report['gate'] == 'PASS_R3R60R2_PUBLIC_CITATION_PREMISE_ELISION_CONNECTED'
    assert (report['body_rows_before'], report['body_rows_after']) == (19, 18)
    assert (report['display_reference_count_before'], report['display_reference_count_after']) == (10, 9)
    assert report['citation_count'] == 10
    assert report['plan']['display_number_map'] == {**{i:i for i in range(1,9)},10:9}
    assert report['model_unchanged'] and report['partial_render_unchanged']
    assert report['retained_reference_blocks_unchanged_except_display_numbers']
    assert report['public_adapter_verified'] and report['root_display_count'] == 1
    assert report['references_without_explicit_body_use'] == []
