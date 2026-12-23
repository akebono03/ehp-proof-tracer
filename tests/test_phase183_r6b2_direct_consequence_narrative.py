"""R6B2 final public narrative and ownership contracts."""
from dataclasses import replace
from unittest.mock import patch
import re

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
import phase183_r6b2_direct_consequence_narrative as candidate
from web_app import create_app


LEMMA = "/statements?chapter=5&statement=lemma-5-2"
GROUP = "/?n=3&k=4"
EXPECTED = {'/?n=2&k=1': ((('[R1]より, $\\pi_{2}^{1} = 0$.', '完全性より, $H: \\pi_{3}^{2}\\to \\pi_{3}^{3}$ は単射.'),
                '[R1]より, $\\pi_{2}^{1} = 0$ であるから, 完全性より, $\\ker H=\\operatorname{Im}E=0$ となり, $H: '
                '\\pi_{3}^{2}\\to \\pi_{3}^{3}$ は単射.',
                (1, 4),
                (26, 28)),),
 '/?n=3&k=2': ((('$\\Delta: \\pi_{5}^{5}\\to \\pi_{3}^{2}$ は単射.',
                 '完全性より, $\\operatorname{Im}H=\\ker\\Delta=0$ なので, $H: \\pi_{5}^{3}\\to \\pi_{5}^{5}$ は零写像.'),
                '$\\Delta: \\pi_{5}^{5}\\to \\pi_{3}^{2}$ は単射であるから, 完全性より, $\\operatorname{Im}H=\\ker\\Delta=0$ '
                'となり, $H: \\pi_{5}^{3}\\to \\pi_{5}^{5}$ は零写像.',
                (13, 15),
                (50, 52)),),
 '/?n=3&k=3': ((('$\\Delta: \\pi_{7}^{5}\\to \\pi_{5}^{2}$ は零写像.',
                 '完全性より, $\\ker E=\\operatorname{Im}\\Delta=0$ なので, $E: \\pi_{5}^{2}\\to \\pi_{6}^{3}$ は単射.'),
                '$\\Delta: \\pi_{7}^{5}\\to \\pi_{5}^{2}$ は零写像であるから, 完全性より, $\\ker E=\\operatorname{Im}\\Delta=0$ '
                'となり, $E: \\pi_{5}^{2}\\to \\pi_{6}^{3}$ は単射.',
                (20, 22),
                (60, 62)),
               (('[R9], [R10]より, $\\Delta: \\pi_{5}^{5}\\to \\pi_{3}^{2}$ は単射.',
                 '完全性より, $\\operatorname{Im}H=\\ker\\Delta=0$ なので, $H: \\pi_{5}^{3}\\to \\pi_{5}^{5}$ は零写像.'),
                '[R9], [R10]より, $\\Delta: \\pi_{5}^{5}\\to \\pi_{3}^{2}$ は単射であるから, 完全性より, '
                '$\\operatorname{Im}H=\\ker\\Delta=0$ となり, $H: \\pi_{5}^{3}\\to \\pi_{5}^{5}$ は零写像.',
                (31, 33),
                (70, 72))),
 '/?n=3&k=4': ((('$E:\\pi_{6}^{2}\\to \\pi_{7}^{3}$ は零写像.',
                 '[R3]より, $\\pi_{6}^{2} \\xrightarrow{E} \\pi_{7}^{3} \\xrightarrow{H} \\pi_{7}^{5}$ は完全.',
                 '完全性より, $H: \\pi_{7}^{3}\\to \\pi_{7}^{5}$ は単射.'),
                '$E:\\pi_{6}^{2}\\to \\pi_{7}^{3}$ は零写像であり, [R3]より, $\\pi_{6}^{2} \\xrightarrow{E} \\pi_{7}^{3} '
                '\\xrightarrow{H} \\pi_{7}^{5}$ は完全であるから, $\\ker H=\\operatorname{Im}E=0$ となり, $H: '
                '\\pi_{7}^{3}\\to \\pi_{7}^{5}$ は単射.',
                (3, 5, 6),
                (34, 36, 38)),),
 '/?n=3&k=5': ((('$E:\\pi_{7}^{2}\\to \\pi_{8}^{3}$ は零写像.', '完全性より, $H: \\pi_{8}^{3}\\to \\pi_{8}^{5}$ は単射.'),
                '$E:\\pi_{7}^{2}\\to \\pi_{8}^{3}$ は零写像であるから, 完全性より, $\\ker H=\\operatorname{Im}E=0$ となり, $H: '
                '\\pi_{8}^{3}\\to \\pi_{8}^{5}$ は単射.',
                (4, 7),
                (44, 46)),),
 '/?n=6&k=5': ((('$E:\\pi_{10}^{5}\\to \\pi_{11}^{6}$ は零写像.', '完全性より, $H: \\pi_{11}^{6}\\to \\pi_{11}^{11}$ は単射.'),
                '$E:\\pi_{10}^{5}\\to \\pi_{11}^{6}$ は零写像であるから, 完全性より, $\\ker H=\\operatorname{Im}E=0$ となり, $H: '
                '\\pi_{11}^{6}\\to \\pi_{11}^{11}$ は単射.',
                (8, 11),
                (40, 42)),),
 '/?n=6&k=6': ((('$\\Delta: \\pi_{13}^{11}\\to \\pi_{11}^{5}$ は零写像.',
                 '完全性より, $\\ker E=\\operatorname{Im}\\Delta=0$ なので, $E: \\pi_{11}^{5}\\to \\pi_{12}^{6}$ は単射.'),
                '$\\Delta: \\pi_{13}^{11}\\to \\pi_{11}^{5}$ は零写像であるから, 完全性より, $\\ker '
                'E=\\operatorname{Im}\\Delta=0$ となり, $E: \\pi_{11}^{5}\\to \\pi_{12}^{6}$ は単射.',
                (3, 6),
                (30, 32)),),
 '/?n=7&k=6': ((('$\\Delta: \\pi_{14}^{13}\\to \\pi_{12}^{6}$ は零写像.',
                 '完全性より, $\\ker E=\\operatorname{Im}\\Delta=0$ なので, $E: \\pi_{12}^{6}\\to \\pi_{13}^{7}$ は単射.'),
                '$\\Delta: \\pi_{14}^{13}\\to \\pi_{12}^{6}$ は零写像であるから, 完全性より, $\\ker '
                'E=\\operatorname{Im}\\Delta=0$ となり, $E: \\pi_{12}^{6}\\to \\pi_{13}^{7}$ は単射.',
                (3, 6),
                (30, 32)),),
 '/statements?chapter=5&statement=lemma-5-2': ((('[R2]の定義と既に示した零等式より, $E2\\eta_{3} = 2\\eta_{4} = 0$.',
                                                 '単射性より, $2\\eta_{3} = 0$.'),
                                                '[R2]の定義と既に示した零等式より, $E2\\eta_{3} = 2\\eta_{4} = 0$ であるから, 単射性より, '
                                                '$2\\eta_{3} = 0$.',
                                                (15, 16),
                                                (78, 80)),
                                               (('[R6]を用いて, $H(\\beta)=\\pm E^{2}α$.',
                                                 '仮定より, $2E^{2}α = 0$.',
                                                 '2倍が零なので, $-E^{2}α = E^{2}α$.',
                                                 '符号を解消して, $H\\left(\\beta\\right) = E^{2}α$.'),
                                                '[R6]を用いて, $H(\\beta)=\\pm E^{2}α$ であり, 仮定より, $2E^{2}α = 0$ であるから, '
                                                '$-E^{2}α = E^{2}α$ となり, 符号を解消して, $H\\left(\\beta\\right) = '
                                                'E^{2}α$.',
                                                (32, 33, 34, 35),
                                                (102, 104, 106, 108)),
                                               (('[R6]および既に示した零等式より, $\\forall\\,γ\\in \\pi_{i + 2}(S^{4}):\\quad '
                                                 'E\\left(\\eta_{3} \\circ γ \\circ \\left(2\\iota_{i + '
                                                 '2}\\right)\\right) = \\eta_{4} \\circ \\left(2Eγ\\right) = '
                                                 '\\left(2\\eta_{4}\\right) \\circ Eγ = 0$.',
                                                 '単射性より, $\\forall\\,γ\\in \\pi_{i + 2}(S^{4}):\\quad \\eta_{3} '
                                                 '\\circ γ \\circ \\left(2\\iota_{i + 2}\\right) = 0$.'),
                                                '[R6]および既に示した零等式より, $\\forall\\,γ\\in \\pi_{i + 2}(S^{4}):\\quad '
                                                'E\\left(\\eta_{3} \\circ γ \\circ \\left(2\\iota_{i + '
                                                '2}\\right)\\right) = \\eta_{4} \\circ \\left(2Eγ\\right) = '
                                                '\\left(2\\eta_{4}\\right) \\circ Eγ = 0$ であるから, 単射性より, '
                                                '$\\forall\\,γ\\in \\pi_{i + 2}(S^{4}):\\quad \\eta_{3} \\circ γ '
                                                '\\circ \\left(2\\iota_{i + 2}\\right) = 0$.',
                                                (78, 79),
                                                (150, 152)),
                                               (('$2\\beta = \\eta_{3} \\circ \\left(-\\left(Eα \\circ \\eta_{i + '
                                                 '1}\\right)\\right)$.',
                                                 '[R6], [R10]および既に示した各場合の結果より, いずれの場合も $2\\left(Eα \\circ \\eta_{i '
                                                 '+ 1}\\right) = 0$.',
                                                 '2倍が零なので, $-\\left(Eα \\circ \\eta_{i + 1}\\right) = Eα \\circ '
                                                 '\\eta_{i + 1}$.',
                                                 '符号を解消して, $2\\beta = \\eta_{3} \\circ \\left(-\\left(Eα \\circ '
                                                 '\\eta_{i + 1}\\right)\\right) = \\eta_{3} \\circ Eα \\circ '
                                                 '\\eta_{i + 1}$.'),
                                                '[R6], [R10]および既に示した各場合の結果より, いずれの場合も $2\\left(Eα \\circ \\eta_{i '
                                                '+ 1}\\right) = 0$ であるから, $-\\left(Eα \\circ \\eta_{i + 1}\\right) '
                                                '= Eα \\circ \\eta_{i + 1}$ となり, 符号を解消して, $2\\beta = \\eta_{3} '
                                                '\\circ \\left(-\\left(Eα \\circ \\eta_{i + 1}\\right)\\right) = '
                                                '\\eta_{3} \\circ Eα \\circ \\eta_{i + 1}$.',
                                                (82, 85, 86, 87, 88),
                                                (158, 160, 162, 164)))}
