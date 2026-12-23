"""Representative alias candidate at the real final R6B10A owned boundary."""
from dataclasses import replace
import re
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
import phase183_r6b10b_representative_alias as candidate
import phase183_r6b11b_hopf_conclusion_reason as hopf_reason
import phase183_r6b11c_projected_coset_reason as coset_reason
import phase183_r6b12a_low_dimensional_case_narrative as low_case
import phase183_r6b11d_exactness_conclusion_narrative as exactness_conclusion
from web_app import create_app

LEMMA = "/statements?chapter=5&statement=lemma-5-2"
EXPECTED = ((82,
  (59, 60),
  '$B\\ne\\varnothing$ であり, 仮定および[R10]を用いて, $i>3$ のとき, $Eα \\circ \\eta_{i + 1}\\in B$.',
  '$B\\ne\\varnothing$ であり, $x=Eα \\circ \\eta_{i + 1}$ とおくと, 仮定および[R10]を用いて, $i>3$ のとき, $x\\in B$.',
  1,
  True),
 (86,
  (66, 67, 68),
  '[R11]を用いて, $1\\le i\\le3$ のとき, $0\\in B$ であり, $Eα \\circ \\eta_{i + 1} = 0$ であるから, $Eα \\circ \\eta_{i + '
  '1}\\in B$.',
  '[R11]を用いて, $1\\le i\\le3$ のとき, $0\\in B$ であり, $x = 0$ であるから, $x\\in B$.',
  2,
  False),
 (88,
  (69, 70),
  'いずれの場合も $Eα \\circ \\eta_{i + 1}\\in B$ であるから, $\\eta_{3} \\circ \\left(-\\left(Eα \\circ \\eta_{i + '
  '1}\\right)\\right)\\in \\eta_{3}\\circ\\left(-B\\right)$.',
  'いずれの場合も $x\\in B$ であるから, $\\eta_{3} \\circ \\left(-x\\right)\\in \\eta_{3}\\circ\\left(-B\\right)$.',
  2,
  False),
 (96,
  (82, 85, 86, 87, 88),
  '[R6], [R10]および既に示した各場合の結果より, いずれの場合も $2\\left(Eα \\circ \\eta_{i + 1}\\right) = 0$ であるから, $-\\left(Eα '
  '\\circ \\eta_{i + 1}\\right) = Eα \\circ \\eta_{i + 1}$ となり, 符号を解消して, $2\\beta = \\eta_{3} \\circ '
  '\\left(-\\left(Eα \\circ \\eta_{i + 1}\\right)\\right) = \\eta_{3} \\circ Eα \\circ \\eta_{i + 1}$.',
  '[R6], [R10]および既に示した各場合の結果より, いずれの場合も $2x = 0$ であるから, $-x = x$ となり, 符号を解消して, $2\\beta = \\eta_{3} \\circ '
  '\\left(-x\\right) = \\eta_{3} \\circ Eα \\circ \\eta_{i + 1}$.',
  4,
  False),
 (102,
  (120, 139, 140, 142, 144),
  '既に示した $2\\left(Eα \\circ \\eta_{i + 1}\\right) = 0$ を用い, (2) および[R6]より, $4\\beta = '
  '2\\left(2\\beta\\right) = 2\\left(\\eta_{3} \\circ Eα \\circ \\eta_{i + 1}\\right) = \\eta_{3} \\circ '
  '\\left(2\\left(Eα \\circ \\eta_{i + 1}\\right)\\right) = 0$.',
  '(2) の証明で得た $2x = 0$ を用い, (2) および[R6]より, $4\\beta = 2\\left(2\\beta\\right) = 2\\left(\\eta_{3} \\circ '
  'x\\right) = \\eta_{3} \\circ \\left(2x\\right) = 0$.',
  3,
  False))


def expected_r6b10b_sentence(sentence):
    return next((after for _, _, before, after, _, _ in EXPECTED if sentence == before), sentence)


def expected_r6b10b_format(rows):
    result = list(rows)
    for position, _, before, after, _, _ in EXPECTED:
        assert result[position] == before
        result[position] = after
    return result


def expected_r6b10b_previous_body(prose):
    rows = prose.splitlines()
    for _, _, before, after, _, _ in EXPECTED:
        at, = [i for i, row in enumerate(rows) if row == after]
        rows[at] = before
    return "\n".join(rows)


