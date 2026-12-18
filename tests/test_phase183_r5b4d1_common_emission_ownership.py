"""The retained checked projection is registered at its actual emission."""
import pytest

from phase172_r3_hopf_chain_display import projection as hopf
from phase177_r17r4r2_prop25_equality_chain import projection as prop25
from phase179_r33_common_equality_chain_renderer import projection as multiple
from phase176_r3r55_equality_display_isolated import projection as equality
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
import phase183_r5b4d5_pre_emission_ownership as transfer_ownership
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from proof import ProofRule
from web_app import create_app


@pytest.mark.parametrize('n,k,family', [(3, 3, 'hopf'), (5, 5, 'prop25'), (9, 7, 'multiple')])
def test_checked_projection_retains_emission_owner(monkeypatch, n, k, family):
    plans = []
    observations = []
    paths_by_map = []
    if family == 'hopf':
        module, name = hopf, 'project_verified_hopf_chain'
    elif family == 'prop25':
        module, name = prop25, 'plan_prop25_equality_chain'
    else:
        module, name = multiple, 'plan_multiple_suspension_chain_steps'
    original_plan = getattr(module, name)
    original_common = equality.project_owned_equality_chains

    def record_plan(model, *args, **kwargs):
        result = original_plan(model, *args, **kwargs)
        if family == 'hopf':
            if result is not None:
                plans.append((model, {result.image_index: None}, ()))
        elif result[1]:
            transfers, sentences = result
            assert transfers and {r.target_index for r in transfers} == set(sentences)
            plans.append((model, dict(sentences), transfers))
        return result

    original_bind = transfer_ownership.bind_pre_emission_transfer_owners

    def record_bind(lines, owners, parents, order, stages, final_hidden):
        paths = transfer_ownership.resolve_pre_emission_transfers(parents, order, stages, final_hidden)
        updated = original_bind(lines, owners, parents, order, stages, final_hidden)
        paths_by_map.append((updated, paths))
        return updated

    def record_common(lines, model, owners, *, protected=()):
        groups = group_emission_owners(owners, lines)
        matching = [(rows, transfers) for passed, rows, transfers in plans if passed is model]
        assert len(matching) == 1
        rows, transfers = matching[0]
        assert len(rows) == 1
        index, expected = next(iter(rows.items()))
        assert index in protected
        assert model.steps[index].rule is ProofRule.INFERENCE
        assert index in root_ancestor_step_indices(model.steps, model.root_index)
        entry = owners[index]
        pos, text = entry[:2]
        if family == 'hopf':
            assert groups[pos] == (text, (index,))
            members = (index,)
        else:
            transfer, = transfers
            assert transfer.target_index == index
            paths, = [p for mapped, p in paths_by_map if mapped is owners]
            members = tuple(sorted({index, *(source for source, path in paths.items() if path[-1] == index)}))
            assert set(transfer.source_indices) <= set(members)
            assert isinstance(entry, MergedEmissionOwner)
            assert entry.step_indices == members and len(members) > 1
            assert all(owners[i] is entry for i in members)
            assert groups[pos] == (text, members)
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
        assert group_emission_owners(mapped, result)[mapped[index][0]] == (text, members)
        assert set(mapped) == set(owners)
        assert (lines, owners, model.steps, model.citations) == saved
        observations.append(index)
        return result, mapped

    monkeypatch.setattr(module, name, record_plan)
    monkeypatch.setattr(transfer_ownership, 'bind_pre_emission_transfer_owners', record_bind)
    monkeypatch.setattr(equality, 'project_owned_equality_chains', record_common)
    app = create_app()
    app.config.update(TESTING=True)
    response = app.test_client().get(f'/?n={n}&k={k}')
    assert response.status_code == 200
    assert len(observations) == 1
