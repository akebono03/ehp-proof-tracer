"""The retained checked projection is registered at its actual emission."""
import pytest

from phase172_r3_hopf_chain_display import projection as hopf
from phase177_r17r4r2_prop25_equality_chain import projection as prop25
from phase179_r33_common_equality_chain_renderer import projection as multiple
from phase176_r3r55_equality_display_isolated import projection as equality
from phase178_r17r3_common_renderer.projection import group_emission_owners
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from proof import ProofRule
from web_app import create_app


@pytest.mark.parametrize('n,k,family', [(3, 3, 'hopf'), (5, 5, 'prop25'), (9, 7, 'multiple')])
def test_checked_projection_retains_emission_owner(monkeypatch, n, k, family):
    plans = []
    observations = []
    if family == 'hopf':
        module, name = hopf, 'project_verified_hopf_chain'
    elif family == 'prop25':
        module, name = prop25, 'project_prop25_equality_chain'
    else:
        module, name = multiple, 'project_multiple_suspension_chain_steps'
    original_plan = getattr(module, name)
    original_common = equality.project_owned_equality_chains

    def record_plan(model, *args, **kwargs):
        result = original_plan(model, *args, **kwargs)
        if family == 'hopf':
            if result is not None:
                plans.append((model, {result.image_index: None}))
        elif result[1]:
            plans.append((model, dict(result[1])))
        return result

    def record_common(lines, model, owners, *, protected=()):
        groups = group_emission_owners(owners, lines)
        matching = [(passed, rows) for passed, rows in plans if passed is model]
        assert len(matching) == 1
        _, rows = matching[0]
        assert len(rows) == 1
        index, expected = next(iter(rows.items()))
        assert index in protected
        assert model.steps[index].rule is ProofRule.INFERENCE
        assert index in root_ancestor_step_indices(model.steps, model.root_index)
        pos, text = owners[index]
        assert groups[pos] == (text, (index,))
        assert lines[pos] == text and text.strip()
        if expected is not None:
            assert text == expected
        else:
            from web_group_proof_common import _group_proof_statement_latex
            latex, fallback = _group_proof_statement_latex(model.steps[index].conclusion)
            assert fallback is None and text.endswith(f'${latex}$.')
        saved = (list(lines), dict(owners), model.steps, model.citations)
        result, mapped = original_common(lines, model, owners, protected=protected)
        assert mapped[index][1] == text
        assert set(mapped) == set(owners)
        assert (lines, owners, model.steps, model.citations) == saved
        observations.append(index)
        return result, mapped

    monkeypatch.setattr(module, name, record_plan)
    monkeypatch.setattr(equality, 'project_owned_equality_chains', record_common)
    app = create_app()
    app.config.update(TESTING=True)
    response = app.test_client().get(f'/?n={n}&k={k}')
    assert response.status_code == 200
    assert len(observations) == 1
