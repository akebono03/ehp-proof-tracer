"""R6B4 real R6B4 production connection and rejection of unverified vanishings."""
from dataclasses import replace
from unittest.mock import patch
import re

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
from phase182_lemma52_double import ProjectedBracketCoset, UniversalGroupClaim
import phase183_r6b4_indeterminacy_narrative as candidate
from web_app import create_app

LEMMA = "/statements?chapter=5&statement=lemma-5-2"
FAMILIES = ("first_indeterminacy_zero", "second_indeterminacy_singleton")


EXPECTED = ((('[R4]より, $E:\\pi_{i + 2}(S^{3})\\to \\pi_{i + 3}(S^{4})$ は単射.',
   '[R6]および既に示した零等式より, $\\forall\\,γ\\in \\pi_{i + 2}(S^{4}):\\quad E\\left(\\eta_{3} \\circ γ \\circ '
   '\\left(2\\iota_{i + 2}\\right)\\right) = \\eta_{4} \\circ \\left(2Eγ\\right) = \\left(2\\eta_{4}\\right) '
   '\\circ Eγ = 0$ であるから, 単射性より, $\\forall\\,γ\\in \\pi_{i + 2}(S^{4}):\\quad \\eta_{3} \\circ γ \\circ '
   '\\left(2\\iota_{i + 2}\\right) = 0$.'),
  '[R4]より, $E:\\pi_{i + 2}(S^{3})\\to \\pi_{i + 3}(S^{4})$ は単射であり, [R6]および既に示した零等式より, 任意の $γ\\in \\pi_{i + '
  '2}(S^{4})$ に対し, $E\\left(\\eta_{3} \\circ γ \\circ \\left(2\\iota_{i + 2}\\right)\\right) = \\eta_{4} \\circ '
  '\\left(2Eγ\\right) = \\left(2\\eta_{4}\\right) \\circ Eγ = 0$ であるから, 単射性より, $\\eta_{3} \\circ γ \\circ '
  '\\left(2\\iota_{i + 2}\\right) = 0$.',
  (73, 78, 79),
  (128, 130)),
 (('$\\forall\\,δ\\in \\pi_{i + 1}(S^{3}):\\quad \\eta_{3} \\circ \\left(2\\iota_{4}\\right) \\circ Eδ = 0$.',
   '$\\left|\\eta_{3}\\circ\\left(-\\{2\\iota_{4}, Eα, 2\\iota_{i + 1}\\}_{1}\\right)\\right|=1$.'),
  '既に示した $\\eta_{3} \\circ \\left(2\\iota_{4}\\right) = 0$ より, 任意の $δ\\in \\pi_{i + 1}(S^{3})$ に対し, $\\eta_{3} '
  '\\circ \\left(2\\iota_{4}\\right) \\circ Eδ = 0$ であるから, 二つの不定性部分群はいずれも零となり, '
  '$\\left|\\eta_{3}\\circ\\left(-\\{2\\iota_{4}, Eα, 2\\iota_{i + 1}\\}_{1}\\right)\\right|=1$.',
  (80, 81),
  (132, 134)))
DOM_COUNTS = (71, 208, 117, 24)

def expected_r6b4_format(rows):
    """Apply only independent reviewed R6B4 intervals to R6B3 rows."""
    result = list(rows)
    for before, after, _, _ in EXPECTED:
        at, = [i for i, text in enumerate(result) if text == before[0]]
        span = [line for text in before for line in (text, "")][:-1]
        assert result[at:at+len(span)] == span
        result[at:at+len(span)] = [after]
    return result


def expected_r6b4_math_counter(counter, *, with_citations=False):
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


