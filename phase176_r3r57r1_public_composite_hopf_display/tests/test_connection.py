"""Verify all replacements against their exact previous stage."""
import pytest

from phase176_r3r57r1_public_composite_hopf_display.apply import (
    ROOT, PINS, LAYOUT, previous_source, updated_source, planned_changes,
)
from phase176_r3r56r3_public_cited_source_display import apply as r56


def test_exact_replacements_are_idempotent_and_reject_unknown_bytes(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_previous_public_source_connection_is_preserved(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)