def expected_r6b10b_math_counter(counter, *, with_citations=False):
    result = counter.copy()
    def key(row):
        prefix, suffix = row.split("$", 1)
        return (tuple(int(n) for n in re.findall(r"\[R(\d+)\]", prefix)), "$" + suffix) if with_citations else "$" + suffix
    for _, _, before, after, _, _ in EXPECTED:
        remove = key(before)
        assert result[remove] > 0
        result[remove] -= 1
        if not result[remove]:
            del result[remove]
        result[key(after)] += 1
    return result


def capture_actual(client):
    from phase171_r20r13_eta_sentence_layout import projection as layout
    import phase183_r6b10a_bracket_alias as previous
    import phase183_r6b11a_representative_conclusion_reason as later

    real_previous = previous.project_owned_bracket_alias
    real_rep = candidate.project_owned_representative_alias
    real_format = layout.format_complete_proof_sentences
    prior, seen, final = [], [], []

    def observe_previous(rows, model, owners):
        output, updated, edits = real_previous(rows, model, owners)
        prior.append((output, model, updated))
        return output, updated, edits

    def observe_rep(rows, model, owners):
        assert len(prior) == 1 and all(x is y for x,y in zip(prior[0], (rows, model, owners)))
        saved = list(rows), dict(owners), model.steps, model.citations, model.root_indices
        output, updated, edits = real_rep(rows, model, owners)
        assert (rows, owners, model.steps, model.citations, model.root_indices) == saved
        seen.append(dict(alias_output=rows, model=model, alias_owners=owners, rep_output=output,
                         rep_owners=updated, rep_edits=edits))
        return output, updated, edits

    def observe_format(*args, **kwargs):
        output = real_format(*args, **kwargs)
        final.append(output)
        return output

    with patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(coset_reason, "project_owned_projected_coset_reason", lambda rows, model, owners: (rows, owners, ())), patch.object(hopf_reason, "project_owned_hopf_conclusion_reason", lambda rows, model, owners: (rows, owners, ())), \
         patch.object(previous, "project_owned_bracket_alias", observe_previous), \
         patch.object(candidate, "project_owned_representative_alias", observe_rep), \
         patch.object(later, "project_owned_representative_conclusion_reason",
                      lambda rows, model, owners, alias_edits: (rows, owners, ())), \
         patch.object(layout, "format_complete_proof_sentences", observe_format):
        response = client.get(LEMMA)
    assert response.status_code == 200
    record, = seen
    assert len(final) == 1 and final[0] is record["rep_output"]
    assert final[0] == expected_r6b10b_format(record["alias_output"])
    return record, response.get_data(as_text=True)


@pytest.fixture(scope="module")
def case():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client:
        record, page = capture_actual(client)
    return record, page


def test_checked_representative_alias_and_ownership(case):
    record, _ = case
    rows, model, owners = record["alias_output"], record["model"], record["alias_owners"]
    saved = list(rows), dict(owners), model.steps, model.citations, model.root_indices
    new, updated, edits = candidate.project_owned_representative_alias(rows, model, owners)
    assert (new, updated, edits) == (record["rep_output"], record["rep_owners"], record["rep_edits"])
    assert (rows, owners, model.steps, model.citations, model.root_indices) == saved
    assert tuple((e.position, e.keys, e.before, e.after, e.occurrences, e.defines_alias) for e in edits) == EXPECTED
    assert len(edits) == 5 and sum(e.occurrences for e in edits) == 12
    assert sum(e.defines_alias for e in edits) == 1
    assert set(owners) == set(updated)
    old_groups, new_groups = group_emission_owners(owners, rows), group_emission_owners(updated, new)
    assert {p:k for p,(_,k) in old_groups.items()} == {p:k for p,(_,k) in new_groups.items()}
    assert len(rows) == len(new)
    assert [i for i,(a,b) in enumerate(zip(rows,new)) if a!=b] == [e.position for e in edits]
    assert edits[-2].keys[-1] == model.root_indices[1]
    assert edits[-2].after.endswith(r'= \eta_{3} \circ Eα \circ \eta_{i + 1}$.')
    assert edits[-1].after.startswith("(2) の証明で得た $2x = 0$")
    assert candidate.project_owned_representative_alias(new, model, updated) == (new, updated, ())