DOM_COUNTS = {'/?n=2&k=1': (25, 23, 34, 14),
 '/?n=3&k=2': (31, 32, 34, 15),
 '/?n=3&k=3': (47, 47, 34, 23),
 '/?n=3&k=4': (24, 22, 34, 10),
 '/?n=3&k=5': (35, 33, 34, 17),
 '/?n=6&k=5': (28, 25, 34, 13),
 '/?n=6&k=6': (23, 24, 34, 13),
 '/?n=7&k=6': (23, 24, 34, 13),
 '/statements?chapter=5&statement=lemma-5-2': (71, 208, 117, 24)}
ROUTES = tuple(EXPECTED)


def expected_r6b2_format(rows, route=LEMMA):
    """Apply only independent reviewed R6B2 intervals to R6B1 rows."""
    result = list(rows)
    for before, after, _, _ in EXPECTED[route]:
        at, = [i for i, text in enumerate(result) if text == before[0]]
        span = [line for text in before for line in (text, "")][:-1]
        assert result[at:at+len(span)] == span
        result[at:at+len(span)] = [after]
    return result


def expected_r6b2_math_counter(counter, *, with_citations=False):
    """Replace exact old math-and-reason keys, preserving citation labels."""
    result = counter.copy()
    def key(row):
        prefix, suffix = row.split("$", 1)
        return (tuple(int(n) for n in re.findall(r"\[R(\d+)\]", prefix)), "$" + suffix) if with_citations else "$" + suffix
    for before, after, _, _ in EXPECTED[LEMMA]:
        for row in before:
            remove = key(row)
            assert result[remove] > 0, remove
            result[remove] -= 1
            if not result[remove]:
                del result[remove]
        result[key(after)] += 1
    return result


