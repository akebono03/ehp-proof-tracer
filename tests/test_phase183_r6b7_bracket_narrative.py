"""Actual R6B7 production connection and checked bracket narrative rejection cases."""
from dataclasses import replace
from unittest.mock import patch
import re

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
import phase183_r6b7_bracket_narrative as candidate
import phase183_r6b10a_bracket_alias as alias
import phase183_r6b11b_hopf_conclusion_reason as hopf_reason
import phase183_r6b12a_low_dimensional_case_narrative as low_case
import phase183_r6b11d_exactness_conclusion_narrative as exactness_conclusion
from web_app import create_app

LEMMA = "/statements?chapter=5&statement=lemma-5-2"
FAMILIES = ("symbolic_degree_suspensions", "degree_two_zero_conditions", "signed_bracket_transformation")


EXPECTED = ((('[R3]より, $E2\\iota_{i} = 2\\iota_{i + 1}$.', '[R3]を用いて, $E^{2}2\\iota_{i} = 2\\iota_{i + 2}$.'),
  '[R3]より, $E2\\iota_{i} = 2\\iota_{i + 1}$, $E^{2}2\\iota_{i} = 2\\iota_{i + 2}$.',
  (39, 40),
  (76, 78)),
 (('[R6]および既に示した零等式より, $\\eta_{3} \\circ \\left(2\\iota_{4}\\right) = 2\\eta_{3} = 0$.',
   '仮定および[R6]より, $α \\circ \\left(2\\iota_{i}\\right) = 2α = 0$.'),
  '[R6]および(1) の証明で得た零等式より, $\\eta_{3} \\circ \\left(2\\iota_{4}\\right) = 2\\eta_{3} = 0$, 仮定および[R6]より, $α \\circ '
  '\\left(2\\iota_{i}\\right) = 2α = 0$.',
  (49, 50, 53, 54),
  (80, 82)),
 (('仮定および[R6]を用いて, $\\beta \\circ \\left(2\\iota_{i + 2}\\right) = 2\\beta$.',
   '仮定および[R9]を用いて, $2\\beta\\in \\eta_{3}\\circ\\left(E\\{2\\iota_{3}, α, 2\\iota_{i}\\}\\right)$.',
   '仮定および[R8]を用いて, $2\\beta\\in \\eta_{3}\\circ\\left(-\\{2\\iota_{4}, Eα, 2\\iota_{i + 1}\\}_{1}\\right)$.'),
  '(1) の証明で得た $\\left(2\\iota_{3}\\right) \\circ α = 0$ を用い, 仮定および[R6]より, $\\beta \\circ \\left(2\\iota_{i + '
  '2}\\right) = 2\\beta$ であり, 仮定および[R9]を用いて, $2\\beta\\in \\eta_{3}\\circ\\left(E\\{2\\iota_{3}, α, '
  '2\\iota_{i}\\}\\right)$ となるから, [R8]より, $2\\beta\\in \\eta_{3}\\circ\\left(-\\{2\\iota_{4}, Eα, 2\\iota_{i + '
  '1}\\}_{1}\\right)$.',
  (55, 56, 57),
  (84, 86, 88)))
DOM_COUNTS = (73, 197, 117, 26)

def expected_r6b7_format(rows):
    """Apply only independent reviewed R6B7 intervals to R6B6 rows."""
    result = list(rows)
    for before, after, _, _ in EXPECTED:
        at, = [i for i, text in enumerate(result) if text == before[0]]
        span = [line for text in before for line in (text, "")][:-1]
        assert result[at:at+len(span)] == span
        result[at:at+len(span)] = [after]
    return result


def expected_r6b7_math_counter(counter, *, with_citations=False):
    """Replace exact old math-and-reason keys, preserving citation labels."""
    result = counter.copy()
    def key(row):
        prefix, suffix = row.split("$", 1)
        return (tuple(int(n) for n in re.findall(r"\[R(\d+)\]", prefix)), "$" + suffix) if with_citations else "$" + suffix
    for before, after, _, _ in EXPECTED:
        for row in before:
            remove = key(row)
            assert result[remove] > 0, remove
            result[remove] -= 1
            if not result[remove]:
                del result[remove]
        result[key(after)] += 1
    return result


def expected_r6b7_previous_body(prose):
    """Reverse only independently approved public sentences for earlier display contracts."""
    rows = prose.splitlines()
    for before, after, _, _ in EXPECTED:
        at, = [i for i, text in enumerate(rows) if text == after]
        span = [line for text in before for line in (text, "")][:-1]
        rows[at:at+1] = span
    return "\n".join(rows)


