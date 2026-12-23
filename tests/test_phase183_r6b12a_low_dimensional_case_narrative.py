"""Regression tests for the production low-dimensional owner merge."""
from dataclasses import replace
import re
from unittest.mock import patch

import pytest

from tests.test_phase183_r6b11a_representative_conclusion_reason import model_snapshot
from tests.test_phase183_r2_web_layout import ProofDOM, _reference_boundary
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
from phase165_r52_partial_proof import ProofSearchStatus
import phase183_r6b12a_low_dimensional_case_narrative as candidate
from web_app import create_app


LEMMA = "/statements?chapter=5&statement=lemma-5-2"
EDIT = {'positions': (84, 86), 'keys': (63, 64, 65, 66, 67, 68), 'before': ('[R3]より, $i<3$ のとき $\\pi_{i}^{3}=0$ であり, $\\pi_{3}^{3} = \\mathbb{Z}\\{\\iota_{3}\\}$ であるから, 仮定より, $1\\le i\\le3$ のとき, $α = 0$ となり, $Eα = 0$.', '[R11]を用いて, $1\\le i\\le3$ のとき, $0\\in B$ であり, $x = 0$ であるから, $x\\in B$.'), 'after': '[R3]より, $i<3$ のとき $\\pi_{i}^{3}=0$ であり, $\\pi_{3}^{3} = \\mathbb{Z}\\{\\iota_{3}\\}$ であるから, 仮定より, $1\\le i\\le3$ のとき, $α = 0$ となり, $Eα = 0$ であるから, $x = 0$ であり, [R11]より, $0\\in B$ が成り立つので, $x\\in B$.'}


def expected_r6b12a_format(rows):
    pos, = [i for i,row in enumerate(rows) if row == EDIT["before"][0]]
    last = pos + 2
    assert tuple(rows[p] for p in (pos,last)) == EDIT["before"] and rows[pos+1] == ""
    return [*rows[:pos], EDIT["after"], *rows[last+1:]]


def expected_r6b12a_previous_body(prose):
    rows = prose.splitlines()
    pos, = [i for i,row in enumerate(rows) if row == EDIT["after"]]
    rows[pos:pos+1] = [EDIT["before"][0], "", EDIT["before"][1]]
    return "\n".join(rows)


def expected_r6b12a_math_counter(counter, *, with_citations=False):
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


def capture_route(client, route, *, low_case=False):
    from phase171_r20r13_eta_sentence_layout import projection as layout
    import phase183_r6b11d_exactness_conclusion_narrative as previous
    real_previous = previous.project_owned_exactness_conclusion_narrative
    real_candidate = candidate.project_owned_low_dimensional_case_narrative
    real_format = layout.format_complete_proof_sentences
    prior, seen, final = [], [], []

    def observe_previous(rows, model, owners):
        output, updated, edits = real_previous(rows, model, owners)
        prior.append((output, model, updated))
        return output, updated, edits

    def observe_candidate(rows, model, owners):
        assert len(prior) == 1 and all(a is b for a,b in zip(prior[0], (rows,model,owners)))
        saved = list(rows), dict(owners), model_snapshot(model)
        output, updated, edits = real_candidate(rows, model, owners) if low_case else (rows, owners, ())
        assert (rows, owners, model_snapshot(model)) == saved
        seen.append(dict(exactness_output=rows, exactness_owners=owners, model=model,
                         low_output=output, low_owners=updated, low_edits=edits))
        return output, updated, edits

    def observe_format(*args, **kwargs):
        output = real_format(*args, **kwargs)
        final.append(output)
        return output

    with patch.object(previous, "project_owned_exactness_conclusion_narrative", observe_previous), \
         patch.object(candidate, "project_owned_low_dimensional_case_narrative", observe_candidate), \
         patch.object(layout, "format_complete_proof_sentences", observe_format):
        response = client.get(route)
    assert response.status_code == 200
    record, = seen
    assert len(final) == 1 and final[0] is record["low_output"]
    return record, response.get_data(as_text=True)


def compare_dom(before, after):
    a, b = (ProofDOM(page, "statement-proof-rendered-lines") for page in (before, after))
    assert len(a.rows) == 72 and len(b.rows) == 71
    assert a.rows[:11] == b.rows[:11] and a.rows[13:] == b.rows[12:]
    assert _reference_boundary(a.rows) == (25,26) and _reference_boundary(b.rows) == (24,25)
    assert a.ids == b.ids and a.hrefs == b.hrefs and len(a.math) == 209 and len(b.math) == 208

    def maths(rows):
        return [dict(e[2])["data-latex"] for row in rows for e in row
                if e[0] == "start" and "data-latex" in dict(e[2])]

    assert maths(a.rows[11:13]) == [f for row in EDIT["before"] for f in row.split("$")[1::2]]
    assert maths(b.rows[11:12]) == EDIT["after"].split("$")[1::2]


