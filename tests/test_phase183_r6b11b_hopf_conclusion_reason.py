"""R6B11B production connection and checked final ownership."""
from dataclasses import replace
import re
from unittest.mock import patch

import pytest

from tests.test_phase183_r6b11a_representative_conclusion_reason import model_snapshot
from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
import phase183_r6b11b_hopf_conclusion_reason as candidate
import phase183_r6b11c_projected_coset_reason as coset_reason
import phase183_r6b12a_low_dimensional_case_narrative as low_case
import phase183_r6b11d_exactness_conclusion_narrative as exactness_conclusion
from web_app import create_app

LEMMA = "/statements?chapter=5&statement=lemma-5-2"
EXPECTED = {'position': 72, 'keys': (32, 33, 34, 35), 'before': '[R6]を用いて, $H(\\beta)=\\pm E^{2}α$ であり, 仮定より, $2E^{2}α = 0$ であるから, $-E^{2}α = E^{2}α$ となり, 符号を解消して, $H\\left(\\beta\\right) = E^{2}α$.', 'after': '仮定より, $2E^{2}α = E^{2}(2α) = 0$ であるから, $-E^{2}α = E^{2}α$ となり, 既に示した $\\eta_{2} \\circ \\left(2\\iota_{3}\\right) = 2\\eta_{2}$ および $\\Delta^{-1}(2\\eta_{2})=\\{\\varepsilon \\iota_{5}\\}$ と [R6]より, $H\\left(\\beta\\right) = -\\varepsilon E^{2}α = E^{2}α$.'}

def expected_r6b11b_sentence(sentence):
    return EXPECTED["after"] if sentence == EXPECTED["before"] else sentence


def expected_r6b11b_format(rows):
    output = list(rows)
    pos = EXPECTED["position"]
    assert output[pos] == EXPECTED["before"]
    output[pos] = EXPECTED["after"]
    return output


def expected_r6b11b_previous_body(prose):
    rows = prose.splitlines()
    pos, = [i for i, row in enumerate(rows) if row == EXPECTED["after"]]
    rows[pos] = EXPECTED["before"]
    return "\n".join(rows)


def expected_r6b11b_math_counter(counter, *, with_citations=False):
    result = counter.copy()

    def key(row):
        prefix, suffix = row.split("$", 1)
        if with_citations:
            return tuple(int(n) for n in re.findall(r"\[R(\d+)\]", prefix)), "$" + suffix
        return "$" + suffix

    old, new = key(EXPECTED["before"]), key(EXPECTED["after"])
    assert result[old] > 0
    result[old] -= 1
    if not result[old]:
        del result[old]
    result[new] += 1
    return result


def capture_route(client, route, *, trial=False):
    from phase171_r20r13_eta_sentence_layout import projection as layout
    import phase183_r6b11a_representative_conclusion_reason as previous

    real_previous = previous.project_owned_representative_conclusion_reason
    real_candidate = candidate.project_owned_hopf_conclusion_reason
    real_format = layout.format_complete_proof_sentences
    prior, seen, final = [], [], []

    def observe_previous(rows, model, owners, alias_edits):
        output, updated, edits = real_previous(rows, model, owners, alias_edits)
        prior.append((output, model, updated))
        return output, updated, edits

    def observe_candidate(rows, model, owners):
        assert len(prior) == 1 and all(x is y for x, y in zip(prior[0], (rows, model, owners)))
        saved = list(rows), dict(owners), model_snapshot(model)
        output, updated, edits = real_candidate(rows, model, owners) if trial else (rows, owners, ())
        assert (rows, owners, model_snapshot(model)) == saved
        seen.append(dict(reason_output=rows, model=model, reason_owners=owners,
                         hopf_reason_output=output, hopf_reason_owners=updated, hopf_reason_edits=edits))
        return output, updated, edits

    def observe_format(*args, **kwargs):
        output = real_format(*args, **kwargs)
        final.append(output)
        return output

    with patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(coset_reason, "project_owned_projected_coset_reason", lambda rows, model, owners: (rows, owners, ())), \
         patch.object(previous, "project_owned_representative_conclusion_reason", observe_previous), \
         patch.object(candidate, "project_owned_hopf_conclusion_reason", observe_candidate), \
         patch.object(layout, "format_complete_proof_sentences", observe_format):
        response = client.get(route)
    assert response.status_code == 200
    record, = seen
    assert len(final) == 1 and final[0] is record["hopf_reason_output"]
    return record, response.get_data(as_text=True)


@pytest.fixture(scope="module")
def actual():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client, patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(
            coset_reason, "project_owned_projected_coset_reason", lambda rows, model, owners: (rows, owners, ())):
        record, before = capture_route(client, LEMMA)
        trial, after = capture_route(client, LEMMA, trial=True)
        public = client.get(LEMMA)
        assert public.status_code == 200 and public.get_data(as_text=True) == after
    return record, before, trial, after


