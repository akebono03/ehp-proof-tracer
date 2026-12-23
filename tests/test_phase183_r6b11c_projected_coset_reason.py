"""R6B11C production connection and exact coset ownership regression."""
from dataclasses import replace
import re
from unittest.mock import patch

import pytest

from tests.test_phase183_r6b11a_representative_conclusion_reason import model_snapshot
import phase183_r6b11c_projected_coset_reason as candidate
import phase183_r6b12a_low_dimensional_case_narrative as low_case
import phase183_r6b11d_exactness_conclusion_narrative as exactness_conclusion
from phase178_r17r3_common_renderer.projection import group_emission_owners
from tests.test_phase183_r2_web_layout import ProofDOM
from web_app import create_app


LEMMA = "/statements?chapter=5&statement=lemma-5-2"
EDIT = {'position': 90, 'keys': (72,), 'before': '[R6], [R12]を用いて, $\\operatorname{Ind}\\left(\\eta_{3}\\circ\\left(-B\\right)\\right)=\\{\\eta_{3} \\circ γ \\circ \\left(2\\iota_{i + 2}\\right)\\mid γ\\in \\pi_{i + 2}(S^{4})\\}+\\{\\eta_{3} \\circ \\left(2\\iota_{4}\\right) \\circ Eδ\\mid δ\\in \\pi_{i + 1}(S^{3})\\}$.', 'after': '[R6], [R12]より, $\\eta_{3}\\circ\\left(-B\\right)$ は部分群 $\\{\\eta_{3} \\circ γ \\circ \\left(2\\iota_{i + 2}\\right)\\mid γ\\in \\pi_{i + 2}(S^{4})\\}+\\{\\eta_{3} \\circ \\left(2\\iota_{4}\\right) \\circ Eδ\\mid δ\\in \\pi_{i + 1}(S^{3})\\}$ の剰余類である.'}


def expected_r6b11c_format(rows):
    output = list(rows)
    pos = EDIT["position"]
    assert output[pos] == EDIT["before"]
    output[pos] = EDIT["after"]
    return output


def expected_r6b11c_previous_body(prose):
    rows = prose.splitlines()
    pos, = [i for i, row in enumerate(rows) if row == EDIT["after"]]
    rows[pos] = EDIT["before"]
    return "\n".join(rows)


def expected_r6b11c_math_counter(counter, *, with_citations=False):
    result = counter.copy()

    def key(row):
        prefix, suffix = row.split("$", 1)
        if with_citations:
            return tuple(int(n) for n in re.findall(r"\[R(\d+)\]", prefix)), "$" + suffix
        return "$" + suffix

    old, new = key(EDIT["before"]), key(EDIT["after"])
    assert result[old] > 0
    result[old] -= 1
    if not result[old]:
        del result[old]
    result[new] += 1
    return result


def capture_route(client, route, *, trial=False):
    from phase171_r20r13_eta_sentence_layout import projection as layout
    import phase183_r6b11b_hopf_conclusion_reason as previous

    real_previous = previous.project_owned_hopf_conclusion_reason
    real_candidate = candidate.project_owned_projected_coset_reason
    real_format = layout.format_complete_proof_sentences
    prior, seen, final = [], [], []

    def observe_previous(rows, model, owners):
        output, updated, edits = real_previous(rows, model, owners)
        prior.append((output, model, updated))
        return output, updated, edits

    def observe_candidate(rows, model, owners):
        assert len(prior) == 1 and all(x is y for x, y in zip(prior[0], (rows, model, owners)))
        saved = list(rows), dict(owners), model_snapshot(model)
        output, updated, edits = real_candidate(rows, model, owners) if trial else (rows, owners, ())
        assert (rows, owners, model_snapshot(model)) == saved
        seen.append(dict(hopf_reason_output=rows, model=model, hopf_reason_owners=owners,
                         coset_output=output, coset_owners=updated, coset_edits=edits))
        return output, updated, edits

    def observe_format(*args, **kwargs):
        output = real_format(*args, **kwargs)
        final.append(output)
        return output

    with patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(previous, "project_owned_hopf_conclusion_reason", observe_previous), \
         patch.object(candidate, "project_owned_projected_coset_reason", observe_candidate), \
         patch.object(layout, "format_complete_proof_sentences", observe_format):
        response = client.get(route)
    assert response.status_code == 200
    record, = seen
    assert len(final) == 1 and final[0] is record["coset_output"]
    return record, response.get_data(as_text=True)


