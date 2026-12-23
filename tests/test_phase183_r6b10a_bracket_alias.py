"""R6B10A candidate tests at the actual final owned proof boundary."""
from dataclasses import replace
import re
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
import phase183_r6b10a_bracket_alias as candidate
import phase183_r6b10b_representative_alias as representative
import phase183_r6b11b_hopf_conclusion_reason as hopf_reason
import phase183_r6b11c_projected_coset_reason as coset_reason
import phase183_r6b12a_low_dimensional_case_narrative as low_case
import phase183_r6b11d_exactness_conclusion_narrative as exactness_conclusion
from web_app import create_app

LEMMA = "/statements?chapter=5&statement=lemma-5-2"
EXPECTED = ((80,
  (55, 56, 57),
  '(1) の証明で得た $\\left(2\\iota_{3}\\right) \\circ α = 0$ を用い, 仮定および[R6]より, $\\beta \\circ \\left(2\\iota_{i + '
  '2}\\right) = 2\\beta$ であり, 仮定および[R9]を用いて, $2\\beta\\in \\eta_{3}\\circ\\left(E\\{2\\iota_{3}, α, '
  '2\\iota_{i}\\}\\right)$ となるから, [R8]より, $2\\beta\\in \\eta_{3}\\circ\\left(-\\{2\\iota_{4}, Eα, 2\\iota_{i '
  '+ 1}\\}_{1}\\right)$.',
  '$B=\\{2\\iota_{4}, Eα, 2\\iota_{i + 1}\\}_{1}$ とおくと, (1) の証明で得た $\\left(2\\iota_{3}\\right) \\circ α = 0$ '
  'を用い, 仮定および[R6]より, $\\beta \\circ \\left(2\\iota_{i + 2}\\right) = 2\\beta$ であり, 仮定および[R9]を用いて, '
  '$2\\beta\\in \\eta_{3}\\circ\\left(E\\{2\\iota_{3}, α, 2\\iota_{i}\\}\\right)$ となるから, [R8]より, '
  '$2\\beta\\in \\eta_{3}\\circ\\left(-B\\right)$.',
  1,
  True),
 (82,
  (59, 60),
  '$\\{2\\iota_{4}, Eα, 2\\iota_{i + 1}\\}_{1}\\ne\\varnothing$ であり, 仮定および[R10]を用いて, $i>3$ のとき, $Eα \\circ '
  '\\eta_{i + 1}\\in \\{2\\iota_{4}, Eα, 2\\iota_{i + 1}\\}_{1}$.',
  '$B\\ne\\varnothing$ であり, 仮定および[R10]を用いて, $i>3$ のとき, $Eα \\circ \\eta_{i + 1}\\in B$.',
  2,
  False),
 (86,
  (66, 67, 68),
  '[R11]を用いて, $1\\le i\\le3$ のとき, $0\\in \\{2\\iota_{4}, Eα, 2\\iota_{i + 1}\\}_{1}$ であり, $Eα \\circ '
  '\\eta_{i + 1} = 0$ であるから, $Eα \\circ \\eta_{i + 1}\\in \\{2\\iota_{4}, Eα, 2\\iota_{i + 1}\\}_{1}$.',
  '[R11]を用いて, $1\\le i\\le3$ のとき, $0\\in B$ であり, $Eα \\circ \\eta_{i + 1} = 0$ であるから, $Eα \\circ \\eta_{i + '
  '1}\\in B$.',
  2,
  False),
 (88,
  (69, 70),
  'いずれの場合も $Eα \\circ \\eta_{i + 1}\\in \\{2\\iota_{4}, Eα, 2\\iota_{i + 1}\\}_{1}$ であるから, $\\eta_{3} \\circ '
  '\\left(-\\left(Eα \\circ \\eta_{i + 1}\\right)\\right)\\in \\eta_{3}\\circ\\left(-\\{2\\iota_{4}, Eα, '
  '2\\iota_{i + 1}\\}_{1}\\right)$.',
  'いずれの場合も $Eα \\circ \\eta_{i + 1}\\in B$ であるから, $\\eta_{3} \\circ \\left(-\\left(Eα \\circ \\eta_{i + '
  '1}\\right)\\right)\\in \\eta_{3}\\circ\\left(-B\\right)$.',
  2,
  False),
 (90,
  (72,),
  '[R6], [R12]を用いて, $\\operatorname{Ind}\\left(\\eta_{3}\\circ\\left(-\\{2\\iota_{4}, Eα, 2\\iota_{i + '
  '1}\\}_{1}\\right)\\right)=\\{\\eta_{3} \\circ γ \\circ \\left(2\\iota_{i + 2}\\right)\\mid γ\\in \\pi_{i '
  '+ 2}(S^{4})\\}+\\{\\eta_{3} \\circ \\left(2\\iota_{4}\\right) \\circ Eδ\\mid δ\\in \\pi_{i + '
  '1}(S^{3})\\}$.',
  '[R6], [R12]を用いて, $\\operatorname{Ind}\\left(\\eta_{3}\\circ\\left(-B\\right)\\right)=\\{\\eta_{3} \\circ '
  'γ \\circ \\left(2\\iota_{i + 2}\\right)\\mid γ\\in \\pi_{i + 2}(S^{4})\\}+\\{\\eta_{3} \\circ '
  '\\left(2\\iota_{4}\\right) \\circ Eδ\\mid δ\\in \\pi_{i + 1}(S^{3})\\}$.',
  1,
  False),
 (94,
  (80, 81),
  '既に示した $\\eta_{3} \\circ \\left(2\\iota_{4}\\right) = 0$ より, 任意の $δ\\in \\pi_{i + 1}(S^{3})$ に対し, '
  '$\\eta_{3} \\circ \\left(2\\iota_{4}\\right) \\circ Eδ = 0$ であるから, 二つの不定性部分群はいずれも零となり, '
  '$\\left|\\eta_{3}\\circ\\left(-\\{2\\iota_{4}, Eα, 2\\iota_{i + 1}\\}_{1}\\right)\\right|=1$.',
  '既に示した $\\eta_{3} \\circ \\left(2\\iota_{4}\\right) = 0$ より, 任意の $δ\\in \\pi_{i + 1}(S^{3})$ に対し, '
  '$\\eta_{3} \\circ \\left(2\\iota_{4}\\right) \\circ Eδ = 0$ であるから, 二つの不定性部分群はいずれも零となり, '
  '$\\left|\\eta_{3}\\circ\\left(-B\\right)\\right|=1$.',
  1,
  False))


