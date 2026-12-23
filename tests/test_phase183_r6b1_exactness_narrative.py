"""R6B1 final public exactness narrative and ownership contracts."""
from dataclasses import replace
from unittest.mock import patch
import re

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
import phase183_r6b1_exactness_narrative as candidate
from web_app import create_app

LEMMA_ROUTE = "/statements?chapter=5&statement=lemma-5-2"
EXPECTED = {'/?n=5&k=3': ((('[R1]より, $E: \\pi_{5}^{3}\\to \\pi_{6}^{4}$ は単射.',
                 '[R3]より, $\\pi_{7}^{7} \\xrightarrow{\\Delta} \\pi_{5}^{3} \\xrightarrow{E} \\pi_{6}^{4}$ は完全.',
                 '$\\Delta: \\pi_{7}^{7}\\to \\pi_{5}^{3}$ は零写像.'),
                '[R1]より, $E: \\pi_{5}^{3}\\to \\pi_{6}^{4}$ は単射であり, [R3]より, $\\pi_{7}^{7} \\xrightarrow{\\Delta} '
                '\\pi_{5}^{3} \\xrightarrow{E} \\pi_{6}^{4}$ は完全であるから, $\\operatorname{Im}\\Delta=\\ker E=0$ となり, '
                '$\\Delta: \\pi_{7}^{7}\\to \\pi_{5}^{3}$ は零写像.',
                (3, 5, 6),
                (34, 36, 38)),),
 '/?n=9&k=7': ((('[R1]より, $E: \\pi_{13}^{7}\\to \\pi_{14}^{8}$ は単射.',
                 '[R2]より, $\\pi_{15}^{15} \\xrightarrow{\\Delta} \\pi_{13}^{7} \\xrightarrow{E} \\pi_{14}^{8}$ '
                 'は完全.',
                 '$\\Delta: \\pi_{15}^{15}\\to \\pi_{13}^{7}$ は零写像.'),
                '[R1]より, $E: \\pi_{13}^{7}\\to \\pi_{14}^{8}$ は単射であり, [R2]より, $\\pi_{15}^{15} '
                '\\xrightarrow{\\Delta} \\pi_{13}^{7} \\xrightarrow{E} \\pi_{14}^{8}$ は完全であるから, '
                '$\\operatorname{Im}\\Delta=\\ker E=0$ となり, $\\Delta: \\pi_{15}^{15}\\to \\pi_{13}^{7}$ は零写像.',
                (1, 3, 4),
                (28, 30, 32)),),
 '/statements?chapter=5&statement=lemma-5-2': ((('[R7]より, $\\pi_{i + 2}^{3}\\xrightarrow{H}\\pi_{i + '
                                                 '2}^{5}\\xrightarrow{\\Delta}\\pi_{i}^{2}$ は完全.',
                                                 '(3) より, $H\\left(\\beta\\right)\\in \\pi_{i + 2}^{5}$.'),
                                                '[R7]より, $\\pi_{i + 2}^{3}\\xrightarrow{H}\\pi_{i + '
                                                '2}^{5}\\xrightarrow{\\Delta}\\pi_{i}^{2}$ は完全であり, (3) より, '
                                                '$H\\left(\\beta\\right)\\in \\pi_{i + 2}^{5}$.',
                                                (147, 205),
                                                (180, 182)),
                                               (('(3) および完全性より, $\\Delta\\left(H\\left(\\beta\\right)\\right) = '
                                                 '0$.',
                                                 '(1) より, $E^{2}α\\in \\pi_{i + 2}^{5}$.',
                                                 '(1) より, 既に示した等式を代入して, $\\Delta\\left(E^{2}α\\right) = '
                                                 '\\Delta\\left(H\\left(\\beta\\right)\\right) = 0$.'),
                                                '(1) より, $E^{2}α = H\\left(\\beta\\right)\\in \\pi_{i + 2}^{5}$ '
                                                'であるから, 完全性より, $\\Delta\\left(E^{2}α\\right) = '
                                                '\\Delta\\left(H\\left(\\beta\\right)\\right) = 0$.',
                                                (206, 220, 221, 222),
                                                (184, 186, 188)))}

def expected_r6b1_format(rows, route=LEMMA_ROUTE):
    """Apply only independent reviewed intervals to the old public rows."""
    result = list(rows)
    for before, after, _, _ in EXPECTED[route]:
        at, = [i for i, text in enumerate(result) if text == before[0]]
        span = [line for text in before for line in (text, "")][:-1]
        assert result[at:at+len(span)] == span
        result[at:at+len(span)] = [after]
    return result


def expected_r6b1_math_counter(counter, *, with_citations=False):
    """Replace exact old math-and-reason row keys, including citation labels."""
    result = counter.copy()
    def key(row):
        prefix, suffix = row.split("$", 1)
        return (tuple(int(n) for n in re.findall(r"\[R(\d+)\]", prefix)), "$" + suffix) if with_citations else "$" + suffix
    for before, after, _, _ in EXPECTED[LEMMA_ROUTE]:
        for row in before:
            remove = key(row)
            assert result[remove] > 0, remove
            result[remove] -= 1
            if not result[remove]:
                del result[remove]
        result[key(after)] += 1
    return result


