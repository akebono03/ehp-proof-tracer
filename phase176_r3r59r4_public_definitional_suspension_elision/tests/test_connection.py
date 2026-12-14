"""Verify exact prior stage, new public hook and restored historical context."""
import pytest

from phase176_r3r59r4_public_definitional_suspension_elision.apply import (
    ROOT, PINS, previous_source, updated_source, planned_changes, previous_stage,
)
from phase176_r3r59r4_public_definitional_suspension_elision.audit import observe


def test_exact_replacements_and_unknown_bytes(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_prior_stage_is_exact_and_restored(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_actual_public_elision():
    from phase176_r3r60r2_public_citation_premise_elision.apply import previous_stage as r60_stage
    with r60_stage():
        report = observe()
        assert report['gate'] == 'PASS_R3R59R4_PUBLIC_DEFINITIONAL_SUSPENSION_ELISION_CONNECTED'
        assert report['body_rows_before'] == 21 and report['body_rows_after'] == 19
        assert report['model_unchanged'] and report['partial_render_unchanged']
        assert report['root_display_count'] == 1
        assert report['references_without_explicit_body_use'] == []
