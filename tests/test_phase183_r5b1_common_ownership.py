"""Explicit grouped ownership; no production compression in R5B1."""
from unittest.mock import patch

import pytest

from phase178_r17r3_common_renderer.projection import (
    MergedEmissionOwner, ProjectionRows, apply_owned_projection, group_emission_owners,
)
from phase183_r3b_proof_sections import plan_owned_proof_sections
from phase183_r4_premise_references import plan_direct_premise_references


def fixture():
    lines = ['使用する結果', '', 'source', '', '証明', '', '$a=b$.', '',
             '$b=0$.', '', '$a=0$.', '', '$c=0$.', '', '□']
    roots = (4, 5)
    parents = ((), (), (0, 1), (0,), (2, 3), (4,))
    reps = tuple(range(6))
    owners = {i: (p, lines[p]) for i, p in ((2, 6), (3, 8), (4, 10), (5, 12))}
    return lines, owners, roots, parents, reps


def test_merge_preserves_all_owners_and_inputs():
    lines, owners, *_ = fixture()
    snapshot = (list(lines), dict(owners))
    out, owned = ProjectionRows.merge_owned_interval(lines, owners, 6, 11, '$a=b=0$.')
    merged = MergedEmissionOwner(6, '$a=b=0$.', (2, 3, 4))
    assert owned == {2: merged, 3: merged, 4: merged, 5: (8, '$c=0$.')}
    assert out == lines[:6] + ['$a=b=0$.'] + lines[11:]
    assert group_emission_owners(owned, out)[6] == ('$a=b=0$.', (2, 3, 4))
    assert (lines, owners) == snapshot


def test_repeated_merge_and_position_preserving_projection():
    lines, owners, *_ = fixture()
    first, own = ProjectionRows.merge_owned_interval(lines, owners, 6, 9, '$a=b=0$.')
    second, own = ProjectionRows.merge_owned_interval(first, own, 6, 9, '$a=0$.')
    assert own[2].step_indices == (2, 3, 4)
    changed = list(second)
    changed[6] = 'new prose.'
    assert apply_owned_projection(second, changed, own, same_positions=True) == changed
    assert own[3] == MergedEmissionOwner(6, 'new prose.', (2, 3, 4))


def test_move_and_legacy_delete_guard_are_transactional():
    lines, owners, *_ = fixture()
    out, own = ProjectionRows.merge_owned_interval(lines, owners, 6, 9, 'merged.')
    rows = ProjectionRows(out)
    rows.replace(6, 6, ['', ''], [None, None])
    moved = rows.synchronize(out, own)
    assert own[2].position == 8 and own[3] == own[2]
    before = dict(own)
    refs = {1: (0, 4)}
    rows = ProjectionRows(moved)
    rows.replace(8, 9, [], [])
    with pytest.raises(ValueError):
        rows.synchronize(moved, own, refs)
    assert own == before and refs == {1: (0, 4)}


@pytest.mark.parametrize('case', ['duplicate', 'missing', 'foreign', 'wrong_text', 'split_group'])
def test_ambiguous_groups_rejected(case):
    lines, owners, *_ = fixture()
    out, own = ProjectionRows.merge_owned_interval(lines, owners, 6, 9, 'merged.')
    if case == 'duplicate':
        own[2] = own[3] = (6, 'merged.')
    elif case == 'missing':
        del own[3]
    elif case == 'foreign':
        own[99] = own[2]
    elif case == 'wrong_text':
        out[6] = 'different.'
    elif case == 'split_group':
        own[3] = (6, 'merged.')
    with pytest.raises(ValueError):
        group_emission_owners(own, out)


@pytest.mark.parametrize('case', ['unowned', 'one_row', 'outside', 'multiline'])
def test_invalid_merge_does_not_change_inputs(case):
    lines, owners, *_ = fixture()
    start, stop, text = 6, 9, 'merged.'
    if case == 'unowned':
        lines[7] = 'unowned.'
    elif case == 'one_row':
        stop = 7
    elif case == 'outside':
        start = 4
    elif case == 'multiline':
        text = 'a\nb'
    before = (list(lines), dict(owners))
    with pytest.raises(ValueError):
        ProjectionRows.merge_owned_interval(lines, owners, start, stop, text)
    assert (lines, owners) == before


def test_sections_and_direct_reasons_for_explicit_groups():
    lines, owners, roots, parents, reps = fixture()
    out, own = ProjectionRows.merge_owned_interval(lines, owners, 6, 11, '$a=b=0$.')
    plan = plan_owned_proof_sections(out, roots, parents, reps, own)
    assert plan == ((6, 1), (8, 2))
    refs = plan_direct_premise_references(roots, (0,), parents, reps, own, plan)
    assert refs == ((6, 4, True, (), '仮定より, '), (8, 5, False, (1,), '(1) より, '))
    cross, cross_owners = ProjectionRows.merge_owned_interval(lines, owners, 10, 13, 'cross.')
    assert plan_owned_proof_sections(cross, roots, parents, reps, cross_owners) == ()
    reordered = dict(own)
    wrong = MergedEmissionOwner(6, '$a=b=0$.', (4, 2, 3))
    reordered.update({i: wrong for i in wrong.step_indices})
    assert plan_owned_proof_sections(out, roots, parents, reps, reordered) == ()


def test_live_ownership_trial_does_not_change_public_proof():
    from phase171_r20r13_eta_sentence_layout import projection
    from phase168_r3_29_order_projection import project_step_representatives
    from web_app import create_app

    real = projection.format_complete_proof_sentences
    observed = []

    def capture(lines, model, **kwargs):
        owners = dict(kwargs['equation_owners'])
        positions = {id(step): i for i, step in enumerate(model.steps)}
        parents = tuple(tuple(positions[id(p)] for p in s.premises) for s in model.steps)
        reps = project_step_representatives(model)
        # Measured R5A audit example only: the two adjacent assumption rows.
        a, b = owners[22][0], owners[23][0]
        trial, grouped = ProjectionRows.merge_owned_interval(lines, owners, a, b+1, 'ownership trial.')
        plan = plan_owned_proof_sections(trial, model.root_indices, parents, reps, grouped)
        assert [n for _, n in plan] == [1, 2, 3, 4]
        assert set(grouped) == set(owners) and grouped[22].step_indices == (22, 23)
        refs = plan_direct_premise_references(model.root_indices, model.hypothesis_indices,
                                            parents, reps, grouped, plan)
        assert any(p == a and i == 23 and h and not prior for p, i, h, prior, _ in refs)
        assert len(refs) == 16
        assert kwargs['equation_owners'] == owners
        output = real(lines, model, **kwargs)
        assert 'ownership trial.' not in output
        observed.append(True)
        return output

    app = create_app()
    app.config.update(TESTING=True)
    with patch.object(projection, 'format_complete_proof_sentences', capture):
        response = app.test_client().get('/statements?chapter=5&statement=lemma-5-2')
    assert response.status_code == 200 and observed == [True]
