"""Preserve historical exact-line contracts, including optional blank separators."""
from itertools import combinations, permutations

import pytest

from phase177_r17r6r1_suspension_composition_display import projection as legacy
from phase178_r17r3_common_renderer import projection


@pytest.mark.parametrize('body,unordered,prefix,expected', [
    (['a', '', 'b', '', 'c', '', 'd', '', 'e'], 0, 3, (2, 4, 6, 8, 10)),
    (['b', '', 'a', '', 'c', '', 'd', '', 'e'], 0, 3, None),
    (['b', '', 'a', '', 'c', '', 'd', '', 'e'], 2, 3, (4, 2, 6, 8, 10)),
    (['a', 'different', 'b', '', 'c', '', 'd', '', 'e'], 0, 3, None),
    (['a', ' ', 'b', '\t', 'c', 'different', 'd', '', 'e'], 0, 3, (2, 4, 6, 8, 10)),
    (['a', ' ', 'b', '\t', 'c', 'different', 'd', '', 'e'], 0, None, None),
    (['a', 'b', 'c', 'd', 'e'], 0, None, (2, 3, 4, 5, 6)),
    (['a', 'b', 'c', 'd', 'e', 'b'], 0, 3, None),
    (['a', 'b', 'c', 'e'], 0, 3, None),
    (['a', 'b', 'c', 'e', 'd'], 0, 3, None),
    (['a', 'b', 'c', 'd', 'e', '[R1]より, a'], 0, 3, None),
    (['[R1]より, a', 'b', 'c', 'd', 'e'], 0, None, (2, 3, 4, 5, 6)),
])
def test_owned_interval_exact_order_and_gap_contract(body, unordered, prefix, expected):
    lines = ['a', '証明', *body]
    before = list(lines)
    choices = ({'a', '[R1]より, a'}, ('b',), ('c',), ('d',), ('e',))
    assert projection.owned_body_interval(lines, 1, choices, unordered_prefix=unordered,
                                          adjacent_prefix=prefix) == expected
    assert lines == before


def test_owned_interval_rejects_shared_position_and_accepts_factor_permutations():
    for order in permutations(('a', 'b', 'c')):
        lines = ['証明', *order]
        expected = tuple(lines.index(x) for x in ('a', 'b', 'c')) if order[-1] == 'c' else None
        assert projection.owned_body_interval(lines, 0, (('a',), ('b',), ('c',)), unordered_prefix=2) == expected
    assert projection.owned_body_interval(['証明', 'same', 'next'], 0,
                                          (('same',), ('same',), ('next',))) is None
    assert projection.owned_body_interval(['証明'], 0, ()) is None


def test_owned_line_deletion_matches_historical_optional_separator():
    original = ['ref', '証明', 'a', '', '', 'b', ' ', 'c', 'd', '', 'e']
    owners = (2, 5, 7, 8, 10)
    for count in range(len(owners) + 1):
        for positions in combinations(owners, count):
            expected = list(original)
            for pos in sorted(positions, reverse=True):
                del expected[pos]
                if pos < len(expected) and not expected[pos]:
                    del expected[pos]
            actual = list(original)
            projection.delete_owned_body_lines(actual, positions)
            assert actual == expected
    assert original[3:7] == ['', '', 'b', ' ']


def test_historical_match_composition_branch_export_is_preserved():
    assert projection.match_composition_branch is legacy.match_composition_branch
