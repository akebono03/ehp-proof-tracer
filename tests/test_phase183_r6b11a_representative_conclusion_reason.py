"""R6B11A: independent expectations at the real final owned boundary."""
from dataclasses import replace
import re
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
import phase183_r6b11a_representative_conclusion_reason as candidate
import phase183_r6b11b_hopf_conclusion_reason as hopf_reason
import phase183_r6b11c_projected_coset_reason as coset_reason
import phase183_r6b12a_low_dimensional_case_narrative as low_case
import phase183_r6b11d_exactness_conclusion_narrative as exactness_conclusion
from web_app import create_app

LEMMA = "/statements?chapter=5&statement=lemma-5-2"
EXPECTED = {'position': 96, 'keys': (82, 85, 86, 87, 88), 'before': '[R6], [R10]および既に示した各場合の結果より, いずれの場合も $2x = 0$ であるから, $-x = x$ となり, 符号を解消して, $2\\beta = \\eta_{3} \\circ \\left(-x\\right) = \\eta_{3} \\circ Eα \\circ \\eta_{i + 1}$.', 'after': '$2\\beta$ と $\\eta_{3} \\circ \\left(-x\\right)$ はともにこの一元集合に属するから等しく, $i>3$ のときは [R10]より $\\eta_{i + 1}$ の位数は 2 であり, [R6]より, $2x = Eα \\circ \\left(2\\eta_{i + 1}\\right) = 0$ となり, $1\\le i\\le3$ のときは既に示した $x = 0$ より, $2x = 0$ であるから, いずれの場合も $-x = x$ となり, $2\\beta = \\eta_{3} \\circ \\left(-x\\right) = \\eta_{3} \\circ Eα \\circ \\eta_{i + 1}$.'}
R1_AFTER = '$2\\beta$ と $\\eta_{3} \\circ \\left(-x\\right)$ はともにこの一元集合に属するから等しい. $i>3$ のとき, [R10]より $\\eta_{i + 1}$ の位数は 2 であり, [R6]より, $2x = Eα \\circ \\left(2\\eta_{i + 1}\\right) = 0$. $1\\le i\\le3$ のときは既に示した $x = 0$ より, $2x = 0$. よって $-x = x$ となり, $2\\beta = \\eta_{3} \\circ \\left(-x\\right) = \\eta_{3} \\circ Eα \\circ \\eta_{i + 1}$.'


def expected_r6b11a_sentence(sentence):
    return EXPECTED["after"] if sentence == EXPECTED["before"] else sentence


def expected_r6b11a_format(rows):
    output = list(rows)
    pos = EXPECTED["position"]
    assert output[pos] == EXPECTED["before"]
    output[pos] = EXPECTED["after"]
    return output


def expected_r6b11a_previous_body(prose):
    rows = prose.splitlines()
    pos, = [i for i, row in enumerate(rows) if row == EXPECTED["after"]]
    rows[pos] = EXPECTED["before"]
    return "\n".join(rows)


def expected_r6b11a_math_counter(counter, *, with_citations=False):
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


def model_snapshot(model):
    indices = {id(step): i for i, step in enumerate(model.steps)}
    return dict(
        steps=tuple((id(step), id(step.conclusion), id(step.inference_rule),
                     str(step.rule), repr(step.conclusion), repr(step.note))
                    for step in model.steps),
        parents=[[indices[id(p)] for p in step.premises] for step in model.steps],
        proof_signature=[dict(conclusion_type=type(step.conclusion).__name__)
                         for step in model.steps],
        roots=tuple(model.root_indices or ()), root=model.root_index,
        hypotheses=tuple(model.hypothesis_indices),
        citations=tuple((id(c), repr(c)) for c in model.citations),
        citation_numbers=tuple(model.step_citation_numbers),
        status=model.status, goals=tuple(model.open_goals),
    )


