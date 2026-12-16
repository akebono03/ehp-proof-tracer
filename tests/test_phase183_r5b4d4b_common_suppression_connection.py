"""Common production connection and bound-row protection for complete proofs."""
from types import SimpleNamespace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase176_r3r55_equality_display_isolated import projection as equality
from proof import ProofRule, Relation
from expression import GeneratorSymbol, HomotopyElement


def _model():
    def step(*premises, rule=ProofRule.INFERENCE):
        return SimpleNamespace(premises=premises, rule=rule)
    a = step(rule=ProofRule.GIVEN)
    b = step(a)
    c = step(b)
    d = step(c)
    e = step(d)
    f = step(e)
    g = step(c)
    h = step(g)
    return SimpleNamespace(status=ProofSearchStatus.COMPLETE, open_goals=(),
        steps=(a,b,c,d,e,f,g,h), root_index=None, root_indices=(5,7),
        hypothesis_indices=(), step_citation_numbers=((1,),(),(),(),(),(),(),()))


def test_bound_protection_preserves_source_roots_and_cross_section():
    model = _model()
    order = tuple(range(8))
    blocked = equality.bound_suppression_protection(model, order, dict.fromkeys(order), order)
    assert blocked == frozenset({1,4,5,6,7})
    # Ordinary internal steps remain eligible; do not disable scoped planning.
    assert not {2,3}.intersection(blocked)


@pytest.mark.parametrize('mode', ['reserved', 'missing', 'representative', 'partial', 'invalid'])
def test_bound_protection_preserves_existing_display_commitments(mode):
    model = _model()
    order = tuple(range(8))
    body = dict.fromkeys(order)
    reps, reserved = order, ()
    if mode == 'reserved':
        reserved = (3,)
    elif mode == 'missing':
        del body[2]
    elif mode == 'representative':
        reps = (0,1,2,2,4,5,6,7)
    elif mode == 'partial':
        model.status = ProofSearchStatus.PARTIAL
    else:
        reps = (0,1,3,3,4,5,6,7)
    blocked = equality.bound_suppression_protection(model, order, body, reps, reserved)
    if mode == 'reserved':
        assert {0,1,2,3} <= blocked
    elif mode == 'missing':
        assert 2 in blocked
    elif mode == 'representative':
        assert {2,3} <= blocked
    else:
        assert blocked == frozenset(order)


def test_bound_protection_still_allows_internal_symmetry(monkeypatch):
    model = _model()
    a, b, c = (HomotopyElement(n, 4, 5, 4, GeneratorSymbol(n, 4))
               for n in ('a', 'b', 'c'))
    for step, conclusion in zip(model.steps, (Relation(a,c), Relation(a,c),
            Relation(a,b), Relation(b,a), Relation(b,c), Relation(a,c),
            Relation(a,c), Relation(b,c))):
        step.conclusion = conclusion
        step.inference_rule = object() if step.rule is ProofRule.INFERENCE else None
    monkeypatch.setattr(equality, 'rendered_math', lambda rel: 'a=b')
    order = tuple(range(len(model.steps)))
    protected = equality.bound_suppression_protection(model, order, dict.fromkeys(order), order)
    assert equality.plan_equality_suppression(model, order, protected=protected) == {
        3: equality.EqualitySuppression('symmetry_of_retained_equality', (2,), (2,))}


def test_actual_statement_calls_same_plan_and_preserves_existing_projections(monkeypatch):
    from web_app import create_app
    from phase168_r3_29_order_projection import project_step_representatives
    real = equality.plan_equality_suppression
    calls = []
    reserved = set()
    for name in ('project_zero_transfer_chains', 'project_quantified_zero_chains'):
        original = getattr(equality, name)
        def capture_zero(*args, _original=original, **kwargs):
            hidden, replaced = _original(*args, **kwargs)
            reserved.update(hidden)
            reserved.update(replaced)
            return hidden, replaced
        monkeypatch.setattr(equality, name, capture_zero)
    def capture(model, order, already_hidden=(), protected=()):
        assert model.root_index is None
        assert len(model.root_indices) == 4
        reps = project_step_representatives(model)
        assert set(model.root_indices) | set(model.hypothesis_indices) | reserved <= set(protected)
        assert all(i in protected and r in protected for i,r in enumerate(reps) if i != r)
        plan = real(model, order, already_hidden, protected)
        assert plan == {}
        calls.append(True)
        return plan
    def legacy(*args, **kwargs):
        pytest.fail('Legacy adapter used in production')
    monkeypatch.setattr(equality, 'plan_equality_suppression', capture)
    monkeypatch.setattr(equality, 'project_redundant_equalities', legacy)
    app = create_app()
    app.config.update(TESTING=True)
    response = app.test_client().get('/statements?chapter=5&statement=lemma-5-2')
    assert response.status_code == 200 and calls == [True]
