"""Real canonical routes and checked zero-equation projection guards."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_27_typed_statement_projection import typed_sentence, zero_generator_sentence
from phase178_r12r1_suspension_composition_display import projection
from web_group_proof import build_standard_web_group_proof_view


@pytest.mark.parametrize('n,k,expected', [(6,4,{11}), (6,5,{7}), (3,6,{8,17}), (3,7,{8,9}), (3,4,set()), (3,5,set()), (6,6,set()), (7,6,set())])
def test_zero_equation_projection_canonical_routes(n, k, expected, monkeypatch):
    real = projection.project_zero_equation_sentence
    legacy = projection.project_zero_suspension_composition
    calls, models = {}, []

    def observed(model, index, sentence, prefix, reason, context, **kwargs):
        new = real(model, index, sentence, prefix, reason, context, **kwargs)
        models.append(model)
        if new is not None:
            calls[index] = (model, sentence, prefix, reason, context,
                            dict(kwargs, lines=list(kwargs['lines']),
                                 protected=frozenset(kwargs['protected']),
                                 suppressed=frozenset(kwargs['suppressed'])), new)
        return new

    def forbidden(*args, **kwargs):
        raise AssertionError('historical zero formula hook called')

    monkeypatch.setattr(projection, 'project_zero_equation_sentence', observed)
    monkeypatch.setattr(projection, 'project_zero_suspension_composition', forbidden)
    view = build_standard_web_group_proof_view(n=n, k=k, require_catalog_match=True)
    assert view.key == 'generic-complete-proof' and view.rendered_lines
    assert set(calls) == expected and models
    for index, (model, old, prefix, reason, context, kwargs, new) in calls.items():
        step = model.steps[index]
        assert new == zero_generator_sentence(step, require_typed_factors=True)
        assert new != old and old == typed_sentence(step.conclusion, step)
        assert real(model, index, old, prefix, reason, context, **kwargs) == new
        assert real(model, index, old, prefix, reason, None, **kwargs) is None
        assert real(model, index, old, prefix, '理由, ', context, **kwargs) is None
        assert real(model, index, old, '[R999]より, ', reason, context, **kwargs) is None
        assert real(model, index, old, prefix, reason, context,
                    **dict(kwargs, protected=kwargs['protected'] | {index})) is None
        assert real(model, index, old, prefix, reason, context,
                    **dict(kwargs, suppressed=kwargs['suppressed'] | {index})) is None
        assert real(model, index, old, prefix, reason, context,
                    **dict(kwargs, lines=kwargs['lines'] + [prefix + old])) is None
        assert projection._verified_zero_suspension_sentence(step, None) is None
        old_lines = ['証明', '', prefix + old, '', '□']
        assert legacy(old_lines, model) == ['証明', '', prefix + new, '', '□']
        assert legacy(old_lines, model, {index}) == old_lines
        duplicate = old_lines[:-1] + [prefix + old, '', '□']
        assert legacy(duplicate, model) == duplicate
    if (n,k) in ((6,6),(7,6)):
        step = models[0].steps[2]
        assert typed_sentence(step.conclusion,step).startswith(r'$\Delta(')
        assert zero_generator_sentence(step) is None
        assert zero_generator_sentence(step, require_typed_factors=True) is None


def test_non_suspension_factor_formatter_rejects_even_valid_factors(monkeypatch):
    from homotopy_groups import TodaDeltaMap
    captured = []
    real = projection.project_zero_equation_sentence

    def observe(model, *args, **kwargs):
        captured.append(model)
        return real(model, *args, **kwargs)

    monkeypatch.setattr(projection, 'project_zero_equation_sentence', observe)
    build_standard_web_group_proof_view(n=6, k=4, require_catalog_match=True)
    model = captured[0]
    step = model.steps[11]
    value = step.conclusion
    assert zero_generator_sentence(step, require_typed_factors=True)
    altered = replace(step, conclusion=replace(value, map=TodaDeltaMap(value.map.source_group, value.map.target_group)))
    assert zero_generator_sentence(altered, require_typed_factors=True) is None
    assert projection._verified_zero_suspension_sentence(altered, typed_sentence(value,step)) is None
    # The public graph contract rejects partial and unresolved models.
    from phase178_r17r3_common_renderer.projection import graph_context
    for bad in (replace(model,status=ProofSearchStatus.PARTIAL), replace(model,open_goals=(value,))):
        assert graph_context(['証明'],bad,with_dependencies=True) is None