@pytest.fixture(scope="module")
def cases():
    from tests.test_phase183_r2_web_layout import ProofDOM, _reference_boundary
    from phase171_r20r13_eta_sentence_layout import projection as layout
    import phase183_r6b1_exactness_narrative as b1

    app = create_app()
    app.config.update(TESTING=True)
    real_b1, real_b2 = b1.project_owned_exactness_narrative, candidate.project_owned_direct_consequence_narrative
    real_format = layout.format_complete_proof_sentences
    result = {}
    for route, wanted in EXPECTED.items():
        prior, seen, public = [], [], []
        def observe_b1(rows, model, owners):
            output, updated, edits = real_b1(rows, model, owners)
            prior.append((output, model, updated))
            return output, updated, edits
        def observe_b2(rows, model, owners):
            assert len(prior) == 1 and all(x is y for x, y in zip(prior[0], (rows, model, owners)))
            saved = list(rows), dict(owners), model.steps, model.citations
            output, updated, edits = real_b2(rows, model, owners)
            assert (rows, owners, model.steps, model.citations) == saved
            seen.append(dict(rows=rows, model=model, owners=owners, output=output, updated=updated, edits=edits))
            return output, updated, edits
        def observe_format(*args, **kwargs):
            output = real_format(*args, **kwargs)
            public.append(output)
            return output
        with patch.object(b1, "project_owned_exactness_narrative", observe_b1), \
             patch.object(candidate, "project_owned_direct_consequence_narrative", observe_b2), \
             patch.object(layout, "format_complete_proof_sentences", observe_format):
            response = app.test_client().get(route)
        assert response.status_code == 200
        record, = seen
        rows, output, edits = record["rows"], record["output"], record["edits"]
        assert len(public) == 1
        if route == LEMMA:
            from tests.test_phase183_r6b3_case_representative_narrative import expected_r6b3_format
            from tests.test_phase183_r6b4_indeterminacy_narrative import expected_r6b4_format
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
            assert public[0] == expected_r6b12a_format(expected_r6b11d_format(expected_r6b11c_format(expected_r6b11b_format(expected_r6b11a_format(expected_r6b10b_format(expected_r6b10a_format(expected_r6b7_format(expected_r6b6_format(expected_r6b5_format(expected_r6b4_format(expected_r6b3_format(output))))))))))))
        else:
            assert public[0] is output
        assert [(tuple(rows[p] for p in e.positions), e.text, e.keys, e.positions) for e in edits] == list(wanted)
        assert output == expected_r6b2_format(rows, route)
        container = "statement-proof-rendered-lines" if route == LEMMA else "group-proof-rendered-lines"
        dom = ProofDOM(response.get_data(as_text=True), container)
        sep, _ = _reference_boundary(dom.rows)
        assert (len(dom.rows), len(dom.math), len(dom.ids), sep) == DOM_COUNTS[route]
        for _, sentence, keys, _ in wanted:
            if route == LEMMA and keys == (15, 16):
                from tests.test_phase183_r6b6_hopf_narrative import EXPECTED as R6B6
                assert sentence == R6B6[1][0][-1] and R6B6[1][2][-2:] == keys
                assert set(sentence.split("$")[1::2]) <= set(R6B6[1][1].split("$")[1::2])
                sentence = R6B6[1][1]
            if route == LEMMA and keys == (78, 79):
                from tests.test_phase183_r6b4_indeterminacy_narrative import EXPECTED as R6B4
                assert sentence == R6B4[0][0][1] and R6B4[0][2] == (73, 78, 79)
                sentence = R6B4[0][1]
            from tests.test_phase183_r6b10a_bracket_alias import expected_r6b10a_sentence
            from tests.test_phase183_r6b10b_representative_alias import expected_r6b10b_sentence
            from tests.test_phase183_r6b11a_representative_conclusion_reason import expected_r6b11a_sentence
            from tests.test_phase183_r6b11b_hopf_conclusion_reason import expected_r6b11b_sentence
            formulae = expected_r6b11b_sentence(expected_r6b11a_sentence(expected_r6b10b_sentence(expected_r6b10a_sentence(sentence)))).split("$")[1::2]
            matched = [row for row in dom.rows[:sep] if [
                dict(event[2])["data-latex"] for event in row
                if event[0] == "start" and "data-latex" in dict(event[2])
            ] == formulae]
            assert len(matched) == 1
        result[route] = record
    return result


