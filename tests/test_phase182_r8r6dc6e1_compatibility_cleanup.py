"""One index projection and shared validation at navigation boundaries."""
from dataclasses import replace

import pytest

import phase168_r3_3_proof_narrative_model as narrative
from phase165_r52_partial_proof import PartialProofResult
from phase168_r3_12_body_binding import validate_narrative_model
from tests.test_phase182_r8r6dc6d_common_model_validation import sample
from tests.test_phase181_r3_prior_group_proof_links import measured
import web_prior_group_proof_links as navigation


@pytest.mark.parametrize('kind', ('group', 'scoped'))
def test_builder_and_validator_use_one_index_projection(monkeypatch, kind):
    result, model = sample(kind)
    original = narrative.narrative_step_indices
    calls = []

    def project(common, steps):
        calls.append((common, steps))
        return original(common, steps)

    monkeypatch.setattr(narrative, 'narrative_step_indices', project)
    rebuilt = narrative.build_proof_narrative_model(result)
    assert (rebuilt.root_indices, rebuilt.hypothesis_indices) == (
        model.root_indices, model.hypothesis_indices,
    )
    assert len(calls) == 1 and calls[0][0] is result
    assert validate_narrative_model(result, model) == (
        model.root_indices, model.hypothesis_indices,
    )
    assert len(calls) == 2 and calls[1][0] is result


def test_scoped_ownership_is_not_replaced_by_value_equality():
    result, model = sample('scoped')
    foreign = replace(result.hypothesis_steps[0])
    assert foreign == result.hypothesis_steps[0] and foreign is not result.hypothesis_steps[0]
    bad = replace(result, hypothesis_steps=(foreign,) + result.hypothesis_steps[1:])
    with pytest.raises(ValueError, match='foreign scoped hypothesis'):
        narrative.narrative_step_indices(bad, model.steps)


def test_navigation_delegates_and_preserves_db_authentication(measured, monkeypatch):
    result, model, bridge, view = measured[(9, 7)]
    validated, authenticated = [], []
    real_validate = navigation.validate_narrative_model
    real_authenticate = navigation.verified_db_step

    def validate(supplied, supplied_model):
        validated.append((supplied, supplied_model))
        return real_validate(supplied, supplied_model)

    def authenticate(*args, **kwargs):
        authenticated.append((args, kwargs))
        return real_authenticate(*args, **kwargs)

    monkeypatch.setattr(navigation, 'validate_narrative_model', validate)
    monkeypatch.setattr(navigation, 'verified_db_step', authenticate)
    assert navigation.project_prior_group_proof_links(
        result, model, screened_bridge=bridge,
    ) == view.prior_group_links
    assert len(validated) == 1
    assert validated[0][0] is result and validated[0][1] is model
    assert authenticated
    assert any(args[0] is model.steps[7] and kwargs['bridge'] is bridge
               for args, kwargs in authenticated)


@pytest.mark.parametrize('damage', ('root_indices', 'diagnostics', 'citation_map'))
def test_native_bad_model_fails_before_db_authentication(measured, monkeypatch, damage):
    result, model, bridge, _ = measured[(9, 7)]
    numbers = list(model.step_citation_numbers)
    numbers[model.root_index] = (len(model.citations) + 1,)
    changes = {'root_indices': {'root_indices': ()},
               'diagnostics': {'diagnostics': ('foreign',)},
               'citation_map': {'step_citation_numbers': tuple(numbers)}}

    def forbidden(*args, **kwargs):
        pytest.fail('malformed model reached DB prior authentication')

    monkeypatch.setattr(navigation, 'verified_db_step', forbidden)
    assert navigation.project_prior_group_proof_links(
        result, replace(model, **changes[damage]), screened_bridge=bridge,
    ) == ()


def test_legacy_single_root_model_and_exact_step_constraint(measured):
    result, model, bridge, view = measured[(9, 7)]
    legacy = PartialProofResult(
        target=result.search_request, status=result.status,
        structure_status=result.structure_status, references=result.references,
        proven_steps=result.recorded_steps, open_goals=result.open_goals,
        diagnostics=result.diagnostics, conclusion=result.conclusion,
        abstract_structure=result.abstract_structure,
    )
    old = replace(model, root_indices=())
    assert navigation.project_prior_group_proof_links(
        legacy, old, screened_bridge=bridge,
    ) == view.prior_group_links
    copy = replace(old, steps=tuple(replace(step) for step in old.steps))
    assert navigation.project_prior_group_proof_links(
        legacy, copy, screened_bridge=bridge,
    ) == ()