def expected_r6b10a_sentence(sentence):
    return next((after for _, _, before, after, _, _ in EXPECTED if sentence == before), sentence)


def expected_r6b10a_format(rows):
    result = list(rows)
    for position, _, before, after, _, _ in EXPECTED:
        assert result[position] == before
        result[position] = after
    return result


def expected_r6b10a_previous_body(prose):
    rows = prose.splitlines()
    for _, _, before, after, _, _ in EXPECTED:
        at, = [i for i, row in enumerate(rows) if row == after]
        rows[at] = before
    return "\n".join(rows)


def expected_r6b10a_math_counter(counter, *, with_citations=False):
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
    import phase183_r6b7_bracket_narrative as previous

    real_previous = previous.project_owned_bracket_narrative
    real_alias = candidate.project_owned_bracket_alias
    real_format = layout.format_complete_proof_sentences
    prior, seen, final = [], [], []

    def observe_previous(rows, model, owners):
        output, updated, edits = real_previous(rows, model, owners)
        prior.append((output, model, updated))
        return output, updated, edits

    def observe_alias(rows, model, owners):
        assert len(prior) == 1 and all(x is y for x,y in zip(prior[0], (rows, model, owners)))
        saved = list(rows), dict(owners), model.steps, model.citations
        output, updated, edits = real_alias(rows, model, owners)
        assert (rows, owners, model.steps, model.citations) == saved
        seen.append(dict(output=rows, model=model, updated=owners, alias_output=output,
                         alias_owners=updated, alias_edits=edits))
        return output, updated, edits

    def observe_format(*args, **kwargs):
        output = real_format(*args, **kwargs)
        final.append(output)
        return output

    with patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(coset_reason, "project_owned_projected_coset_reason", lambda rows, model, owners: (rows, owners, ())), patch.object(hopf_reason, "project_owned_hopf_conclusion_reason", lambda rows, model, owners: (rows, owners, ())), \
         patch.object(previous, "project_owned_bracket_narrative", observe_previous), \
         patch.object(candidate, "project_owned_bracket_alias", observe_alias), \
         patch.object(layout, "format_complete_proof_sentences", observe_format), \
         patch.object(representative, "project_owned_representative_alias", lambda rows, model, owners: (rows, owners, ())):
        response = client.get(LEMMA)
    assert response.status_code == 200
    record, = seen
    assert len(final) == 1 and final[0] is record["alias_output"]
    assert final[0] == expected_r6b10a_format(record["output"])
    return record, response.get_data(as_text=True)