@pytest.mark.parametrize("route", ROUTES)
def test_actual_complete_ownership_and_expected_edits(cases, route):
    r = cases[route]
    rows, model, owners = r["rows"], r["model"], r["owners"]
    saved = list(rows), dict(owners), model.steps, model.citations
    new, updated, edits = candidate.project_owned_direct_consequence_narrative(rows, model, owners)
    assert (new, updated, edits) == (r["output"], r["updated"], r["edits"])
    assert (rows, owners, model.steps, model.citations) == saved
    assert set(updated) == set(owners)
    groups = group_emission_owners(updated, new)
    for edit in edits:
        for key in edit.keys:
            assert isinstance(updated[key], MergedEmissionOwner)
            assert groups[updated[key].position] == (edit.text, edit.keys)
    again, second_owners, second_edits = candidate.project_owned_direct_consequence_narrative(new, model, updated)
    assert again is new and second_owners is updated and second_edits == ()


@pytest.mark.parametrize("defect", ["missing", "text", "forged_text", "bad_reference",
                                  "unowned_gap", "partial", "open_goals", "replay"])
def test_group_rejects_unverified_interval(cases, defect, monkeypatch):
    r = cases[GROUP]
    rows, model, owners = list(r["rows"]), r["model"], dict(r["owners"])
    edit, = r["edits"]
    key, pos = edit.keys[0], edit.positions[0]
    if defect == "missing":
        del owners[key]
    elif defect == "text":
        owners[key] = (pos, "wrong")
    elif defect == "forged_text":
        rows[pos] = rows[pos].replace("零写像", "全射")
        owners[key] = (pos, rows[pos])
    elif defect == "bad_reference":
        p = edit.positions[1]
        rows[p] = rows[p].replace("[R3]", "[R999]")
        owners[edit.keys[1]] = (p, rows[p])
    elif defect == "unowned_gap":
        rows[pos + 1] = "unowned witness."
    elif defect == "partial":
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif defect == "open_goals":
        model = replace(model, open_goals=(object(),))
    elif defect == "replay":
        monkeypatch.setattr(candidate, "replayable_inference", lambda *_: False)
    saved = list(rows), dict(owners)
    new, updated, ledger = candidate.project_owned_direct_consequence_narrative(rows, model, owners)
    assert new is rows and updated is owners and ledger == ()
    assert (rows, owners) == saved


