"""Production regression for the final exactness conclusion and explicit owner merge."""
from dataclasses import replace
import json
import re
from unittest.mock import patch

import pytest

from tests.test_phase183_r6b11a_representative_conclusion_reason import model_snapshot
import phase183_r6b12a_low_dimensional_case_narrative as low_case
import phase183_r6b11d_exactness_conclusion_narrative as candidate
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
from tests.test_phase183_r2_web_layout import ProofDOM
from web_app import create_app


LEMMA = "/statements?chapter=5&statement=lemma-5-2"
EDIT = {'positions': (108, 110), 'keys': (147, 205, 206, 220, 221, 222), 'before': ('[R7]より, $\\pi_{i + 2}^{3}\\xrightarrow{H}\\pi_{i + 2}^{5}\\xrightarrow{\\Delta}\\pi_{i}^{2}$ は完全であり, (3) より, $H\\left(\\beta\\right)\\in \\pi_{i + 2}^{5}$.', '(1) より, $E^{2}α = H\\left(\\beta\\right)\\in \\pi_{i + 2}^{5}$ であるから, 完全性より, $\\Delta\\left(E^{2}α\\right) = \\Delta\\left(H\\left(\\beta\\right)\\right) = 0$.'), 'after': '(3) より, [R7] の完全列 $\\pi_{i + 2}^{3}\\xrightarrow{H}\\pi_{i + 2}^{5}\\xrightarrow{\\Delta}\\pi_{i}^{2}$ の $H$ を $\\beta$ に適用でき, (1) より, $E^{2}α = H\\left(\\beta\\right)\\in \\pi_{i + 2}^{5}$ であるから, 完全性より, $\\Delta\\left(E^{2}α\\right) = \\Delta\\left(H\\left(\\beta\\right)\\right) = 0$.'}


def expected_r6b11d_format(rows):
    pos, last = EDIT["positions"]
    assert tuple(rows[p] for p in (pos,last)) == EDIT["before"] and rows[pos+1] == ""
    return [*rows[:pos], EDIT["after"], *rows[last+1:]]


def expected_r6b11d_previous_body(prose):
    rows = prose.splitlines()
    pos, = [i for i, row in enumerate(rows) if row == EDIT["after"]]
    rows[pos:pos+1] = [EDIT["before"][0], "", EDIT["before"][1]]
    return "\n".join(rows)


def expected_r6b11d_math_counter(counter, *, with_citations=False):
    result = counter.copy()

    def key(row):
        prefix, suffix = row.split("$", 1)
        if with_citations:
            return tuple(int(n) for n in re.findall(r"\[R(\d+)\]", prefix)), "$" + suffix
        return "$" + suffix

    for sentence in EDIT["before"]:
        item = key(sentence)
        assert result[item] > 0
        result[item] -= 1
        if not result[item]:
            del result[item]
    result[key(EDIT["after"])] += 1
    return result


def capture_route(client, route, *, trial=False):
    from phase171_r20r13_eta_sentence_layout import projection as layout
    import phase183_r6b11c_projected_coset_reason as previous

    real_previous = previous.project_owned_projected_coset_reason
    real_candidate = candidate.project_owned_exactness_conclusion_narrative
    real_format = layout.format_complete_proof_sentences
    prior, seen, final = [], [], []

    def observe_previous(rows, model, owners):
        output, updated, edits = real_previous(rows, model, owners)
        prior.append((output, model, updated))
        return output, updated, edits

    def observe_candidate(rows, model, owners):
        assert len(prior) == 1 and all(a is b for a,b in zip(prior[0], (rows,model,owners)))
        snapshot = list(rows), dict(owners), model_snapshot(model)
        output, updated, edits = real_candidate(rows, model, owners) if trial else (rows, owners, ())
        assert (rows, owners, model_snapshot(model)) == snapshot
        seen.append(dict(coset_output=rows, coset_owners=owners, model=model,
                         exactness_output=output, exactness_owners=updated, exactness_edits=edits))
        return output, updated, edits

    def observe_format(*args, **kwargs):
        output = real_format(*args, **kwargs)
        final.append(output)
        return output

    with patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), \
         patch.object(previous, "project_owned_projected_coset_reason", observe_previous), \
         patch.object(candidate, "project_owned_exactness_conclusion_narrative", observe_candidate), \
         patch.object(layout, "format_complete_proof_sentences", observe_format):
        response = client.get(route)
    assert response.status_code == 200
    record, = seen
    assert len(final) == 1 and final[0] is record["exactness_output"]
    return record, response.get_data(as_text=True)


@pytest.fixture(scope="module")
def actual():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client, patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())):
        baseline, before = capture_route(client, LEMMA)
        trial, after = capture_route(client, LEMMA, trial=True)
        public = client.get(LEMMA)
        assert public.status_code == 200 and public.get_data(as_text=True) == after
    assert baseline["coset_output"] == trial["coset_output"]
    assert baseline["coset_owners"] == trial["coset_owners"]
    return baseline, trial, before, after


