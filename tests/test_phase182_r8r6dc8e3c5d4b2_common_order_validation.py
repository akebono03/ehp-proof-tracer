"""The shared validation preserves the exact existing order/protection contract."""
from types import SimpleNamespace

import pytest

from phase178_r17r3_common_renderer.projection import prepare_projection_order


@pytest.mark.parametrize('order', [(), (0,), (2, 0), (1, 2, 0)])
@pytest.mark.parametrize('dependencies', [False, True])
def test_prepare_projection_order_accepts_subset_without_reordering(order, dependencies):
    model = SimpleNamespace(root_index=2, hypothesis_indices=(0,))
    context = (frozenset({0, 1, 2}), (), 4)
    if dependencies:
        context += ({}, {}, ())
    prepared = prepare_projection_order(model, context, iter(order), {1})
    assert prepared == (context, order, {0, 1, 2})
    assert prepared[0] is context


@pytest.mark.parametrize('order', [(0, 0), (True,), (1.0,), ('1',), (-1,), (3,)])
def test_prepare_projection_order_rejects_invalid_indices(order):
    model = SimpleNamespace(root_index=2, hypothesis_indices=())
    context = (frozenset({0, 1, 2}), (), 4)
    assert prepare_projection_order(model, context, iter(order), ()) is None


def test_prepare_projection_order_rejects_missing_context_before_reading_order():
    def forbidden():
        raise AssertionError('invalid context must not consume order')
        yield 0
    assert prepare_projection_order(None, None, forbidden(), None) is None


def test_prepare_projection_order_does_not_mutate_protected():
    protected = {1}
    model = SimpleNamespace(root_index=2, hypothesis_indices=(0,))
    context = (frozenset({0, 1, 2}), (), 4)
    _, _, blocked = prepare_projection_order(model, context, [0, 1, 2], protected)
    assert blocked == {0, 1, 2} and protected == {1}
