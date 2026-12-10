"""The three checked reason providers retain their short-circuit contract."""
import pytest

import phase169_r3k_narrative_projection as narrative
from phase176_r3r55_equality_display_isolated import projection as equality
from phase178_r17r3_common_renderer.projection import has_checked_emission_reason


@pytest.mark.parametrize('values, expected_calls', [
    ((None, None, None), (0, 1, 2)),
    (('', '', ''), (0, 1, 2)),
    (('zero', 'equality', 'order'), (0,)),
    ((None, 'equality', 'order'), (0, 1)),
    ((None, None, 'order'), (0, 1, 2)),
    ((False, 0, ()), (0, 1, 2)),
])
def test_checked_emission_reason_preserves_short_circuit(monkeypatch, values, expected_calls):
    step = object()
    calls = []

    def provider(index):
        def check(value):
            assert value is step
            calls.append(index)
            return values[index]
        return check

    monkeypatch.setattr(equality, 'project_zero_reason', provider(0))
    monkeypatch.setattr(equality, 'project_equality_reason', provider(1))
    monkeypatch.setattr(narrative, 'project_generator_order_reason', provider(2))
    assert has_checked_emission_reason(step) is bool(values[0] or values[1] or values[2])
    assert tuple(calls) == expected_calls


def test_checked_emission_reason_preserves_provider_exception(monkeypatch):
    def fail(step):
        raise ValueError('invalid checked reason')

    def forbidden(step):
        raise AssertionError('must not evaluate later providers')

    monkeypatch.setattr(equality, 'project_zero_reason', fail)
    monkeypatch.setattr(equality, 'project_equality_reason', forbidden)
    monkeypatch.setattr(narrative, 'project_generator_order_reason', forbidden)
    with pytest.raises(ValueError, match='invalid checked reason'):
        has_checked_emission_reason(object())