@pytest.fixture(scope="module")
def cases():
    app = create_app()
    app.config.update(TESTING=True)
    client = app.test_client()
    real = candidate.project_owned_exactness_narrative
    result = {}
    for route, wanted in EXPECTED.items():
        seen = []
        def capture(rows, model, owners):
            saved = list(rows), dict(owners), model.steps, model.citations
            output, updated, edits = real(rows, model, owners)
            assert (rows, owners, model.steps, model.citations) == saved
            seen.append(dict(rows=rows, model=model, owners=owners, output=output, updated=updated, edits=edits))
            return output, updated, edits
        with patch.object(candidate, "project_owned_exactness_narrative", capture):
            response = client.get(route)
        assert response.status_code == 200
        record, = seen
        rows, output, edits = record["rows"], record["output"], record["edits"]
        assert [(tuple(rows[p] for p in e.positions), e.text, e.keys, e.positions) for e in edits] == list(wanted)
        assert output == expected_r6b1_format(rows, route)
        from tests.test_phase183_r2_web_layout import ProofDOM, _reference_boundary
        container = "statement-proof-rendered-lines" if route == LEMMA_ROUTE else "group-proof-rendered-lines"
        dom = ProofDOM(response.get_data(as_text=True), container)
        sep, _ = _reference_boundary(dom.rows)
        assert (len(dom.rows), len(dom.math), len(dom.ids), sep) == {
            "/?n=5&k=3": (29, 35, 34, 10),
            "/?n=9&k=7": (26, 29, 34, 9),
            LEMMA_ROUTE: (71, 208, 117, 24),
        }[route]
        # The actual HTML must contain each approved row's complete math.
        sentences = [sentence for _, sentence, _, _ in wanted]
        if route == LEMMA_ROUTE:
            from tests.test_phase183_r6b11d_exactness_conclusion_narrative import EDIT
            assert tuple(sentences) == EDIT["before"]
            sentences = [EDIT["after"]]
        for sentence in sentences:
            formulae = sentence.split("$")[1::2]
            matched = [row for row in dom.rows[:sep] if [
                dict(event[2])["data-latex"] for event in row
                if event[0] == "start" and "data-latex" in dict(event[2])
            ] == formulae]
            assert len(matched) == 1
        result[route] = record
    return result

@pytest.mark.parametrize("route", ["/?n=5&k=3", "/?n=9&k=7",
                                  "/statements?chapter=5&statement=lemma-5-2"])
def test_actual_complete_ownership_and_expected_edits(cases, route):
    r = cases[route]
    rows, model, owners = r["rows"], r["model"], r["owners"]
    old = list(rows), dict(owners), model.steps, model.citations
    new, updated, edits = candidate.project_owned_exactness_narrative(rows, model, owners)
    assert new == r["output"] and updated == r["updated"] and edits == r["edits"]
    assert (rows, owners, model.steps, model.citations) == old
    assert set(updated) == set(owners)
    groups = group_emission_owners(updated, new)
    for edit in edits:
        assert isinstance(updated[edit.keys[-1]], MergedEmissionOwner)
        pos = updated[edit.keys[-1]].position
        assert groups[pos] == (edit.text, edit.keys)


@pytest.mark.parametrize("defect", ["missing", "text", "forged_text", "duplicate",
                                  "unowned_gap", "partial", "open_goals", "replay"])
def test_group_unverified_or_incomplete_interval_uses_old_display(cases, defect, monkeypatch):
    r = cases["/?n=9&k=7"]
    rows, model, owners = list(r["rows"]), r["model"], dict(r["owners"])
    edit, = r["edits"]
    key, pos = edit.keys[0], edit.positions[0]
    if defect == "missing":
        del owners[key]
    elif defect == "text":
        owners[key] = (pos, "wrong")
    elif defect == "forged_text":
        rows[pos] = rows[pos].replace("単射", "全射")
        owners[key] = (pos, rows[pos])
    elif defect == "duplicate":
        owners[edit.keys[1]] = owners[key]
    elif defect == "unowned_gap":
        rows[pos+1] = "unowned witness."
    elif defect == "partial":
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif defect == "open_goals":
        model = replace(model, open_goals=(object(),))
    elif defect == "replay":
        monkeypatch.setattr(candidate, "replayable_inference", lambda *_: False)
    saved = list(rows), dict(owners)
    new, updated, ledger = candidate.project_owned_exactness_narrative(rows, model, owners)
    assert new is rows and updated is owners and ledger == ()
    assert (rows, owners) == saved


@pytest.mark.parametrize("defect", ["heading", "earlier_root", "missing_member",
                                  "false_zero", "wrong_reference", "replay"])
def test_multi_root_trial_never_loses_prior_evidence(cases, defect, monkeypatch):
    r = cases["/statements?chapter=5&statement=lemma-5-2"]
    rows, model, owners = list(r["rows"]), r["model"], dict(r["owners"])
    first, last = r["edits"]
    if defect == "heading":
        rows[rows.index("### (4) の証明")] = "### (5) の証明"
    elif defect == "earlier_root":
        model = replace(model, root_indices=tuple(reversed(model.root_indices)))
    elif defect == "missing_member":
        del owners[first.keys[1]]
    elif defect == "false_zero":
        pos = last.positions[0]
        rows[pos] = rows[pos].replace(" = 0$", " = 1$")
        owners[last.keys[0]] = (pos, rows[pos])
    elif defect == "wrong_reference":
        pos = first.positions[0]
        rows[pos] = rows[pos].replace("[R7]", "[R8]")
        owners[first.keys[0]] = (pos, rows[pos])
    elif defect == "replay":
        monkeypatch.setattr(candidate, "replayable_inference", lambda *_: False)
    saved = list(rows), dict(owners)
    new, updated, ledger = candidate.project_owned_exactness_narrative(rows, model, owners)
    assert new is rows and updated is owners and ledger == ()
    assert (rows, owners) == saved
