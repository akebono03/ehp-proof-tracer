"""Actual R6B6 production connection and checked Hopf narrative rejection cases."""
from dataclasses import replace
from unittest.mock import patch
import re

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
import phase183_r6b6_hopf_narrative as candidate
from web_app import create_app

LEMMA = "/statements?chapter=5&statement=lemma-5-2"
FAMILIES = ("suspension_preparation", "suspension_order_zero",
            "hopf_zero_conditions", "delta_infinite_cyclic_preimage")


EXPECTED = ((('[R2]より, $E\\eta_{2} = \\eta_{3}$.',
   '[R3]より, $\\pi_{n}^{n} = \\mathbb{Z}\\{\\iota_{n}\\}$.',
   '[R3]より, $E2\\iota_{3} = 2\\iota_{4}$.'),
  '[R2]および[R3]より, $E\\eta_{2} = \\eta_{3}$, $E2\\iota_{3} = 2\\iota_{4}$.',
  (5, 6, 7),
  (64, 66, 68)),
 (('[R4]より, $E:\\pi_{4}(S^{3})\\to \\pi_{5}(S^{4})$ は単射.',
   '[R5]より, $\\pi_{n + 1}^{n} = \\mathbb{Z}/2\\{\\eta_{n}\\}$.',
   '[R5]より, $\\pi_{5}^{4} = \\mathbb{Z}/2\\{\\eta_{4}\\}$.',
   '生成元の位数より, $2\\eta_{4} = 0$.',
   '[R2]の定義と既に示した零等式より, $E2\\eta_{3} = 2\\eta_{4} = 0$ であるから, 単射性より, $2\\eta_{3} = 0$.'),
  '[R5]より, $\\pi_{5}^{4} = \\mathbb{Z}/2\\{\\eta_{4}\\}$ であるから, [R2]の定義より, $E2\\eta_{3} = 2\\eta_{4} = 0$ となり, '
  '[R4]の $E:\\pi_{4}(S^{3})\\to \\pi_{5}(S^{4})$ の単射性より, $2\\eta_{3} = 0$.',
  (9, 10, 11, 12, 15, 16),
  (70, 72, 74, 76, 78)),
 (('[R6]より, $\\eta_{2} \\circ \\left(2\\iota_{3}\\right) = 2\\eta_{2}$.',
   '$E\\left(\\eta_{2} \\circ \\left(2\\iota_{3}\\right)\\right) = 2\\eta_{3} = 0$.',
   '仮定および[R4]より, $\\left(2\\iota_{3}\\right) \\circ α = 2α = 0$.',
   '仮定および[R1]を用いて, $H(\\beta)\\in -\\Delta^{-1}\\left(\\eta_{2} \\circ \\left(2\\iota_{3}\\right)\\right)\\circ '
   'E^{2}α$.'),
  '[R6]より, $\\eta_{2} \\circ \\left(2\\iota_{3}\\right) = 2\\eta_{2}$ であり, $E\\left(\\eta_{2} \\circ '
  '\\left(2\\iota_{3}\\right)\\right) = 2\\eta_{3} = 0$ となり, 仮定および[R4]より, $\\left(2\\iota_{3}\\right) \\circ α = '
  '2α = 0$ であるから, 仮定および[R1]を用いて, $H(\\beta)\\in -\\Delta^{-1}\\left(\\eta_{2} \\circ '
  '\\left(2\\iota_{3}\\right)\\right)\\circ E^{2}α$.',
  (18, 20, 22, 23, 24),
  (80, 82, 84, 86)),
 (('[R7]より, $\\pi_{5}^{5}\\xrightarrow{\\Delta}\\pi_{3}^{2}\\xrightarrow{E}\\pi_{4}^{3}$ は完全.',
   '[R3]より, $\\pi_{5}^{5} = \\mathbb{Z}\\{\\iota_{5}\\}$.',
   '[R5]より, $\\pi_{3}^{2} = \\mathbb{Z}\\{\\eta_{2}\\}$.',
   '[R5]より, $\\Delta(\\iota_{5})=\\pm 2\\eta_{2}$.',
   '[R5]を用いて, $\\Delta:\\pi_{5}^{5}\\to \\pi_{3}^{2}$ は単射.',
   '[R5]を用いて, $\\Delta^{-1}(2\\eta_{2})=\\{\\varepsilon \\iota_{5}\\},\\quad\\varepsilon\\in\\{1,-1\\}$.'),
  '[R7]より, $\\pi_{5}^{5}\\xrightarrow{\\Delta}\\pi_{3}^{2}\\xrightarrow{E}\\pi_{4}^{3}$ は完全であり, [R3]および[R5]より, '
  '$\\pi_{5}^{5} = \\mathbb{Z}\\{\\iota_{5}\\}$, $\\pi_{3}^{2} = \\mathbb{Z}\\{\\eta_{2}\\}$, '
  '$\\Delta(\\iota_{5})=\\pm 2\\eta_{2}$ であるから, $\\Delta:\\pi_{5}^{5}\\to \\pi_{3}^{2}$ は単射となり, '
  '$\\Delta^{-1}(2\\eta_{2})=\\{\\varepsilon \\iota_{5}\\},\\quad\\varepsilon\\in\\{1,-1\\}$.',
  (26, 27, 28, 29, 30, 31),
  (88, 90, 92, 94, 96, 98)))
