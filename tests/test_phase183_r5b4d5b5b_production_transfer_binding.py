"""Real group and statement renderer connection to the common owned projection."""
import pytest

import phase183_r5b4d5_pre_emission_ownership as transfer
from phase176_r3r55_equality_display_isolated import projection as equality
from phase178_r17r3_common_renderer.projection import group_emission_owners
from web_app import create_app


@pytest.mark.parametrize('route, sources, target', [
    ('/?n=5&k=5', tuple(range(5, 22)), 22),
    ('/?n=9&k=7', tuple(range(8, 16)), 16),
    ('/?n=8&k=7', (), None),
    ('/statements?chapter=5&statement=lemma-5-2', (), None),
])
def test_production_connects_only_accepted_records(monkeypatch, route, sources, target):
    original_bind = transfer.bind_pre_emission_transfer_owners
    original_common = equality.project_owned_equality_chains
    bound_calls, common_calls = [], []

    def binding(lines, owners, parents, order, stages, final_hidden):
        before = list(lines), dict(owners)
        result = original_bind(lines, owners, parents, order, stages, final_hidden)
        assert (lines, owners) == before
        assert len(stages) == 3
        assert tuple(sorted(set(result) - set(owners))) == sources
        assert all(result[i] == result[target] for i in sources)
        assert result[target][:2] == owners[target]
        group_emission_owners(result, lines)
        bound_calls.append((list(lines), dict(result)))
        return result

    def common(lines, model, owners, *, protected=()):
        common_calls.append((list(lines), dict(owners)))
        result_lines, result_owners = original_common(lines, model, owners, protected=protected)
        group_emission_owners(result_owners, result_lines)
        assert all(result_owners[i] == result_owners[target] for i in sources)
        return result_lines, result_owners

    monkeypatch.setattr(transfer, 'bind_pre_emission_transfer_owners', binding)
    monkeypatch.setattr(equality, 'project_owned_equality_chains', common)
    app = create_app()
    app.config.update(TESTING=True)
    assert app.test_client().get(route).status_code == 200
    assert len(common_calls) == 1
    if sources:
        assert bound_calls == common_calls
    else:
        assert bound_calls == []