@pytest.fixture(scope="module")
def actual():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client:
        base, before = capture_route(client, LEMMA)
        trial, after = capture_route(client, LEMMA, low_case=True)
        plain = client.get(LEMMA)
    assert plain.status_code == 200 and plain.get_data(as_text=True) == after
    assert base["exactness_output"] == trial["exactness_output"]
    assert base["exactness_owners"] == trial["exactness_owners"]
    return base, trial, before, after


def test_complete_six_key_transfer(actual):
    base, trial, _, _ = actual
    rows, model, owners = (base[k] for k in ("exactness_output","model","exactness_owners"))
    snapshot = list(rows), dict(owners), model_snapshot(model)
    new, updated, edits = candidate.project_owned_low_dimensional_case_narrative(rows, model, owners)
    assert (rows, owners, model_snapshot(model)) == snapshot
    assert [e._asdict() for e in edits] == [EDIT]
    assert (new, updated) == (trial["low_output"], trial["low_owners"])
    assert len(updated) == len(owners) == 68 and set(updated) == set(owners)
    pos, last = EDIT["positions"]
    assert new == [*rows[:pos], EDIT["after"], *rows[last+1:]]
    assert all(updated[k] == MergedEmissionOwner(pos, EDIT["after"], EDIT["keys"]) for k in EDIT["keys"])
    old_groups, new_groups = group_emission_owners(owners, rows), group_emission_owners(updated, new)
    expected = {p if p < pos else p-2:g for p,g in old_groups.items() if p not in (pos,last)}
    expected[pos] = (EDIT["after"], EDIT["keys"])
    assert len(old_groups) == 20 and len(new_groups) == 19 and new_groups == expected
    again, same, changes = candidate.project_owned_low_dimensional_case_narrative(new, model, updated)
    assert again is new and same is updated and not changes


def test_one_web_merge(actual):
    _, _, before, after = actual
    compare_dom(before, after)


@pytest.mark.parametrize("defect", [
    "missing_owner", "wrong_text", "gap", "wrong_R3", "wrong_R11", "missing_R11",
    "wrong_B", "wrong_x", "replay", "replay_join", "wrong_roots", "wrong_heading",
    "partial", "open_goals",
])
def test_unverified_interval_unchanged(actual, defect, monkeypatch):
    base = actual[0]
    rows, owners, model = list(base["exactness_output"]), dict(base["exactness_owners"]), base["model"]
    pos, last = EDIT["positions"]
    if defect == "missing_owner":
        del owners[66]
    elif defect in ("wrong_text", "wrong_B", "wrong_x"):
        p = {"wrong_text":pos,"wrong_B":80,"wrong_x":82}[defect]
        _, keys = group_emission_owners(owners, rows)[p]
        rows[p] = ("未確認. " + rows[p] if defect == "wrong_text"
                   else rows[p].replace("$B=" if defect == "wrong_B" else "$x=", "$u=", 1))
        for k in keys:
            owners[k] = MergedEmissionOwner(p, rows[p], keys)
    elif defect == "gap":
        rows[pos+1] = "未確認."
    elif defect in ("wrong_R3", "wrong_R11", "missing_R11"):
        number = 3 if defect == "wrong_R3" else 11
        model = replace(model, citations=tuple(
            replace(c, statement_bodies=() if defect == "missing_R11" else ("未確認.",))
            if c.number == number else c for c in model.citations))
    elif defect in ("replay", "replay_join"):
        key = 67 if defect == "replay" else 69
        original = candidate._replayed
        monkeypatch.setattr(candidate, "_replayed", lambda m,*ks: key not in ks and original(m,*ks))
    elif defect == "wrong_roots":
        model = replace(model, root_indices=tuple(reversed(model.root_indices)))
    elif defect == "wrong_heading":
        rows[rows.index("### (2) の証明")] = "### (9) の証明"
    elif defect == "partial":
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    else:
        model = replace(model, open_goals=(object(),))
    snapshot = list(rows), dict(owners)
    new, updated, edits = candidate.project_owned_low_dimensional_case_narrative(rows, model, owners)
    assert new is rows and updated is owners and not edits
    assert (rows, owners) == snapshot


@pytest.mark.parametrize("route", ["/?n=2&k=1", "/?n=9&k=7"])
def test_group_route_no_change(route):
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client:
        base, before = capture_route(client, route)
        trial, after = capture_route(client, route, low_case=True)
    assert before == after and base["exactness_output"] == trial["low_output"]
    assert base["exactness_owners"] == trial["low_owners"] and not trial["low_edits"]
