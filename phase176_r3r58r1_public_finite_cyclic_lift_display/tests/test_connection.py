"""Strict inverse checks and actual public Web integration."""
import pytest

from phase176_r3r58r1_public_finite_cyclic_lift_display.apply import (
    ROOT, PINS, previous_source, updated_source, planned_changes, r57_stage_changes,
)
from phase176_r3r58r1_public_finite_cyclic_lift_display.audit import observe


def test_exact_replacements_and_unknown_bytes(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_prior_stage_is_preserved(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_public_finite_cyclic_lift_on_verified_model():
    from phase176_r3r59r4_public_definitional_suspension_elision.apply import previous_stage
    with previous_stage():
        report = observe()
        assert report['gate'] == 'PASS_R3R58R1_PUBLIC_FINITE_CYCLIC_LIFT_DISPLAY_CONNECTED'
        assert report['body_rows_before'] == 18 and report['body_rows_after'] == 21
        assert report['root_display_count'] == 1
        assert report['references_without_explicit_body_use'] == []
        assert report['model_unchanged'] and report['partial_render_unchanged']
