"""Resolve explicit transfer paths without assigning emission ownership."""
from phase183_r5b4d5_pre_emission_ownership import (
    PreEmissionTransfer, PreEmissionTransferStage, resolve_pre_emission_transfers,
)
import pytest


def stage(records=(), hidden=(), protected=()):
    return PreEmissionTransferStage(tuple(records), frozenset(hidden), frozenset(protected))


def transfer(sources, target, prior=()):
    return PreEmissionTransfer('checked_test_branch', tuple(sources), target, tuple(prior))


def test_continuation_preserves_paths_and_inputs():
    parents = ((), (0,), (), (1, 2), (3,))
    order = (0, 1, 2, 3, 4)
    stages = (stage((transfer((0,), 1),)),
              stage((transfer((1, 2), 3, (2,)),), hidden=(0, 2)),
              stage(hidden=(0, 1, 2), protected=(3,)))
    hidden = frozenset((0, 1, 2))
    assert resolve_pre_emission_transfers(parents, order, stages, hidden) == {
        0: (0, 1, 3), 1: (1, 3), 2: (2, 3),
    }
    assert stages[1].already_hidden_indices == frozenset((0, 2))
    assert stages[0].transfers[0].source_indices == (0,)
    assert hidden == frozenset((0, 1, 2))


def test_empty_records_do_not_infer_ownership():
    assert resolve_pre_emission_transfers(((), (0,)), (0, 1), (stage(hidden=(0,)),), (0,)) == {}


def test_disjoint_branches_in_one_pass():
    parents = ((), (0,), (), (2,), (1, 3))
    stages = (stage((transfer((0,), 1), transfer((2,), 3))),)
    assert resolve_pre_emission_transfers(parents, range(5), stages, (0, 2)) == {
        0: (0, 1), 2: (2, 3),
    }


@pytest.mark.parametrize('guard', [
    'duplicate_order', 'invalid_parent', 'graph_cycle', 'invalid_index',
    'duplicate_member', 'self_target', 'empty_branch', 'protected_member',
    'protected_target', 'hidden_target', 'missing_prior', 'extra_prior',
    'nonforward', 'nonancestor', 'outside_consumer', 'competing_source',
    'competing_target', 'same_stage_chain', 'decreasing_hidden',
    'lost_omission', 'hidden_terminal', 'invalid_reason',
])
def test_reject_invalid_lifecycle(guard):
    parents = ((), (0,), (), (1, 2), (3,))
    order = tuple(range(5))
    first = transfer((0,), 1)
    stages = (stage((first,)),)
    hidden = (0,)
    if guard == 'duplicate_order':
        order += (0,)
    elif guard == 'invalid_parent':
        parents = parents[:-1] + ((99,),)
    elif guard == 'graph_cycle':
        parents = ((1,),) + parents[1:]
    elif guard == 'invalid_index':
        stages = (stage((transfer((False,), 1),)),)
    elif guard == 'duplicate_member':
        stages = (stage((transfer((0, 0), 1),)),)
    elif guard == 'self_target':
        stages = (stage((transfer((1,), 1),)),)
    elif guard == 'empty_branch':
        stages = (stage((transfer((), 1),)),)
    elif guard == 'protected_member':
        stages = (stage((first,), protected=(0,)),)
    elif guard == 'protected_target':
        stages = (stage((first,), protected=(1,)),)
    elif guard == 'hidden_target':
        stages = (stage((first,), hidden=(1,)),)
    elif guard == 'missing_prior':
        stages = (stage((first,), hidden=(0,)),)
    elif guard == 'extra_prior':
        stages = (stage((transfer((0,), 1, (0,)),)),)
    elif guard == 'nonforward':
        order = (1, 0, 2, 3, 4)
    elif guard == 'nonancestor':
        stages = (stage((transfer((2,), 1),)),)
    elif guard == 'outside_consumer':
        parents = parents[:-1] + ((0, 3),)
    elif guard == 'competing_source':
        stages += (stage((transfer((0,), 3, (0,)),), hidden=(0,)),)
    elif guard == 'competing_target':
        parents = ((), (), (), (0, 2), (3,))
        stages = (stage((transfer((0,), 3), transfer((2,), 3))),)
    elif guard == 'same_stage_chain':
        stages = (stage((first, transfer((1, 2), 3))),)
        hidden = (0, 1, 2)
    elif guard == 'decreasing_hidden':
        stages += (stage(),)
    elif guard == 'lost_omission':
        hidden = ()
    elif guard == 'hidden_terminal':
        hidden = (0, 1)
    elif guard == 'invalid_reason':
        stages = (stage((first._replace(reason=''),)),)
    with pytest.raises(ValueError):
        resolve_pre_emission_transfers(parents, order, stages, hidden)
