"""Regression of the shared Web-only layout bound to a checked coset owner."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from tests.test_phase183_r6b11a_representative_conclusion_reason import model_snapshot
from tests.test_phase183_r2_web_layout import ProofDOM, _reference_boundary
from web_group_proof_common import _build_group_proof_rendered_lines
from web_app import create_app
import phase183_r6b13a_projected_coset_equation_layout as candidate

LEMMA = "/statements?chapter=5&statement=lemma-5-2"


def capture(route):
    app = create_app()
    app.config.update(TESTING=True)
    real = candidate.bind_projected_coset_equation_layout
    records = []

    def observe(rows, model, owners, edits):
        saved = list(rows), dict(owners), model_snapshot(model)
        hints = real(rows, model, owners, edits)
        assert (rows, owners, model_snapshot(model)) == saved
        records.append((rows, model, owners, edits, hints))
        return hints

    with app.test_client() as client:
        with patch.object(candidate, "bind_projected_coset_equation_layout", lambda *args: ()):
            baseline = client.get(route)
        with patch.object(candidate, "bind_projected_coset_equation_layout", observe):
            trial = client.get(route)
        plain = client.get(route)
    assert baseline.status_code == trial.status_code == plain.status_code == 200
    assert trial.data == plain.data
    record, = records
    return record, baseline.get_data(as_text=True), trial.get_data(as_text=True)


@pytest.fixture(scope="module")
def actual():
    return capture(LEMMA)


def test_only_one_coset_web_row_changes_without_formula_or_owner_change(actual):
    (rows, model, owners, edits, hints), baseline, trial = actual
    hint, = hints
    assert (hint.owner_key, hint.position) == (72, 88)
    assert owners[72] == (88, hint.original_row) and len(owners) == 68
    assert rows[88] == hint.original_row
    assert hint.original_row == edits[0].after
    a, b = (ProofDOM(html, "statement-proof-rendered-lines") for html in (baseline, trial))
    assert len(a.rows) == len(b.rows) == 71
    assert a.math == b.math and len(a.math) == 208
    assert a.ids == b.ids and a.hrefs == b.hrefs
    assert _reference_boundary(a.rows) == _reference_boundary(b.rows) == (24,25)
    assert [i for i,(x,y) in enumerate(zip(a.rows,b.rows)) if x != y] == [13]
    assert [dict(e[2])["data-latex"] for e in b.rows[13] if e[0] == "start"
            and "data-latex" in dict(e[2])] == [hint.subject, hint.subgroup]
    assert [dict(e[2])["data-latex"] for e in b.rows[13] if e[0] == "start"
            and "group-proof-rendered-display-math" in dict(e[2]).get("class","").split()] == [hint.subgroup]
    assert any(e == ("data", "は次の部分群の剰余類である.") for e in b.rows[13])


@pytest.mark.parametrize("defect", ["missing_owner", "stale_row", "duplicate_row", "no_edit",
                                    "forged_edit", "partial", "open_goals", "replay", "citation"])
def test_unverified_coset_has_no_layout_hint(actual, defect, monkeypatch):
    (rows, model, owners, edits, hints), _, _ = actual
    rows, owners = list(rows), dict(owners)
    hint, = hints
    if defect == "missing_owner":
        owners.pop(hint.owner_key)
    elif defect == "stale_row":
        rows[hint.position] = "未確認."
    elif defect == "duplicate_row":
        rows.append(hint.original_row)
    elif defect == "no_edit":
        edits = ()
    elif defect == "forged_edit":
        edits = (edits[0]._replace(before="未確認."),)
    elif defect == "partial":
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif defect == "open_goals":
        model = replace(model, open_goals=(object(),))
    elif defect == "replay":
        monkeypatch.setattr(candidate, "replayable_inference", lambda *args: False)
    else:
        model = replace(model, citations=tuple(
            replace(c, statement_bodies=()) if c.number == 12 else c for c in model.citations
        ))
    saved = list(rows), dict(owners)
    assert candidate.bind_projected_coset_equation_layout(rows, model, owners, edits) == ()
    assert (rows, owners) == saved


def test_text_only_or_stale_hint_is_not_a_display_request(actual):
    (rows, _, _, _, hints), _, _ = actual
    hint, = hints
    markdown = "\n".join(rows).rstrip() + "\n"
    plain = _build_group_proof_rendered_lines(markdown)
    assert not any(s.kind == "display_math" and s.value == hint.subgroup
                   for r in plain for s in r.segments)
    assert _build_group_proof_rendered_lines(markdown, coset_layouts=(hint._replace(markdown_position=0),)) == plain
    assert _build_group_proof_rendered_lines(markdown, coset_layouts=(hint,hint)) == plain
    assert _build_group_proof_rendered_lines(markdown+"\n"+hint.original_row+"\n", coset_layouts=hints) == \
        _build_group_proof_rendered_lines(markdown+"\n"+hint.original_row+"\n")
    trial = _build_group_proof_rendered_lines(markdown, coset_layouts=hints)
    assert len(trial) == len(plain)
    assert sum(x!=y for x,y in zip(plain,trial)) == 1


@pytest.mark.parametrize("route", ["/?n=2&k=1", "/?n=9&k=7"])
def test_group_route_uses_shared_layout_without_changes(route):
    (_, _, _, _, hints), baseline, trial = capture(route)
    assert hints == () and baseline == trial
