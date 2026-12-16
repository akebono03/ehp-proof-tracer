"""Actual finite-order display provenance and checked occurrence transfers."""
import pytest

from phase171_r20r12_verified_cyclic_narrative.projection import verified_order_four_summary
from phase176_r3r55_equality_display_isolated import projection as equality
from phase178_r17r3_common_renderer.projection import (
    MergedEmissionOwner, ProjectionRows, group_emission_owners,
)
from phase179_r18_common_finite_order_renderer import projection as finite
from phase179_r18r2_concise_nonzero_renderer import projection as nonzero
from phase179_r25_concise_full_order_renderer import projection as full_order
from web_app import create_app


@pytest.mark.parametrize('n,k', [(3, 3), (6, 7), (7, 7)])
def test_actual_finite_display_preserves_typed_owners(monkeypatch, n, k):
    plans = []
    observations = []
    original_finite = finite.project_owned_finite_order_chains
    original_common = equality.project_owned_equality_chains

    def record_finite(lines, model, owners):
        before = dict(owners)
        result = original_finite(lines, model, owners)
        assert owners == before
        plans.append((model, before))
        return result

    def record_common(lines, model, owners, *, protected=()):
        groups = group_emission_owners(owners, lines)
        before, = [previous for passed, previous in plans if passed is model]
        positions = {id(step): i for i, step in enumerate(model.steps)}
        if (n, k) == (3, 3):
            summary = verified_order_four_summary(model)
            assert summary is not None
            covered = finite.legacy_summary_covered_ids(model, summary)
            expected = tuple(i for i, step in enumerate(model.steps) if id(step) in covered)
            assert len(expected) == 5
            assert model.root_index not in expected
            pos = owners[expected[-1]][0]
            assert groups[pos] == (summary, expected)
            assert all(owners[i] == MergedEmissionOwner(pos, summary, expected) for i in expected)
            assert set(expected) <= set(protected)
            assert set(owners) == set(before)
        else:
            rule = nonzero.ORDER_RULE if n == 6 else full_order.ORDER_RULE
            order, = [s for s in model.steps if s.inference_rule is not None
                      and s.inference_rule.name == rule]
            _, double = order.premises
            eq, image = double.premises
            _, injection = image.premises
            expected = tuple(positions[id(step)] for step in (injection, image))
            p, text, members = owners[expected[-1]]
            assert members == expected and groups[p] == (text, expected)
            assert 'は単射なので' in text
            assert all(owners[i] == MergedEmissionOwner(p, text, expected) for i in expected)
            if n == 7:
                second = tuple(positions[id(step)] for step in (eq, double))
                pos, text, members = owners[second[-1]]
                assert members == second and groups[pos] == (text, second)
                assert all(owners[i] == MergedEmissionOwner(pos, text, second) for i in second)
            else:
                assert len(owners[positions[id(double)]]) == 2
            assert set(owners) == set(before)
        assert equality.build_owned_equality_projection_context(lines, model, owners, protected=protected) is not None
        saved = (list(lines), dict(owners), model.steps, model.citations)
        result, mapped = original_common(lines, model, owners, protected=protected)
        assert result == lines and mapped == owners
        assert (lines, owners, model.steps, model.citations) == saved
        observations.append(True)
        return result, mapped

    monkeypatch.setattr(finite, 'project_owned_finite_order_chains', record_finite)
    monkeypatch.setattr(equality, 'project_owned_equality_chains', record_common)
    app = create_app()
    app.config.update(TESTING=True)
    assert app.test_client().get(f'/?n={n}&k={k}').status_code == 200
    assert observations == [True]


def test_explicit_noncontiguous_transfer_preserves_every_key():
    lines = ['ref', 'equation', '', 'injection', '', 'image', '', 'double', '', 'order']
    owners = {i: (p, lines[p]) for i, p in enumerate((1, 3, 5, 7, 9))}
    reference = {1: (0, 1)}
    output = ProjectionRows(lines)
    output.replace(1, 10, ['injection+image', '', 'equation+double', '', 'order'],
                   [(3, 5), None, (1, 7), None, 9])
    result = output.synchronize(lines, owners, reference)
    assert result == ['ref', 'injection+image', '', 'equation+double', '', 'order']
    assert group_emission_owners(owners, result) == {
        1: ('injection+image', (1, 2)), 3: ('equation+double', (0, 3)), 5: ('order', (4,)),
    }
    assert reference == {1: (0, 1)}
    # A later existing owned interval can merge already merged groups.
    combined, mapped = ProjectionRows.merge_owned_interval(result, owners, 1, 4, 'both')
    assert group_emission_owners(mapped, combined) == {1: ('both', (1, 2, 0, 3)), 3: ('order', (4,))}
    assert set(mapped) == set(owners)


@pytest.mark.parametrize('origins', [[(0, 0)], [(0, 8)], [(0, 1), 1], [(0, 1)], [(0, 1), (1, 2)]])
def test_explicit_merge_rejects_invalid_or_lost_sources(origins):
    lines = ['a', 'b', 'c']
    owners = {i: (i, text) for i, text in enumerate(lines)}
    before = dict(owners)
    output = ProjectionRows(lines)
    output.replace(0, 3, ['new'] * len(origins), origins)
    with pytest.raises(ValueError):
        output.synchronize(lines, owners)
    assert owners == before and lines == ['a', 'b', 'c']


def test_explicit_proof_merge_cannot_reassign_reference_span():
    lines = ['ref', 'a', 'b']
    owners = {0: (0, 'ref'), 1: (1, 'a'), 2: (2, 'b')}
    before = dict(owners)
    references = {1: (0, 1)}
    output = ProjectionRows(lines)
    output.replace(0, 2, ['new'], [(0, 1)])
    with pytest.raises(ValueError, match='reference span'):
        output.synchronize(lines, owners, references)
    assert owners == before and references == {1: (0, 1)}