@pytest.mark.parametrize("defect", ["missing_owner", "wrong_count", "alias_collision", "partial",
                                    "open_goals", "wrong_heading", "replay_root", "replay_cross",
                                    "unowned_occurrence", "wrong_B_definition", "root_changed"])
def test_unverified_representative_alias_is_rejected(case, defect, monkeypatch):
    record, _ = case
    rows, model, owners = list(record["alias_output"]), record["model"], dict(record["alias_owners"])
    edits = record["rep_edits"]
    first = edits[0]
    if defect == "missing_owner":
        del owners[first.keys[-1]]
    elif defect == "wrong_count":
        rows[first.position] += "$" + first.before.split("$")[-2] + "$"
        for key in first.keys:
            owners[key] = MergedEmissionOwner(first.position, rows[first.position], first.keys)
    elif defect == "alias_collision":
        rows[rows.index("証明")-1] = "$x$"
    elif defect == "partial":
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif defect == "open_goals":
        model = replace(model, open_goals=(object(),))
    elif defect == "wrong_heading":
        rows[rows.index("### (3) の証明")] = "### (9) の証明"
    elif defect in ("replay_root", "replay_cross"):
        real = candidate.replayable_inference
        key = edits[-2].keys[-1] if defect == "replay_root" else edits[-1].keys[0]
        stopped = model.steps[key]
        monkeypatch.setattr(candidate, "replayable_inference",
                            lambda expr, step: step is not stopped and real(expr, step))
    elif defect == "unowned_occurrence":
        rows[first.position-1] = first.before
    elif defect == "wrong_B_definition":
        pos = first.position-2
        _, keys = group_emission_owners(owners, rows)[pos]
        rows[pos] = rows[pos].replace("$B=", "$C=", 1)
        for key in keys:
            owners[key] = MergedEmissionOwner(pos, rows[pos], keys)
    elif defect == "root_changed":
        edit = edits[-2]
        rows[edit.position] = edit.before.replace(r"2\beta =", r"3\beta =", 1)
        for key in edit.keys:
            owners[key] = MergedEmissionOwner(edit.position, rows[edit.position], edit.keys)
    result, updated, rejected = candidate.project_owned_representative_alias(rows, model, owners)
    assert result is rows and updated is owners and rejected == ()


def test_candidate_real_dom(case):
    from tests.test_phase183_r2_web_layout import ProofDOM
    import phase183_r6b11a_representative_conclusion_reason as later
    record, candidate_page = case
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client, patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(coset_reason, "project_owned_projected_coset_reason", lambda rows, model, owners: (rows, owners, ())), patch.object(hopf_reason, "project_owned_hopf_conclusion_reason", lambda rows, model, owners: (rows, owners, ())), patch.object(
            later, "project_owned_representative_conclusion_reason",
            lambda rows, model, owners, alias_edits: (rows, owners, ())):
        with patch.object(candidate, "project_owned_representative_alias", lambda rows, model, owners: (rows, owners, ())):
            old = client.get(LEMMA)
        actual = client.get(LEMMA)
    assert old.status_code == actual.status_code == 200
    before = old.get_data(as_text=True)
    assert actual.get_data(as_text=True) == candidate_page
    p1 = ProofDOM(before, "statement-proof-rendered-lines")
    p2 = ProofDOM(candidate_page, "statement-proof-rendered-lines")
    assert len(p1.rows) == len(p2.rows) == 73
    assert sorted(p1.ids) == sorted(p2.ids) and p1.hrefs == p2.hrefs
    assert len(p1.math) == 198 and len(p2.math) == 199
    diff = [i for i,(a,b) in enumerate(zip(p1.rows,p2.rows)) if a != b]
    separator, = [i for i,row in enumerate(p1.rows) if row[0][:2] == ("start", "hr")]
    assert len(diff) == 5 and all(i < separator for i in diff)
    assert p1.rows[separator:] == p2.rows[separator:]
    for i,edit in zip(diff,record["rep_edits"]):
        maths = [dict(e[2])["data-latex"] for e in p2.rows[i]
                 if e[0]=="start" and "data-latex" in dict(e[2])]
        assert maths == edit.after.split("$")[1::2]