def capture_actual_reason(client, route):
    from phase171_r20r13_eta_sentence_layout import projection as layout
    import phase183_r6b10b_representative_alias as previous

    real_previous = previous.project_owned_representative_alias
    real_reason = candidate.project_owned_representative_conclusion_reason
    real_format = layout.format_complete_proof_sentences
    prior, seen, final = [], [], []

    def observe_previous(rows, model, owners):
        output, updated, edits = real_previous(rows, model, owners)
        prior.append((output, model, updated, edits))
        return output, updated, edits

    def observe_reason(rows, model, owners, alias_edits):
        assert len(prior) == 1 and all(x is y for x, y in zip(prior[0], (rows, model, owners, alias_edits)))
        saved = list(rows), dict(owners), model_snapshot(model)
        output, updated, edits = real_reason(rows, model, owners, alias_edits)
        assert (rows, owners, model_snapshot(model)) == saved
        seen.append(dict(rep_output=rows, model=model, rep_owners=owners, rep_edits=alias_edits,
                         reason_output=output, reason_owners=updated, reason_edits=edits))
        return output, updated, edits

    def observe_format(*args, **kwargs):
        output = real_format(*args, **kwargs)
        final.append(output)
        return output

    with patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(coset_reason, "project_owned_projected_coset_reason", lambda rows, model, owners: (rows, owners, ())), patch.object(hopf_reason, "project_owned_hopf_conclusion_reason", lambda rows, model, owners: (rows, owners, ())), \
         patch.object(previous, "project_owned_representative_alias", observe_previous), \
         patch.object(candidate, "project_owned_representative_conclusion_reason", observe_reason), \
         patch.object(layout, "format_complete_proof_sentences", observe_format):
        response = client.get(route)
    assert response.status_code == 200
    record, = seen
    assert len(final) == 1 and final[0] is record["reason_output"]
    return record, response.get_data(as_text=True)


@pytest.fixture(scope="module")
def actual():
    app = create_app()
    app.config.update(TESTING=True)
    from tests.test_phase183_r6b10b_representative_alias import capture_actual

    with app.test_client() as client, patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(coset_reason, "project_owned_projected_coset_reason", lambda rows, model, owners: (rows, owners, ())), patch.object(hopf_reason, "project_owned_hopf_conclusion_reason", lambda rows, model, owners: (rows, owners, ())):
        record, before = capture_actual(client)
        trial, after = capture_actual_reason(client, LEMMA)
        response = client.get(LEMMA)
        assert response.status_code == 200 and response.get_data(as_text=True) == after
    assert trial["rep_output"] == record["rep_output"]
    assert trial["rep_owners"] == record["rep_owners"]
    assert trial["rep_edits"] == record["rep_edits"]
    return record, before, trial, after


def test_one_checked_final_edit(actual):
    record, _, trial, _ = actual
    rows, model, owners, edits = (record[k] for k in ("rep_output", "model", "rep_owners", "rep_edits"))
    old_rows, old_owners, old_model = list(rows), dict(owners), model_snapshot(model)
    output, updated, changes = candidate.project_owned_representative_conclusion_reason(rows, model, owners, edits)
    change, = changes
    assert change._asdict() == EXPECTED
    assert output == expected_r6b11a_format(rows)
    assert (rows, owners, model_snapshot(model)) == (old_rows, old_owners, old_model)
    assert len(output) == len(rows)
    assert [i for i, (a, b) in enumerate(zip(rows, output)) if a != b] == [change.position]
    assert set(updated) == set(owners)
    assert {p: k for p, (_, k) in group_emission_owners(updated, output).items()} == {
        p: k for p, (_, k) in group_emission_owners(owners, rows).items()}
    assert (output, updated, changes) == (trial["reason_output"], trial["reason_owners"], trial["reason_edits"])
    assert candidate.project_owned_representative_conclusion_reason(output, model, updated, edits) == (output, updated, ())


@pytest.mark.parametrize("defect", [
    "no_alias_edits", "missing_owner", "wrong_heading", "altered_witness",
    "partial", "open_goals", "unreplayed_identification", "unreplayed_singleton",
    "unreplayed_positive", "unreplayed_low", "missing_cor_body", "wrong_add_body",
])
def test_unsupported_reason_leaves_original(actual, defect, monkeypatch):
    record, _, _, _ = actual
    rows, model, owners, edits = (record[k] for k in ("rep_output", "model", "rep_owners", "rep_edits"))
    rows, owners = list(rows), dict(owners)
    change = next(e for e in edits if len(e.keys) == 5 and e.keys[-1] in model.root_indices)
    identified, zero, _, _, _ = change.keys
    snap = model_snapshot(model)
    singleton = next(k for k in snap["parents"][identified]
                     if snap["proof_signature"][k]["conclusion_type"] == "ProjectedBracketSingleton")
    if defect == "no_alias_edits":
        edits = ()
    elif defect == "missing_owner":
        del owners[singleton]
    elif defect == "wrong_heading":
        pos = rows.index("### (2) の証明")
        rows[pos] = "### (9) の証明"
    elif defect == "altered_witness":
        pos = owners[singleton][0]
        _, keys = group_emission_owners(owners, rows)[pos]
        rows[pos] = rows[pos].replace("=1$", "=2$")
        assert rows[pos] != owners[singleton][1]
        for k in keys:
            owners[k] = MergedEmissionOwner(pos, rows[pos], keys)
    elif defect == "partial":
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif defect == "open_goals":
        model = replace(model, open_goals=(object(),))
    elif defect.startswith("unreplayed_"):
        key = {
            "unreplayed_identification": identified,
            "unreplayed_singleton": singleton,
            "unreplayed_positive": snap["parents"][zero][0],
            "unreplayed_low": snap["parents"][zero][1],
        }[defect]
        real = candidate.replayable_inference
        step = model.steps[key]
        monkeypatch.setattr(candidate, "replayable_inference", lambda expr, actual_step:
                            actual_step is not step and real(expr, actual_step))
    elif defect in ("missing_cor_body", "wrong_add_body"):
        number = 10 if defect == "missing_cor_body" else 6
        body = () if number == 10 else ("not the cited statement",)
        model = replace(model, citations=tuple(replace(c, statement_bodies=body)
                                               if c.number == number else c for c in model.citations))
    output, updated, result = candidate.project_owned_representative_conclusion_reason(rows, model, owners, edits)
    assert output is rows and updated is owners and result == ()