@pytest.mark.parametrize("family", ["injectivity_zero_element", "signed_value_resolution",
                                    "composite_sign_resolution"])
@pytest.mark.parametrize("defect", ["missing", "wording", "unowned_gap", "replay"])
def test_lemma_only_checked_intervals_merge(cases, family, defect, monkeypatch):
    r = cases[LEMMA]
    rows, model, owners = list(r["rows"]), r["model"], dict(r["owners"])
    edit = next(e for e in r["edits"] if e.family == family)
    key, pos = edit.keys[0], edit.positions[0]
    if defect == "missing":
        del owners[key]
    elif defect == "wording":
        rows[pos] = "改変. " + rows[pos]
        owners[key] = (pos, rows[pos])
    elif defect == "unowned_gap":
        rows[pos + 1] = "unowned witness."
    elif defect == "replay":
        original = candidate.replayable_inference
        guard = model.steps[key]
        monkeypatch.setattr(candidate, "replayable_inference",
                            lambda statement, step: step is not guard and original(statement, step))
    saved = list(rows), dict(owners)
    new, updated, ledger = candidate.project_owned_direct_consequence_narrative(rows, model, owners)
    assert not any(set(e.keys) & set(edit.keys) for e in ledger)
    assert set(updated) == set(owners)
    assert (rows, owners) == saved


@pytest.mark.parametrize("defect", ["heading", "roots", "all_replay"])
def test_lemma_invalid_scope_falls_back(cases, defect, monkeypatch):
    r = cases[LEMMA]
    rows, model, owners = list(r["rows"]), r["model"], dict(r["owners"])
    if defect == "heading":
        rows[rows.index("### (4) の証明")] = "### (5) の証明"
    elif defect == "roots":
        model = replace(model, root_indices=tuple(reversed(model.root_indices)))
    elif defect == "all_replay":
        monkeypatch.setattr(candidate, "replayable_inference", lambda *_: False)
    saved = list(rows), dict(owners)
    new, updated, ledger = candidate.project_owned_direct_consequence_narrative(rows, model, owners)
    assert new is rows and updated is owners and ledger == ()
    assert (rows, owners) == saved
