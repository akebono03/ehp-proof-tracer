"""Exercise actual split owners and historical Markdown projectors."""
from unittest.mock import patch

import pytest

import phase183_r5b4d5_owned_markdown as owned
from phase178_r17r3_common_renderer.projection import ExpandedEmissionOwner, group_emission_owners


@pytest.fixture(scope="module")
def live_case():
    from web_app import create_app
    from phase176_r3r54_narrative_audit.audit import snapshot

    original = owned.project_markdown_with_owners
    seen = []

    def capture(lines, model, owners, markdown):
        saved, before, proof = dict(owners), tuple(lines), snapshot(model)
        result = original(lines, model, owners, markdown)
        assert owners == saved and tuple(lines) == before and snapshot(model) == proof
        seen.append((lines, model, owners, markdown, result))
        return result

    app = create_app()
    app.config.update(TESTING=True)
    with patch.object(owned, "project_markdown_with_owners", capture):
        assert app.test_client().get("/?n=3&k=5").status_code == 200
    case, = seen
    return case


def test_actual_four_stage_transfer_and_expanded_lift(live_case):
    lines, model, original, markdown, (rows, owners, ledger) = live_case
    assert owners is not None and len(ledger) == 4
    assert set(owners) == (set(original) - {14, 2}) | {9, 60}
    assert tuple(r.suppressed_keys for r in ledger) == ((), (), (14,), (2,))
    assert tuple(r.introduced_keys for r in ledger) == ((), (9, 60), (), ())
    groups = group_emission_owners(owners, rows)
    assert len(owners) == 22 and len(groups) == 15
    assert groups[56][1] == (15,16,17,20,21,22,23,24,25)
    assert groups[62][1] == (9,) and groups[64][1] == groups[66][1] == (60,)
    assert isinstance(owners[60], ExpandedEmissionOwner)
    assert owners[60].rows == ((64, rows[64]), (66, rows[66]))
    assert ledger[-1].reference_map == tuple((n,n) for n in range(1,9)) + ((10,9),)
    legacy, missing, empty = owned.project_markdown_with_owners(lines, model, None, markdown)
    assert legacy == rows and missing is None and empty == ()


@pytest.mark.parametrize("defect", ["missing", "swapped", "invented_owner"])
def test_wrong_ownership_has_atomic_legacy_fallback(live_case, defect):
    lines, model, original, markdown, (expected, _, _) = live_case
    owners = dict(original)
    if defect == "missing":
        del owners[15]
    elif defect == "swapped":
        owners[15], owners[16] = owners[16], owners[15]
    else:
        groups = group_emission_owners(owners, lines)
        position = owners[25][0] + 2
        assert lines[position].strip() and position not in groups
        owners[9] = (position, lines[position])
    saved, before = dict(owners), tuple(lines)
    rows, updated, ledger = owned.project_markdown_with_owners(lines, model, owners, markdown)
    assert rows == expected and updated is None and ledger == ()
    assert owners == saved and tuple(lines) == before


def test_forged_late_plan_does_not_publish_partial_owners(live_case):
    from phase176_r3r60r1_citation_premise_elision_isolated import projection

    lines, model, owners, markdown, (expected, _, _) = live_case
    real = projection.project_citation_premise_elision
    saved = dict(owners)

    def invalid(text, value):
        output, plan = real(text, value)
        assert plan
        return output, dict(plan, zero_base_index=plan["zero_consumer_index"])

    with patch.object(projection, "project_citation_premise_elision", invalid):
        rows, updated, ledger = owned.project_markdown_with_owners(lines, model, owners, markdown)
    assert rows == expected and updated is None and ledger == () and owners == saved


def test_source_reconstruction_cannot_grant_ownership(live_case):
    lines, model, owners, markdown, _ = live_case
    changed = markdown.replace("\n証明\n", "\nunknown boundary\n", 1)
    rows, updated, ledger = owned.project_markdown_with_owners(lines, model, owners, changed)
    assert rows == changed.split("\n") and updated is None and ledger == ()
