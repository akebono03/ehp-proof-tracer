"""Shared typed composition plan: exclusive factor omission and source transfer."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase177_r17r6r1_suspension_composition_display import projection as legacy
from phase178_r17r3_common_renderer import projection
from proof import ProofRule, ProofStep
from web_group_proof import build_standard_web_group_proof_view


@pytest.mark.parametrize('n,k,factors,image,quotient,source', [
    (5, 4, {19, 20}, 21, 22, 16),
    (5, 5, {38, 39}, 40, 41, 35),
])
def test_embedded_composition_plan(n, k, factors, image, quotient, source, monkeypatch):
    real = projection.project_composite_suspension_plan
    captures = []

    def record(lines, model, order, **kwargs):
        result = real(lines, model, order, **kwargs)
        captures.append((list(lines), model, tuple(order), dict(kwargs,
                         suppressed=frozenset(kwargs['suppressed']),
                         protected=frozenset(kwargs['protected'])), (result[0], dict(result[1]))))
        return result

    def forbidden(*args, **kwargs):
        raise AssertionError('historical composition paragraph projector reached production')

    monkeypatch.setattr(projection, 'project_composite_suspension_plan', record)
    monkeypatch.setattr(legacy, 'project_suspension_composition_display', forbidden)
    view = build_standard_web_group_proof_view(n=n, k=k, require_catalog_match=True)
    assert view.key == 'generic-complete-proof' and view.rendered_lines
    assert len(captures) == 1
    lines, model, order, kwargs, plan = captures[0]
    hidden, transfers = plan
    assert hidden == factors and set(transfers) == {quotient}
    numbers, before, after = transfers[quotient]
    assert numbers == model.step_citation_numbers[source] == (8,)
    assert '[R8]を用いて, ' in after and 'また, ' in before
    assert real(lines, model, order, **kwargs) == plan
    assert not projection.project_composite_suspension_indices(lines, model, order,
               **{k:v for k,v in kwargs.items() if k != 'body_by_step'})
    assert real(lines, replace(model, status=ProofSearchStatus.PARTIAL), order, **kwargs) == (frozenset(), {})
    assert real(lines, replace(model, open_goals=(model.steps[quotient].conclusion,)), order, **kwargs) == (frozenset(), {})
    assert real(lines, model, order + (order[-1],), **kwargs) == (frozenset(), {})
    for i in factors | {image, quotient, source}:
        assert real(lines, model, order, **dict(kwargs, protected=kwargs['protected'] | {i})) == (frozenset(), {})
        assert real(lines, model, order, **dict(kwargs, suppressed=kwargs['suppressed'] | {i})) == (frozenset(), {})
    for i in factors | {image, source}:
        extra = ProofStep('outside consumer', (model.steps[i],), ProofRule.INFERENCE)
        shared = replace(model, steps=model.steps + (extra,), step_citation_numbers=model.step_citation_numbers + ((),))
        assert real(lines, shared, order, **kwargs) == (frozenset(), {})
    from phase169_r10d2_general_family_definition.family_citation import cited_family_reference_sentence
    clause = cited_family_reference_sentence(model.steps[source].conclusion)
    assert clause in lines
    assert real([x for x in lines if x != clause], model, order, **kwargs) == (frozenset(), {})
    assert real(lines, model, order, **dict(kwargs, body_by_step=dict(kwargs['body_by_step']) | {image:object()})) == (frozenset(), {})
    assert real(lines, model, tuple(i for i in order if i != quotient), **kwargs) == (frozenset(), {})