@pytest.fixture(scope="module")
def case():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client:
        record, page = capture_actual(client)
    return record, page


def test_checked_abbreviation_and_ownership(case):
    record, _ = case
    rows, model, owners = record["output"], record["model"], record["updated"]
    saved = list(rows), dict(owners), model.steps, model.citations
    new, updated, edits = candidate.project_owned_bracket_alias(rows, model, owners)
    assert (new, updated, edits) == (record["alias_output"], record["alias_owners"], record["alias_edits"])
    assert (rows, owners, model.steps, model.citations) == saved
    assert tuple((e.position, e.keys, e.before, e.after, e.occurrences, e.defines_alias) for e in edits) == EXPECTED
    assert len(edits) == 6 and sum(e.occurrences for e in edits) == 9
    assert sum(e.defines_alias for e in edits) == 1
    assert set(owners) == set(updated)
    old_groups, new_groups = group_emission_owners(owners, rows), group_emission_owners(updated, new)
    assert {p:k for p,(_,k) in old_groups.items()} == {p:k for p,(_,k) in new_groups.items()}
    assert [i for i,(a,b) in enumerate(zip(rows,new)) if a!=b] == [e.position for e in edits]
    assert candidate.project_owned_bracket_alias(new, model, updated) == (new, updated, ())


@pytest.mark.parametrize("defect",["missing_owner","wrong_count","alias_collision","partial",
                                  "open_goals","wrong_heading","replay","unowned_occurrence"])
def test_unverified_abbreviation_is_rejected(case, defect, monkeypatch):
    record, _ = case
    rows, model, owners = list(record["output"]), record["model"], dict(record["updated"])
    first = record["alias_edits"][0]
    if defect == "missing_owner":
        del owners[first.keys[-1]]
    elif defect == "wrong_count":
        rows[first.position] += "$" + rows[first.position].split("$")[-2] + "$"
        for key in first.keys:
            owners[key] = MergedEmissionOwner(first.position, rows[first.position], first.keys)
    elif defect == "alias_collision":
        rows[rows.index("証明")-1] = "$B$"
    elif defect == "partial":
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif defect == "open_goals":
        model = replace(model, open_goals=(object(),))
    elif defect == "wrong_heading":
        rows[rows.index("### (2) の証明")] = "### (9) の証明"
    elif defect == "replay":
        real = candidate.replayable_inference
        stopped = model.steps[first.keys[-1]]
        monkeypatch.setattr(candidate, "replayable_inference",
                            lambda expr, step: step is not stopped and real(expr, step))
    elif defect == "unowned_occurrence":
        rows[first.position-1] = first.before
    result, updated, edits = candidate.project_owned_bracket_alias(rows, model, owners)
    assert result is rows and updated is owners and edits == ()


def test_candidate_real_dom(case):
    from tests.test_phase183_r2_web_layout import ProofDOM
    record, candidate_page = case
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client, patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(coset_reason, "project_owned_projected_coset_reason", lambda rows, model, owners: (rows, owners, ())), patch.object(hopf_reason, "project_owned_hopf_conclusion_reason", lambda rows, model, owners: (rows, owners, ())), patch.object(representative, "project_owned_representative_alias", lambda rows, model, owners: (rows, owners, ())):
        with patch.object(candidate, "project_owned_bracket_alias", lambda rows, model, owners: (rows, owners, ())):
            old = client.get(LEMMA)
        actual = client.get(LEMMA)
    assert old.status_code == actual.status_code == 200
    before = old.get_data(as_text=True)
    assert actual.get_data(as_text=True) == candidate_page
    p1 = ProofDOM(before,"statement-proof-rendered-lines")
    p2 = ProofDOM(candidate_page,"statement-proof-rendered-lines")
    assert len(p1.rows) == len(p2.rows) == 73
    assert sorted(p1.ids) == sorted(p2.ids) and p1.hrefs == p2.hrefs
    diff = [i for i,(a,b) in enumerate(zip(p1.rows,p2.rows)) if a != b]
    assert len(diff) == 6
    for i,edit in zip(diff,record["alias_edits"]):
        maths = [dict(e[2])["data-latex"] for e in p2.rows[i]
                 if e[0]=="start" and "data-latex" in dict(e[2])]
        assert maths == edit.after.split("$")[1::2]