def test_shared_layout_r1_period_split_and_r2_single_row(actual):
    from web_group_proof_common import _build_group_proof_rendered_lines

    record, _, _, _ = actual
    before = "\n".join(record["rep_output"]).rstrip() + "\n"
    first = dict(EXPECTED, after=R1_AFTER)
    second = EXPECTED
    assert first["before"] == second["before"]
    assert first["after"].split("$")[1::2] == second["after"].split("$")[1::2]
    assert before.count(first["before"]) == 1
    base = _build_group_proof_rendered_lines(before)
    r1 = _build_group_proof_rendered_lines(before.replace(first["before"], first["after"], 1))
    r2 = _build_group_proof_rendered_lines(before.replace(second["before"], second["after"], 1))
    assert (len(base), len(r1), len(r2)) == (73, 74, 73)
    changed = [i for i, (a, b) in enumerate(zip(base, r2)) if a != b]
    assert len(changed) == 1
    pos = changed[0]
    assert base[:pos] == r1[:pos] == r2[:pos]
    assert base[pos+1:] == r1[pos+2:] == r2[pos+1:]
    assert r1[pos+1].prefix == "よって "
    assert [seg.value for seg in r2[pos].segments if seg.kind == "inline_math"] == second["after"].split("$")[1::2]


def test_real_candidate_dom(actual):
    from tests.test_phase183_r2_web_layout import ProofDOM
    _, before, trial, after = actual
    edit, = trial["reason_edits"]
    p1, p2 = (ProofDOM(page, "statement-proof-rendered-lines") for page in (before, after))
    assert len(p1.rows) == len(p2.rows) == 73
    assert len(p1.math) == 199 and len(p2.math) == 206
    assert p1.ids == p2.ids and p1.hrefs == p2.hrefs
    diffs = [i for i, (a, b) in enumerate(zip(p1.rows, p2.rows)) if a != b]
    assert len(diffs) == 1, diffs
    diff = diffs[0]
    separators = [i for i, row in enumerate(p1.rows) if row[0][:2] == ("start", "hr")]
    assert len(separators) == 1 and separators == [
        i for i, row in enumerate(p2.rows) if row[0][:2] == ("start", "hr")]
    separator = separators[0]
    assert [dict(event[2])["data-latex"] for event in p1.rows[diff]
            if event[0] == "start" and "data-latex" in dict(event[2])] == edit.before.split("$")[1::2]
    assert diff < separator and p1.rows[separator:] == p2.rows[separator:]
    math = [dict(event[2])["data-latex"] for event in p2.rows[diff]
            if event[0] == "start" and "data-latex" in dict(event[2])]
    assert math == edit.after.split("$")[1::2]
    for boundary in ('<div id="statement-proof-rendered-lines"', '<details id="statement-trace">'):
        assert before.count(boundary) == after.count(boundary) == 1
    assert before.split('<div id="statement-proof-rendered-lines"', 1)[0] == after.split('<div id="statement-proof-rendered-lines"', 1)[0]
    assert before.split('<details id="statement-trace">', 1)[1] == after.split('<details id="statement-trace">', 1)[1]


@pytest.mark.parametrize("route", ["/?n=2&k=1", "/?n=9&k=7"])
def test_group_display_unchanged(route):
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client:
        with patch.object(candidate, "project_owned_representative_conclusion_reason",
                          lambda rows, model, owners, alias_edits: (rows, owners, ())):
            baseline = client.get(route)
        trial, after = capture_actual_reason(client, route)
        direct = client.get(route)
    assert baseline.status_code == direct.status_code == 200
    assert baseline.get_data(as_text=True) == direct.get_data(as_text=True) == after
    assert trial["reason_output"] is trial["rep_output"]
    assert trial["reason_owners"] is trial["rep_owners"] and trial["reason_edits"] == ()