DOM_COUNTS = (71, 208, 117, 24)

def expected_r6b6_format(rows):
    """Apply only independent reviewed R6B6 intervals to R6B5 rows."""
    result = list(rows)
    for before, after, _, _ in EXPECTED:
        at, = [i for i, text in enumerate(result) if text == before[0]]
        span = [line for text in before for line in (text, "")][:-1]
        assert result[at:at+len(span)] == span
        result[at:at+len(span)] = [after]
    return result


def expected_r6b6_math_counter(counter, *, with_citations=False):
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


def expected_r6b6_previous_body(prose):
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
    import phase183_r6b5_primary_membership_narrative as previous

    app = create_app()
    app.config.update(TESTING=True)
    real_previous = previous.project_owned_primary_membership_narrative
    real_candidate = candidate.project_owned_hopf_narrative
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
    with patch.object(previous, "project_owned_primary_membership_narrative", observe_previous), \
         patch.object(candidate, "project_owned_hopf_narrative", observe_candidate), \
         patch.object(layout, "format_complete_proof_sentences", observe_format):
        response = app.test_client().get(LEMMA)
    assert response.status_code == 200
    record, = seen
    rows, output, edits = record["rows"], record["output"], record["edits"]
    from tests.test_phase183_r6b7_bracket_narrative import expected_r6b7_format
    from tests.test_phase183_r6b10a_bracket_alias import expected_r6b10a_format
    from tests.test_phase183_r6b10b_representative_alias import expected_r6b10b_format
    from tests.test_phase183_r6b11a_representative_conclusion_reason import expected_r6b11a_format
    from tests.test_phase183_r6b11b_hopf_conclusion_reason import expected_r6b11b_format
    from tests.test_phase183_r6b11c_projected_coset_reason import expected_r6b11c_format
    from tests.test_phase183_r6b11d_exactness_conclusion_narrative import expected_r6b11d_format
    from tests.test_phase183_r6b12a_low_dimensional_case_narrative import expected_r6b12a_format
    assert len(public) == 1 and public[0] == expected_r6b12a_format(expected_r6b11d_format(expected_r6b11c_format(expected_r6b11b_format(expected_r6b11a_format(expected_r6b10b_format(expected_r6b10a_format(expected_r6b7_format(output))))))))
    assert [(tuple(rows[p] for p in e.positions), e.text, e.keys, e.positions) for e in edits] == list(EXPECTED)
    assert output == expected_r6b6_format(rows)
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