@pytest.fixture(scope="module")
def case():
    from tests.test_phase183_r2_web_layout import ProofDOM, _reference_boundary
    from phase171_r20r13_eta_sentence_layout import projection as layout
    import phase183_r6b6_hopf_narrative as previous

    app = create_app()
    app.config.update(TESTING=True)
    real_previous = previous.project_owned_hopf_narrative
    real_candidate = candidate.project_owned_bracket_narrative
    real_format = layout.format_complete_proof_sentences
    prior, seen, public = [], [], []
    def observe_previous(rows, model, owners):
        output, updated, edits = real_previous(rows, model, owners)
        prior.append((output, model, updated))
        return output, updated, edits
    def observe_candidate(rows, model, owners):
        assert len(prior) == 1 and all(x is y for x, y in zip(prior[0], (rows, model, owners)))
        saved = list(rows), dict(owners), model.steps, model.citations
        output, updated, edits = real_candidate(rows, model, owners)
        assert (rows, owners, model.steps, model.citations) == saved
        seen.append(dict(rows=rows, model=model, owners=owners, output=output, updated=updated, edits=edits))
        return output, updated, edits
    def observe_format(*args, **kwargs):
        output = real_format(*args, **kwargs)
        public.append(output)
        return output
    with patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(hopf_reason, "project_owned_hopf_conclusion_reason", lambda rows, model, owners: (rows, owners, ())), \
         patch.object(previous, "project_owned_hopf_narrative", observe_previous), \
         patch.object(candidate, "project_owned_bracket_narrative", observe_candidate), \
         patch.object(layout, "format_complete_proof_sentences", observe_format), \
         patch.object(alias, "project_owned_bracket_alias", lambda rows, model, owners: (rows, owners, ())):
        response = app.test_client().get(LEMMA)
    assert response.status_code == 200
    record, = seen
    rows, output, edits = record["rows"], record["output"], record["edits"]
    assert len(public) == 1 and public[0] is output
    assert [(tuple(rows[p] for p in e.positions), e.text, e.keys, e.positions) for e in edits] == list(EXPECTED)
    assert output == expected_r6b7_format(rows)
    dom = ProofDOM(response.get_data(as_text=True), "statement-proof-rendered-lines")
    sep, _ = _reference_boundary(dom.rows)
    assert (len(dom.rows), len(dom.math), len(dom.ids), sep) == DOM_COUNTS
    for _, sentence, _, _ in EXPECTED:
        formulae = sentence.split("$")[1::2]
        matched = [row for row in dom.rows[:sep] if [
            dict(event[2])["data-latex"] for event in row
            if event[0] == "start" and "data-latex" in dict(event[2])
        ] == formulae]
        assert len(matched) == 1
    return record


def test_actual_three_bracket_intervals_keep_exact_ownership(case):
    rows, model, owners = case["rows"], case["model"], case["owners"]
    saved = list(rows), dict(owners), model.steps, model.citations
    new, updated, edits = candidate.project_owned_bracket_narrative(rows, model, owners)
    assert (new, updated, edits) == (case["output"], case["updated"], case["edits"])
    assert (rows, owners, model.steps, model.citations) == saved
    assert set(updated) == set(owners) and tuple(e.family for e in edits) == FAMILIES
    groups = group_emission_owners(updated, new)
    for edit in edits:
        for key in edit.keys:
            assert isinstance(updated[key], MergedEmissionOwner)
            assert groups[updated[key].position] == (edit.text, edit.keys)
    old_start, old_end = rows.index("### (2) の証明"), rows.index("### (3) の証明")
    new_start, new_end = new.index("### (2) の証明"), new.index("### (3) の証明")
    assert rows[:old_start] == new[:new_start] and rows[old_end:] == new[new_end:]
    assert rows[old_start+15:old_end] == new[new_start+7:new_end]
    assert sum(bool(row.strip()) for row in rows[old_start+1:old_end]) == 15
    assert sum(bool(row.strip()) for row in new[new_start+1:new_end]) == 11
    assert "(1) の証明で得た" in edits[1].text and "(1) の証明で得た" in edits[2].text
    assert "仮定および[R6]" in edits[1].text and "仮定および[R9]" in edits[2].text
    assert tuple(e.keys for e in edits) == ((39, 40), (49, 50, 53, 54), (55, 56, 57))
    again, second, ledger = candidate.project_owned_bracket_narrative(new, model, updated)
    assert again is new and second is updated and ledger == ()


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("defect", ["missing", "wrong_text", "unowned_gap", "replay"])
def test_unverified_bracket_interval_is_not_merged(case, family, defect, monkeypatch):
    rows, model, owners = list(case["rows"]), case["model"], dict(case["owners"])
    edit = next(e for e in case["edits"] if e.family == family)
    pos, key = edit.positions[0], edit.keys[0]
    if defect == "missing":
        del owners[key]
    elif defect == "wrong_text":
        rows[pos] = "未検証. " + rows[pos]
        owners[key] = (pos, rows[pos])
    elif defect == "unowned_gap":
        rows[pos+1] = "unowned witness."
    elif defect == "replay":
        real = candidate.replayable_inference
        blocked = model.steps[key]
        monkeypatch.setattr(candidate, "replayable_inference",
                            lambda statement, step: step is not blocked and real(statement, step))
    saved = list(rows), dict(owners)
    output, updated, ledger = candidate.project_owned_bracket_narrative(rows, model, owners)
    assert not any(set(e.keys) & set(edit.keys) for e in ledger)
    assert set(updated) == set(owners) and (rows, owners) == saved