@pytest.fixture(scope="module")
def actual():
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client, patch.object(low_case, "project_owned_low_dimensional_case_narrative", lambda rows, model, owners: (rows, owners, ())), patch.object(exactness_conclusion, "project_owned_exactness_conclusion_narrative", lambda rows, model, owners: (rows, owners, ())):
        baseline, before = capture_route(client, LEMMA)
        trial, after = capture_route(client, LEMMA, trial=True)
        public = client.get(LEMMA)
        assert public.status_code == 200 and public.get_data(as_text=True) == after
    assert baseline["hopf_reason_output"] == trial["hopf_reason_output"]
    assert baseline["hopf_reason_owners"] == trial["hopf_reason_owners"]
    return baseline, trial, before, after


def test_single_owned_coset_row(actual):
    baseline, trial, _, _ = actual
    rows, model, owners = (baseline[k] for k in ("hopf_reason_output", "model", "hopf_reason_owners"))
    snapshot = list(rows), dict(owners), model_snapshot(model)
    new, updated, edits = candidate.project_owned_projected_coset_reason(rows, model, owners)
    assert (rows, owners, model_snapshot(model)) == snapshot
    assert [e._asdict() for e in edits] == [EDIT]
    assert new == trial["coset_output"] and updated == trial["coset_owners"]
    assert len(rows) == len(new) and set(updated) == set(owners) and len(updated) == 68
    old_groups = group_emission_owners(owners, rows)
    new_groups = group_emission_owners(updated, new)
    assert len(old_groups) == len(new_groups) == 21
    assert {p:k for p, (_,k) in old_groups.items()} == {p:k for p, (_,k) in new_groups.items()}
    assert [p for p,(a,b) in enumerate(zip(rows,new)) if a != b] == [EDIT["position"]]
    again, same_owners, ledger = candidate.project_owned_projected_coset_reason(new, model, updated)
    assert again is new and same_owners is updated and ledger == ()


def test_only_one_web_row_and_formula_change(actual):
    _, _, before, after = actual
    a, b = (ProofDOM(page, "statement-proof-rendered-lines") for page in (before, after))
    diffs = [i for i, (x,y) in enumerate(zip(a.rows,b.rows)) if x != y]
    assert len(a.rows) == len(b.rows) == 73 and len(diffs) == 1
    assert len(a.math) == 207 and len(b.math) == 208
    assert a.ids == b.ids and a.hrefs == b.hrefs
    for dom, field in ((a,"before"),(b,"after")):
        assert [dict(e[2])["data-latex"] for e in dom.rows[diffs[0]]
                if e[0] == "start" and "data-latex" in dict(e[2])] == EDIT[field].split("$")[1::2]


@pytest.mark.parametrize("defect", ["missing_owner", "wrong_text", "missing_coset_source",
                                    "missing_additive_source", "replay_coset", "replay_singleton"])
def test_unverified_coset_is_unchanged(actual, defect, monkeypatch):
    baseline = actual[0]
    rows, owners = list(baseline["hopf_reason_output"]), dict(baseline["hopf_reason_owners"])
    model = baseline["model"]
    key, = EDIT["keys"]
    pos = EDIT["position"]
    if defect == "missing_owner":
        owners.pop(key)
    elif defect == "wrong_text":
        rows[pos] = "未確認. " + rows[pos]
        owners[key] = (pos, rows[pos])
    elif defect.startswith("missing_"):
        n = 12 if defect == "missing_coset_source" else 6
        model = replace(model, citations=tuple(replace(c, statement_bodies=()) if c.number == n else c
                                               for c in model.citations))
    else:
        blocked = model.steps[key] if defect == "replay_coset" else next(
            model.steps[k] for k in owners if type(model.steps[k].conclusion).__name__ == "ProjectedBracketSingleton")
        real = candidate.replayable_inference
        monkeypatch.setattr(candidate, "replayable_inference",
                            lambda statement, step: step is not blocked and real(statement, step))
    saved = list(rows), dict(owners)
    new, updated, edits = candidate.project_owned_projected_coset_reason(rows, model, owners)
    assert new is rows and updated is owners and not edits
    assert (rows, owners) == saved

@pytest.mark.parametrize("route", ["/?n=2&k=1", "/?n=9&k=7"])
def test_group_route_is_unchanged(route):
    app = create_app()
    app.config.update(TESTING=True)
    with app.test_client() as client:
        baseline, before = capture_route(client, route)
        trial, after = capture_route(client, route, trial=True)
        public = client.get(route)
    assert before == after == public.get_data(as_text=True)
    assert baseline["hopf_reason_output"] == trial["coset_output"]
    assert baseline["hopf_reason_owners"] == trial["coset_owners"]
    assert trial["coset_edits"] == ()