def test_complete_owner_merge(actual):
    baseline, trial, _, _ = actual
    rows, model, owners = (baseline[k] for k in ("coset_output", "model", "coset_owners"))
    snapshot = list(rows), dict(owners), model_snapshot(model)
    new, updated, edits = candidate.project_owned_exactness_conclusion_narrative(rows, model, owners)
    assert (rows, owners, model_snapshot(model)) == snapshot
    assert [e._asdict() for e in edits] == [EDIT]
    assert new == trial["exactness_output"] and updated == trial["exactness_owners"]
    assert len(rows) == len(new) + 2 and set(updated) == set(owners) and len(updated) == 68
    pos, last = EDIT["positions"]
    assert new == [*rows[:pos], EDIT["after"], *rows[last + 1:]]
    merged = MergedEmissionOwner(pos, EDIT["after"], tuple(EDIT["keys"]))
    assert all(updated[k] == merged for k in EDIT["keys"])
    old_groups = group_emission_owners(owners, rows)
    new_groups = group_emission_owners(updated, new)
    assert len(old_groups) == 21 and len(new_groups) == 20
    expected = {p if p < pos else p - 2: g for p, g in old_groups.items() if p not in (pos,last)}
    expected[pos] = (EDIT["after"], tuple(EDIT["keys"]))
    assert new_groups == expected
    again, same, ledger = candidate.project_owned_exactness_conclusion_narrative(new, model, updated)
    assert again is new and same is updated and ledger == ()


def test_only_final_two_web_rows_merged(actual):
    _, _, before, after = actual
    a, b = (ProofDOM(page, "statement-proof-rendered-lines") for page in (before, after))
    assert len(a.rows) == 73 and len(b.rows) == 72
    assert a.rows[:23] == b.rows[:23] and a.rows[25:] == b.rows[24:]
    assert len(a.math) == 208 and len(b.math) == 209
    assert a.ids == b.ids and a.hrefs == b.hrefs
    assert [dict(e[2])["data-latex"] for row in a.rows[23:25] for e in row
            if e[0] == "start" and "data-latex" in dict(e[2])] == [
                f for t in EDIT["before"] for f in t.split("$")[1::2]]
    assert [dict(e[2])["data-latex"] for e in b.rows[23]
            if e[0] == "start" and "data-latex" in dict(e[2])] == EDIT["after"].split("$")[1::2]


@pytest.mark.parametrize("defect", ["missing_owner", "wrong_text", "missing_source",
                                    "wrong_source", "replayed_step", "replayed_prior",
                                    "wrong_roots", "nonblank_gap"])
def test_unverified_interval_unchanged(actual, defect, monkeypatch):
    baseline = actual[0]
    rows, owners = list(baseline["coset_output"]), dict(baseline["coset_owners"])
    model = baseline["model"]
    pos, last = EDIT["positions"]
    if defect == "missing_owner":
        owners.pop(EDIT["keys"][3])
    elif defect == "wrong_text":
        rows[pos] = "未確認. " + rows[pos]
        for k in EDIT["keys"][:2]:
            owners[k] = MergedEmissionOwner(pos, rows[pos], tuple(EDIT["keys"][:2]))
    elif defect in ("missing_source", "wrong_source"):
        model = replace(model, citations=tuple(
            replace(c, statement_bodies=() if defect == "missing_source" else ("未確認.",))
            if c.number == 7 else c for c in model.citations))
    elif defect in ("replayed_step", "replayed_prior"):
        blocked = model.steps[EDIT["keys"][0] if defect == "replayed_step" else model.root_indices[2]]
        real = candidate.replayable_inference
        monkeypatch.setattr(candidate, "replayable_inference",
                            lambda statement, step: step is not blocked and real(statement, step))
    elif defect == "wrong_roots":
        model = replace(model, root_indices=tuple(reversed(model.root_indices)))
    else:
        rows[last - 1] = "未確認."
    saved = list(rows), dict(owners)
    new, updated, edits = candidate.project_owned_exactness_conclusion_narrative(rows, model, owners)
    assert new is rows and updated is owners and not edits
    assert (rows, owners) == saved


@pytest.mark.parametrize("route", ["/?n=2&k=1", "/?n=9&k=7"])
def test_single_root_unchanged(route):
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client, patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())):
        baseline, before = capture_route(client, route)
        trial, after = capture_route(client, route, trial=True)
        public = client.get(route)
        assert public.status_code == 200 and public.get_data(as_text=True) == after
    assert before == after and baseline["coset_output"] == trial["exactness_output"]
    assert baseline["coset_owners"] == trial["exactness_owners"] and trial["exactness_edits"] == ()