def test_actual_four_hopf_intervals_keep_exact_ownership(case):
    rows, model, owners = case["rows"], case["model"], case["owners"]
    saved = list(rows), dict(owners), model.steps, model.citations
    new, updated, edits = candidate.project_owned_hopf_narrative(rows, model, owners)
    assert (new, updated, edits) == (case["output"], case["updated"], case["edits"])
    assert (rows, owners, model.steps, model.citations) == saved
    assert set(updated) == set(owners) and tuple(e.family for e in edits) == FAMILIES
    groups = group_emission_owners(updated, new)
    for edit in edits:
        for key in edit.keys:
            assert isinstance(updated[key], MergedEmissionOwner)
            assert groups[updated[key].position] == (edit.text, edit.keys)
    old_start, old_end = rows.index("### (1) の証明"), rows.index("### (2) の証明")
    new_start, new_end = new.index("### (1) の証明"), new.index("### (2) の証明")
    assert rows[:old_start] == new[:new_start] and rows[old_end:] == new[new_end:]
    assert rows[old_end-2] == new[new_end-2]
    assert sum(bool(row.strip()) for row in rows[old_start+1:old_end]) == 19
    assert sum(bool(row.strip()) for row in new[new_start+1:new_end]) == 5
    again, second, ledger = candidate.project_owned_hopf_narrative(new, model, updated)
    assert again is new and second is updated and ledger == ()


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("defect", ["missing", "wrong_text", "unowned_gap", "replay"])
def test_unverified_hopf_interval_is_not_merged(case, family, defect, monkeypatch):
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
    output, updated, ledger = candidate.project_owned_hopf_narrative(rows, model, owners)
    assert not any(set(e.keys) & set(edit.keys) for e in ledger)
    assert set(updated) == set(owners) and (rows, owners) == saved


@pytest.mark.parametrize("number,family", [
    (2, "suspension_preparation"), (3, "suspension_preparation"),
    (4, "suspension_order_zero"), (5, "suspension_order_zero"),
    (6, "hopf_zero_conditions"), (4, "hopf_zero_conditions"),
    (1, "hopf_zero_conditions"), (7, "delta_infinite_cyclic_preimage"),
    (3, "delta_infinite_cyclic_preimage"), (5, "delta_infinite_cyclic_preimage"),
])
def test_missing_bound_source_body_blocks_edit(case, number, family):
    rows, model, owners = case["rows"], case["model"], case["owners"]
    altered = replace(model, citations=tuple(replace(c, statement_bodies=()) if c.number == number else c
                                             for c in model.citations))
    output, updated, edits = candidate.project_owned_hopf_narrative(rows, altered, owners)
    assert family not in [e.family for e in edits]
    assert set(updated) == set(owners)


@pytest.mark.parametrize("family,dependency", [
    ("suspension_preparation", "eta_definition"),
    ("suspension_order_zero", "suspended_equality"),
    ("hopf_zero_conditions", "suspended_additivity"),
    ("hopf_zero_conditions", "previous_zero"),
])
def test_hidden_dependency_replay_required(case, family, dependency, monkeypatch):
    rows, model, owners = case["rows"], case["model"], case["owners"]
    prepare, order, hopf, _ = case["edits"]
    from phase168_r3_29_order_projection import project_step_representatives
    reps = project_step_representatives(model, preserve_recorded_indices=model.root_index is not None)
    locate = {id(s): i for i, s in enumerate(model.steps)}
    def ps(i):
        return tuple(reps[locate[id(p)]] for p in model.steps[i].premises)
    eta_definition, = ps(prepare.keys[0])
    suspended_equality, = [i for i in ps(order.keys[-2]) if i not in order.keys]
    suspended_additivity, = [i for i in ps(hopf.keys[1]) if i not in owners]
    previous_zero, = [i for i in ps(hopf.keys[1]) if i in owners]
    blocked = model.steps[dict(eta_definition=eta_definition, suspended_equality=suspended_equality,
                               suspended_additivity=suspended_additivity, previous_zero=previous_zero)[dependency]]
    real = candidate.replayable_inference
    monkeypatch.setattr(candidate, "replayable_inference",
                        lambda statement, step: step is not blocked and real(statement, step))
    output, updated, edits = candidate.project_owned_hopf_narrative(rows, model, owners)
    assert family not in [e.family for e in edits]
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
    output, updated, edits = candidate.project_owned_hopf_narrative(rows, model, owners)
    assert output is rows and updated is owners and edits == ()
    assert (rows, owners) == saved
