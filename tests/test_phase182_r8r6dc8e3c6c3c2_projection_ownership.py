"""編集操作と所有情報の同期を検証する。"""
from types import SimpleNamespace

import pytest

from phase178_r17r3_common_renderer.projection import ProjectionRows, apply_owned_projection
from phase179_r29_common_direct_sum_renderer import projection as direct


def test_move_and_delete_equal_occurrences():
    lines = ['same', 'same', 'tail']
    owners = {1: (0, 'same'), 2: (1, 'same'), 3: (2, 'tail')}
    rows = ProjectionRows(lines)
    rows.replace(3, 3, rows[:1], rows.origins[:1])
    rows.replace(0, 2, [], [])
    assert rows.synchronize(lines, owners) == ['tail', 'same']
    assert owners == {1: (1, 'same'), 3: (0, 'tail')}
    assert lines == ['same', 'same', 'tail']


def test_compound_rows_have_no_single_owner():
    lines = ['a', 'b', 'c', 'd']
    owners = {i: (i, line) for i, line in enumerate(lines)}
    rows = ProjectionRows(lines)
    rows.replace(0, 3, ['ab', 'new c'], [None, 2])
    assert rows.synchronize(lines, owners) == ['ab', 'new c', 'd']
    assert owners == {2: (1, 'new c'), 3: (2, 'd')}


def test_position_preserving_replacement_requires_explicit_contract():
    owners = {7: (1, 'old')}
    lines = ['new', 'old']

    replacement = ['new', 'new']
    with pytest.raises(ValueError):
        apply_owned_projection(lines, replacement, owners)
    assert owners == {7: (1, 'old')}
    assert apply_owned_projection(lines, replacement, owners, same_positions=True) == ['new', 'new']
    assert owners == {7: (1, 'new')}


def test_direct_sum_expands_references_and_preserves_complete_root(monkeypatch):
    heading = '**[R1] Proposition 4.4.**'
    lines = [heading, 'first\n' + direct.GENERAL_LINE, '', '**[R2] other.**',
             'a\nb', '', '証明', 'prior', '', 'root', '', '□']
    owners = {2: (7, 'prior'), 3: (9, 'root')}
    refs = {1: (0, 3), 2: (3, 6)}
    plan = (1, 'root', heading, ['intro', '', 'final'])
    monkeypatch.setattr(direct, '_direct_sum_display_plan', lambda model: plan)
    result = direct.project_owned_cited_direct_sum(lines, SimpleNamespace(root_index=3), owners, refs)
    out = apply_owned_projection(lines, result, owners, refs)
    assert refs == {1: (0, 6), 2: (6, 10)}
    from phase178_r17r3_common_renderer.projection import ExpandedEmissionOwner, group_emission_owners

    assert owners == {2: (11, 'prior'), 3: ExpandedEmissionOwner(15, 'final', ((13, 'intro'), (15, 'final')))}
    assert group_emission_owners(owners, out) == {
        11: ('prior', (2,)), 13: ('intro', (3,)), 15: ('final', (3,)),
    }
    assert out[10:] == ['証明', 'prior', '', 'intro', '', 'final', '', '□']
    assert out[6:10] == ['**[R2] other.**', 'a', 'b', '']


def test_invalid_edit_does_not_publish_owners():
    rows = ProjectionRows(['x'])
    owners = {1: (0, 'x')}
    with pytest.raises(ValueError):
        rows.replace(0, 1, ['one', 'two'], [0])
    assert rows == ['x'] and rows.origins == [0]
    rows.append('untracked')
    with pytest.raises(ValueError):
        rows.synchronize(['x'], owners)
    assert owners == {1: (0, 'x')}