@pytest.mark.parametrize("number,family", [
    (3, "symbolic_degree_suspensions"), (6, "degree_two_zero_conditions"),
    (6, "signed_bracket_transformation"), (9, "signed_bracket_transformation"),
    (8, "signed_bracket_transformation"),
])
def test_missing_bound_source_body_blocks_edit(case, number, family):
    rows, model, owners = case["rows"], case["model"], case["owners"]
    altered = replace(model, citations=tuple(replace(c, statement_bodies=()) if c.number == number else c
                                             for c in model.citations))
    output, updated, edits = candidate.project_owned_bracket_narrative(rows, altered, owners)
    assert family not in [e.family for e in edits]
    assert set(updated) == set(owners)


@pytest.mark.parametrize("prior_key,family", [
    (16, "degree_two_zero_conditions"),
    (23, "signed_bracket_transformation"),
    (39, "signed_bracket_transformation"),
    (54, "signed_bracket_transformation"),
])
def test_prior_dependency_replay_required(case, prior_key, family, monkeypatch):
    rows, model, owners = case["rows"], case["model"], case["owners"]
    blocked = model.steps[prior_key]
    real = candidate.replayable_inference
    monkeypatch.setattr(candidate, "replayable_inference",
                        lambda statement, step: step is not blocked and real(statement, step))
    output, updated, edits = candidate.project_owned_bracket_narrative(rows, model, owners)
    assert family not in [e.family for e in edits]
    assert set(updated) == set(owners)


@pytest.mark.parametrize("prior_key,family", [
    (16, "degree_two_zero_conditions"),
    (23, "signed_bracket_transformation"),
])
def test_prior_zero_must_be_visibly_owned(case, prior_key, family):
    rows, model, owners = list(case["rows"]), case["model"], dict(case["owners"])
    entry = owners[prior_key]
    assert isinstance(entry, MergedEmissionOwner)
    rows[entry.position] = "既出とだけ記述."
    for key in entry.step_indices:
        owners[key] = MergedEmissionOwner(entry.position, rows[entry.position], entry.step_indices)
    output, updated, edits = candidate.project_owned_bracket_narrative(rows, model, owners)
    assert family not in [e.family for e in edits]
    assert set(updated) == set(owners)


def test_actual_candidate_dom(case):
    from tests.test_phase183_r2_web_layout import ProofDOM, _reference_boundary
    app = create_app()
    app.config.update(TESTING=True)
    client = app.test_client()
    # Isolate the R6B7 public boundary from the later R6B10A display-only pass.
    with patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(hopf_reason, "project_owned_hopf_conclusion_reason", lambda rows, model, owners: (rows, owners, ())), \
         patch.object(alias, "project_owned_bracket_alias", lambda rows, model, owners: (rows, owners, ())):
        with patch.object(candidate, "project_owned_bracket_narrative", lambda rows, model, owners: (rows, owners, ())):
            before_response = client.get(LEMMA)
        after_response = client.get(LEMMA)
    assert before_response.status_code == after_response.status_code == 200
    before, after = before_response.get_data(as_text=True), after_response.get_data(as_text=True)
    old = ProofDOM(before, "statement-proof-rendered-lines")
    new = ProofDOM(after, "statement-proof-rendered-lines")
    old_sep, _ = _reference_boundary(old.rows)
    new_sep, _ = _reference_boundary(new.rows)
    assert (len(old.rows), len(new.rows), old_sep, new_sep) == (77, 73, 30, 26)
    assert sorted(old.ids) == sorted(new.ids) and old.hrefs == new.hrefs
    assert old.rows[:7] == new.rows[:7] and old.rows[14:] == new.rows[10:]
    for edit, row in zip(case["edits"], new.rows[7:10]):
        maths = [dict(event[2])["data-latex"] for event in row if event[0] == "start"
                 and "data-latex" in dict(event[2])]
        assert maths == edit.text.split("$")[1::2]


@pytest.mark.parametrize("defect", ["heading", "roots", "partial", "open_goals", "all_replay"])
def test_invalid_scope_keeps_original_rows(case, defect, monkeypatch):
    rows, model, owners = list(case["rows"]), case["model"], dict(case["owners"])
    if defect == "heading":
        rows[rows.index("### (2) の証明")] = "### (5) の証明"
    elif defect == "roots":
        model = replace(model, root_indices=tuple(reversed(model.root_indices)))
    elif defect == "partial":
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif defect == "open_goals":
        model = replace(model, open_goals=(object(),))
    elif defect == "all_replay":
        monkeypatch.setattr(candidate, "replayable_inference", lambda *_: False)
    saved = list(rows), dict(owners)
    output, updated, edits = candidate.project_owned_bracket_narrative(rows, model, owners)
    assert output is rows and updated is owners and edits == ()
    assert (rows, owners) == saved