def test_checked_edit(actual):
    record, _, trial, _ = actual
    rows, model, owners = (record[k] for k in ("reason_output", "model", "reason_owners"))
    saved = list(rows), dict(owners), model_snapshot(model)
    output, updated, edits = candidate.project_owned_hopf_conclusion_reason(rows, model, owners)
    edit, = edits
    assert edit._asdict() == EXPECTED
    assert (rows, owners, model_snapshot(model)) == saved
    assert len(rows) == len(output)
    assert [i for i, (a, b) in enumerate(zip(rows, output)) if a != b] == [edit.position]
    assert set(owners) == set(updated)
    assert {p: k for p, (_, k) in group_emission_owners(updated, output).items()} == {
        p: k for p, (_, k) in group_emission_owners(owners, rows).items()}
    assert (output, updated, edits) == (trial["hopf_reason_output"], trial["hopf_reason_owners"],
                                       trial["hopf_reason_edits"])
    assert candidate.project_owned_hopf_conclusion_reason(output, model, updated) == (output, updated, ())


@pytest.mark.parametrize("defect", [
    "missing_owner", "wrong_heading", "altered_preimage", "altered_equality",
    "partial", "open_goals", "unreplayed_signed", "unreplayed_zero",
    "unreplayed_preimage", "unreplayed_hopf", "wrong_add_body", "missing_image_body",
])
def test_unsupported_input_is_unchanged(actual, defect, monkeypatch):
    record, _, _, _ = actual
    rows, model, owners = (record[k] for k in ("reason_output", "model", "reason_owners"))
    rows, owners = list(rows), dict(owners)
    if defect == "missing_owner":
        del owners[31]
    elif defect == "wrong_heading":
        rows[rows.index("### (1) の証明")] = "### (9) の証明"
    elif defect in ("altered_preimage", "altered_equality"):
        key = 31 if defect == "altered_preimage" else 18
        pos, text, keys = owners[key]
        new = (text.replace(r"\varepsilon \iota_{5}", r"\varepsilon \iota_{6}")
               if key == 31 else text.replace(r"= 2\eta_{2}", r"= 3\eta_{2}"))
        assert new != text
        rows[pos] = new
        for k in keys:
            owners[k] = MergedEmissionOwner(pos, new, keys)
    elif defect == "partial":
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif defect == "open_goals":
        model = replace(model, open_goals=(object(),))
    elif defect.startswith("unreplayed_"):
        key = dict(unreplayed_signed=32, unreplayed_zero=33,
                   unreplayed_preimage=31, unreplayed_hopf=24)[defect]
        real = candidate.replayable_inference
        step = model.steps[key]
        monkeypatch.setattr(candidate, "replayable_inference", lambda expr, actual_step:
                            actual_step is not step and real(expr, actual_step))
    elif defect in ("wrong_add_body", "missing_image_body"):
        number = 6 if defect == "wrong_add_body" else 5
        body = ("not the cited body",) if number == 6 else ()
        model = replace(model, citations=tuple(replace(c, statement_bodies=body)
                                               if c.number == number else c for c in model.citations))
    output, updated, changes = candidate.project_owned_hopf_conclusion_reason(rows, model, owners)
    assert output is rows and updated is owners and changes == ()


def test_exact_shared_layout_and_dom(actual):
    from web_group_proof_common import _build_group_proof_rendered_lines
    from tests.test_phase183_r2_web_layout import ProofDOM

    record, before, trial, after = actual
    rows1, rows2 = map(_build_group_proof_rendered_lines,
                       ("\n".join(record["reason_output"]), "\n".join(trial["hopf_reason_output"])))
    assert len(rows1) == len(rows2) == 73
    changed, = [i for i, (a, b) in enumerate(zip(rows1, rows2)) if a != b]
    assert [s.value for s in rows2[changed].segments if s.kind == "inline_math"] == EXPECTED["after"].split("$")[1::2]
    a, b = (ProofDOM(page, "statement-proof-rendered-lines") for page in (before, after))
    assert len(a.rows) == len(b.rows) == 73
    pos, = [i for i, (x, y) in enumerate(zip(a.rows, b.rows)) if x != y]
    assert a.ids == b.ids and a.hrefs == b.hrefs
    assert [dict(e[2])["data-latex"] for e in b.rows[pos]
            if e[0] == "start" and "data-latex" in dict(e[2])] == EXPECTED["after"].split("$")[1::2]
    assert len(a.math) == 206 and len(b.math) == 207


@pytest.mark.parametrize("route", ["/?n=2&k=1", "/?n=9&k=7"])
def test_group_route_is_unchanged(route):
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client:
        record, before = capture_route(client, route)
        trial, after = capture_route(client, route, trial=True)
    assert before == after
    assert record["reason_output"] == trial["hopf_reason_output"]
    assert record["reason_owners"] == trial["hopf_reason_owners"]
    assert trial["hopf_reason_edits"] == ()
