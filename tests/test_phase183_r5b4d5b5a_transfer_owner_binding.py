"""Connect checked transfers to actual row owners without changing the rows."""
import pytest

from phase178_r17r3_common_renderer.projection import (
    ExpandedEmissionOwner, MergedEmissionOwner, group_emission_owners,
)
from phase183_r5b4d5_pre_emission_ownership import (
    PreEmissionTransfer, PreEmissionTransferStage, bind_pre_emission_transfer_owners,
)


def transfer(sources, target, prior=()):
    return PreEmissionTransfer('checked_test_branch', tuple(sources), target, tuple(prior))


def stage(records=(), hidden=(), protected=()):
    return PreEmissionTransferStage(tuple(records), frozenset(hidden), frozenset(protected))


def example():
    parents = ((), (0,), (), (1, 2), (3,))
    order = tuple(range(5))
    stages = (stage((transfer((0,), 1),)),
              stage((transfer((1, 2), 3, (2,)),), hidden=(0, 2)))
    lines = ['Reference', '証明', 'retained', '', 'conclusion', '', '□']
    owners = {3: (2, 'retained'), 4: (4, 'conclusion')}
    return lines, owners, parents, order, stages, frozenset((0, 1, 2))


def test_continuation_binds_one_existing_row_without_mutation():
    lines, owners, parents, order, stages, hidden = example()
    before = list(lines), dict(owners)
    result = bind_pre_emission_transfer_owners(lines, owners, parents, order, stages, hidden)
    merged = MergedEmissionOwner(2, 'retained', (0, 1, 2, 3))
    assert result == {0: merged, 1: merged, 2: merged, 3: merged, 4: owners[4]}
    assert group_emission_owners(result, lines) == {
        2: ('retained', (0, 1, 2, 3)), 4: ('conclusion', (4,)),
    }
    assert (lines, owners) == before and result is not owners


def test_no_transfers_preserve_existing_owners():
    lines, owners, parents, order, _, _ = example()
    result = bind_pre_emission_transfer_owners(lines, owners, parents, order, (), ())
    assert result == owners and result is not owners


def test_identical_text_elsewhere_does_not_create_or_steal_ownership():
    lines, owners, parents, order, stages, hidden = example()
    lines[4] = 'retained'
    owners[4] = (4, 'retained')
    result = bind_pre_emission_transfer_owners(lines, owners, parents, order, stages, hidden)
    assert result[0] == MergedEmissionOwner(2, 'retained', (0, 1, 2, 3))
    assert result[4] == owners[4]


def test_two_independent_targets():
    parents = ((), (0,), (), (2,), (1, 3))
    lines = ['証明', 'first', '', 'second', '', 'root', '□']
    owners = {1: (1, 'first'), 3: (3, 'second'), 4: (5, 'root')}
    stages = (stage((transfer((0,), 1), transfer((2,), 3))),)
    result = bind_pre_emission_transfer_owners(lines, owners, parents, range(5), stages, (0, 2))
    assert result[0] == result[1] == MergedEmissionOwner(1, 'first', (0, 1))
    assert result[2] == result[3] == MergedEmissionOwner(3, 'second', (2, 3))
    assert result[4] == owners[4]


@pytest.mark.parametrize('guard', [
    'missing_target', 'source_owned', 'merged_target', 'expanded_target',
    'stale_text', 'conflicting_position', 'outside_body', 'duplicate_boundary',
    'hidden_terminal', 'outside_consumer',
])
def test_reject_connection_atomically(guard):
    lines, owners, parents, order, stages, hidden = example()
    if guard == 'missing_target':
        del owners[3]
    elif guard == 'source_owned':
        owners[0] = (0, 'Reference')
    elif guard == 'merged_target':
        merged = MergedEmissionOwner(2, 'retained', (3, 4))
        owners = {3: merged, 4: merged}
    elif guard == 'expanded_target':
        owners = {3: ExpandedEmissionOwner(4, 'conclusion', ((2, 'retained'), (4, 'conclusion')))}
    elif guard == 'stale_text':
        owners[3] = (2, 'wrong')
    elif guard == 'conflicting_position':
        owners[4] = (2, 'retained')
    elif guard == 'outside_body':
        owners[3] = (0, 'Reference')
    elif guard == 'duplicate_boundary':
        lines.append('□')
    elif guard == 'hidden_terminal':
        hidden = hidden | {3}
    elif guard == 'outside_consumer':
        parents = parents[:-1] + ((0, 3),)
    before = list(lines), dict(owners)
    with pytest.raises(ValueError):
        bind_pre_emission_transfer_owners(lines, owners, parents, order, stages, hidden)
    assert (lines, owners) == before
