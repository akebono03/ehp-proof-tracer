"""Root-containing equality chains retain checked terminals and earlier witnesses."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase176_r3r55_equality_display_isolated import projection as zero
from phase178_r17r3_common_renderer.projection import group_emission_owners
from tests.test_phase183_r5b3b_compound_zero_chains import expected_r5b3b_format

BEFORE = (
    (r'$\eta_{3} \circ \left(-\left(Eα \circ \eta_{i + 1}\right)\right) = \eta_{3} \circ Eα \circ \eta_{i + 1}$.',
     r'符号を解消して, $2\beta = \eta_{3} \circ Eα \circ \eta_{i + 1}$.'),
    (r'(1) より, $\Delta\left(E^{2}α\right) = \Delta\left(H\left(\beta\right)\right)$.',
     r'既に示した等式を代入して, $\Delta\left(E^{2}α\right) = 0$.'),
)
AFTER = (
    r'符号を解消して, $2\beta = \eta_{3} \circ \left(-\left(Eα \circ \eta_{i + 1}\right)\right) = \eta_{3} \circ Eα \circ \eta_{i + 1}$.',
    r'(1) より, 既に示した等式を代入して, $\Delta\left(E^{2}α\right) = \Delta\left(H\left(\beta\right)\right) = 0$.',
)


def expected_r5b3c_format(lines, owners, plan, reasons):
    output = expected_r5b3b_format(lines, owners, plan, reasons)
    for (first, last), merged in zip(BEFORE, AFTER):
        assert output.count(first) == output.count(last) == 1
        at = output.index(first)
        assert output[at:at+3] == [first, '', last]
        output[at:at+3] = [merged]
    return output


def assert_root_display(markdown, index, latex):
    """For the two audited terminal chains check exact math and endpoints."""
    if index == 35:
        from tests.test_phase183_r6b11b_hopf_conclusion_reason import EXPECTED as hopf
        if hopf["after"] in markdown.splitlines():
            assert markdown.splitlines().count(hopf["after"]) == 1
            terms = hopf["after"].split("$")[-2].split(" = ")
            assert len(terms) == 3 and len(set(terms)) == 3
            assert latex == " = ".join((terms[0], terms[-1]))
            return
    changed = {88: AFTER[0], 222: AFTER[1]}
    if index not in changed:
        assert latex in markdown
        return
    sentence = changed[index]
    if index == 88:
        from tests.test_phase183_r6b2_direct_consequence_narrative import EXPECTED, LEMMA
        final = EXPECTED[LEMMA][-1][1]
        from tests.test_phase183_r6b10b_representative_alias import expected_r6b10b_sentence
        abbreviated = expected_r6b10b_sentence(final)
        from tests.test_phase183_r6b11a_representative_conclusion_reason import expected_r6b11a_sentence
        verified = expected_r6b11a_sentence(abbreviated)
        if verified in markdown.splitlines():
            sentence = verified
        elif abbreviated in markdown.splitlines():
            sentence = abbreviated
        elif final in markdown.splitlines():
            sentence = final
    if index == 222:
        from tests.test_phase183_r6b1_exactness_narrative import EXPECTED, LEMMA_ROUTE
        final = EXPECTED[LEMMA_ROUTE][-1][1]
        from tests.test_phase183_r6b11d_exactness_conclusion_narrative import EDIT as exactness
        if exactness["after"] in markdown.splitlines():
            assert all(row not in markdown.splitlines() for row in exactness["before"])
            sentence = exactness["after"]
        elif final in markdown.splitlines():
            sentence = final
    assert markdown.splitlines().count(sentence) == 1
    math = sentence.split('$')[-2]
    terms = math.split(' = ')
    assert len(terms) == 3 and len(set(terms)) == 3
    assert latex == ' = '.join((terms[0], terms[-1]))


def expected_r5_math_counter(expected, body, *, with_citations=False):
    """Apply only the independently specified R5 edits to the old math multiset."""
    from tests.test_phase183_r5b2_zero_equality_chains import EXPECTED
    from tests.test_phase183_r5b3b_compound_zero_chains import BEFORE as compound_before, AFTER as compound_after
    result = expected.copy()

    def math(sentence):
        prefix, suffix = sentence.split('$', 1)
        if with_citations:
            import re
            return tuple(int(n) for n in re.findall(r'\[R(\d+)\]', prefix)), '$' + suffix
        return '$' + suffix

    def merge(before, after):
        for sentence in before:
            key = math(sentence)
            assert result[key] > 0, key
            result[key] -= 1
            if not result[key]:
                del result[key]
        result[math(after)] += 1

    for indices, sentence in EXPECTED.items():
        first, last = indices
        # Each of these measured pairs has its citation on the first row.
        prefix = sentence[:sentence.index('$')]
        merge((prefix + '$' + body[first].statement_latex + '$.',
               '$' + body[last].statement_latex + '$.'), sentence)
    merge(compound_before, compound_after)
    for before, after in zip(BEFORE, AFTER):
        merge(before, after)
    return result


@pytest.fixture(scope='module')
def live():
    from phase171_r20r13_eta_sentence_layout import projection as layout
    from web_app import create_app

    records = []
    real = layout.format_complete_proof_sentences

    def capture(lines, model, **kwargs):
        protected = kwargs['equation_protected']
        rows, owners = zero.project_owned_zero_transfer_chains(
            lines, model, kwargs['equation_owners'], protected=protected)
        rows, owners = zero.extend_owned_zero_transfer_chains(rows, model, owners, protected=protected)
        assert len(group_emission_owners(owners, rows)) == 62
        records.append((rows, model, owners, protected))
        return real(lines, model, **kwargs)

    app = create_app()
    app.config.update(TESTING=True)
    with patch.object(layout, 'format_complete_proof_sentences', capture):
        response = app.test_client().get('/statements?chapter=5&statement=lemma-5-2')
    assert response.status_code == 200 and len(records) == 1
    return records[0]


def test_live_terminal_chains_keep_all_owners_and_witnesses(live):
    from phase183_r3b_proof_sections import project_owned_proof_sections
    from phase168_r3_29_order_projection import project_step_representatives
    from phase183_r3b_proof_sections import plan_owned_proof_sections
    from phase183_r4_premise_references import plan_direct_premise_references
    from web_group_proof_common import _group_proof_statement_latex

    lines, model, owners, protected = live
    saved = (list(lines), dict(owners), model.steps, model.citations)
    result, mapped = zero.project_owned_root_equality_chains(lines, model, owners, protected=protected)
    groups = group_emission_owners(mapped, result)
    assert len(groups) == 60 and len(mapped) == 68 and set(mapped) == set(owners)
    assert {members for _, members in groups.values() if len(members)>1} == {
        (22,23), (49,50), (53,54), (139,140,142,144), (87,88), (221,222)}
    for i in (82, 85, 86, 205, 206, 220):
        assert mapped[i][1] == owners[i][1]
    positions = {id(step):i for i,step in enumerate(model.steps)}
    parents = tuple(tuple(positions[id(p)] for p in s.premises) for s in model.steps)
    reps = project_step_representatives(model)
    plan = plan_owned_proof_sections(result, model.root_indices, parents, reps, mapped)
    assert [n for _, n in plan] == [1,2,3,4]
    reasons = plan_direct_premise_references(model.root_indices, model.hypothesis_indices, parents, reps, mapped, plan)
    assert sum(h for _,_,h,_,_ in reasons) == 10
    assert sum(bool(prior) for _,_,_,prior,_ in reasons) == 5
    assert any(i == 222 and prior == (1,) for _,i,_,prior,_ in reasons)
    public = project_owned_proof_sections(result, model, mapped)
    assert all(public.count(row) == 1 for row in AFTER)
    for i in model.root_indices:
        latex, fallback = _group_proof_statement_latex(model.steps[i].conclusion, scoped=True)
        assert fallback is None
        assert_root_display('\n'.join(public), i, latex)
    assert (lines, owners, model.steps, model.citations) == saved


@pytest.mark.parametrize('failure', ['protected', 'replay', 'missing_owner', 'wrong_text', 'partial', 'missing_reason'])
def test_terminal_projection_rejects_invalid_ownership_or_evidence(live, failure, monkeypatch):
    from phase165_r52_partial_proof import ProofSearchStatus
    from phase179_r18_common_finite_order_renderer import projection as finite
    lines, model, owners, protected = live
    lines, owners = list(lines), dict(owners)
    if failure == 'protected':
        protected = set(protected) | {87, 221}
    elif failure == 'replay':
        monkeypatch.setattr(finite, 'replayable_inference', lambda *_: False)
    elif failure == 'missing_owner':
        owners.pop(87)
    elif failure == 'wrong_text':
        for i in (87, 221):
            pos, _ = owners[i]
            lines[pos] = '$wrong = equation$.'
            owners[i] = (pos, lines[pos])
    elif failure == 'partial':
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    elif failure == 'missing_reason':
        monkeypatch.setattr(zero, 'project_equality_reason', lambda *_: None)
    saved = (list(lines), dict(owners))
    result, mapped = zero.project_owned_root_equality_chains(lines, model, owners, protected=protected)
    assert result is lines and mapped is owners and (lines, owners) == saved