@pytest.fixture(scope="module")
def case():
    from tests.test_phase183_r2_web_layout import ProofDOM, _reference_boundary
    from phase171_r20r13_eta_sentence_layout import projection as layout
    import phase183_r6b3_case_representative_narrative as b3

    app = create_app()
    app.config.update(TESTING=True)
    real_b3 = b3.project_owned_case_representative_narrative
    real_b4 = candidate.project_owned_indeterminacy_narrative
    real_format = layout.format_complete_proof_sentences
    prior, seen, public = [], [], []
    def observe_b3(rows, model, owners):
        output, updated, edits = real_b3(rows, model, owners)
        prior.append((output, model, updated))
        return output, updated, edits
    def observe_b4(rows, model, owners):
        assert len(prior) == 1 and all(x is y for x, y in zip(prior[0], (rows, model, owners)))
        saved = list(rows), dict(owners), model.steps, model.citations
        output, updated, edits = real_b4(rows, model, owners)
        assert (rows, owners, model.steps, model.citations) == saved
        seen.append(dict(rows=rows, model=model, owners=owners, output=output, updated=updated, edits=edits))
        return output, updated, edits
    def observe_format(*args, **kwargs):
        output = real_format(*args, **kwargs)
        public.append(output)
        return output
    with patch.object(b3, "project_owned_case_representative_narrative", observe_b3), \
         patch.object(candidate, "project_owned_indeterminacy_narrative", observe_b4), \
         patch.object(layout, "format_complete_proof_sentences", observe_format):
        response = app.test_client().get(LEMMA)
    assert response.status_code == 200
    record, = seen
    rows, output, edits = record["rows"], record["output"], record["edits"]
    from tests.test_phase183_r6b5_primary_membership_narrative import expected_r6b5_format
    from tests.test_phase183_r6b6_hopf_narrative import expected_r6b6_format
    from tests.test_phase183_r6b7_bracket_narrative import expected_r6b7_format
    from tests.test_phase183_r6b10a_bracket_alias import expected_r6b10a_format
    from tests.test_phase183_r6b10b_representative_alias import expected_r6b10b_format
    from tests.test_phase183_r6b11a_representative_conclusion_reason import expected_r6b11a_format
    from tests.test_phase183_r6b11b_hopf_conclusion_reason import expected_r6b11b_format
    from tests.test_phase183_r6b11c_projected_coset_reason import expected_r6b11c_format
    from tests.test_phase183_r6b11d_exactness_conclusion_narrative import expected_r6b11d_format
    from tests.test_phase183_r6b12a_low_dimensional_case_narrative import expected_r6b12a_format
    assert len(public) == 1 and public[0] == expected_r6b12a_format(expected_r6b11d_format(expected_r6b11c_format(expected_r6b11b_format(expected_r6b11a_format(expected_r6b10b_format(expected_r6b10a_format(expected_r6b7_format(expected_r6b6_format(expected_r6b5_format(output))))))))))
    assert [(tuple(rows[p] for p in e.positions), e.text, e.keys, e.positions) for e in edits] == list(EXPECTED)
    assert output == expected_r6b4_format(rows)
    dom = ProofDOM(response.get_data(as_text=True), "statement-proof-rendered-lines")
    sep, _ = _reference_boundary(dom.rows)
    assert (len(dom.rows), len(dom.math), len(dom.ids), sep) == DOM_COUNTS
    for _, sentence, _, _ in EXPECTED:
        from tests.test_phase183_r6b10a_bracket_alias import expected_r6b10a_sentence
        from tests.test_phase183_r6b10b_representative_alias import expected_r6b10b_sentence
        formulae = expected_r6b10b_sentence(expected_r6b10a_sentence(sentence)).split("$")[1::2]
        matched = [row for row in dom.rows[:sep] if [
            dict(event[2])["data-latex"] for event in row
            if event[0] == "start" and "data-latex" in dict(event[2])
        ] == formulae]
        assert len(matched) == 1
    return record


def test_actual_two_indeterminacy_intervals_keep_exact_ownership(case):
    rows, model, owners = case["rows"], case["model"], case["owners"]
    saved = list(rows), dict(owners), model.steps, model.citations
    new, updated, edits = candidate.project_owned_indeterminacy_narrative(rows, model, owners)
    assert (new, updated, edits) == (case["output"], case["updated"], case["edits"])
    assert (rows, owners, model.steps, model.citations) == saved
    assert set(updated) == set(owners) and tuple(e.family for e in edits) == FAMILIES
    groups = group_emission_owners(updated, new)
    for edit in edits:
        for key in edit.keys:
            assert isinstance(updated[key], MergedEmissionOwner)
            assert groups[updated[key].position] == (edit.text, edit.keys)
    again, second, ledger = candidate.project_owned_indeterminacy_narrative(new, model, updated)
    assert again is new and second is updated and ledger == ()


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("defect", ["missing", "wrong_text", "unowned_gap", "replay"])
def test_unverified_indeterminacy_interval_is_not_merged(case, family, defect, monkeypatch):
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
    output, updated, ledger = candidate.project_owned_indeterminacy_narrative(rows, model, owners)
    assert not any(set(e.keys) & set(edit.keys) for e in ledger)
    assert set(updated) == set(owners) and (rows, owners) == saved


@pytest.mark.parametrize("number", [4, 6])
def test_missing_bound_source_body_blocks_first_image(case, number):
    rows, model, owners = case["rows"], case["model"], case["owners"]
    altered = replace(model, citations=tuple(replace(c, statement_bodies=()) if c.number == number else c
                                             for c in model.citations))
    output, updated, edits = candidate.project_owned_indeterminacy_narrative(rows, altered, owners)
    assert "first_indeterminacy_zero" not in [e.family for e in edits]
    assert set(updated) == set(owners)


@pytest.mark.parametrize("witness", ["coset", "first_zero", "second_zero", "prior_zero"])
def test_singleton_requires_both_actual_vanishings_and_coset(case, witness, monkeypatch):
    rows, model, owners = case["rows"], case["model"], case["owners"]
    first, second = case["edits"]
    singleton = model.steps[second.keys[-1]]
    coset, = [p for p in singleton.premises if type(p.conclusion) is ProjectedBracketCoset]
    first_zero = model.steps[first.keys[-1]]
    second_zero = model.steps[second.keys[0]]
    prior_zero, = second_zero.premises
    assert first_zero in singleton.premises and second_zero in singleton.premises
    assert type(first_zero.conclusion) is type(second_zero.conclusion) is UniversalGroupClaim
    blocked = dict(coset=coset, first_zero=first_zero, second_zero=second_zero, prior_zero=prior_zero)[witness]
    real = candidate.replayable_inference
    monkeypatch.setattr(candidate, "replayable_inference",
                        lambda statement, step: step is not blocked and real(statement, step))
    output, updated, edits = candidate.project_owned_indeterminacy_narrative(rows, model, owners)
    assert "second_indeterminacy_singleton" not in [e.family for e in edits]
    assert set(updated) == set(owners)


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
    output, updated, edits = candidate.project_owned_indeterminacy_narrative(rows, model, owners)
    assert output is rows and updated is owners and edits == ()
    assert (rows, owners) == saved
