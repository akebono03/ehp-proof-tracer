"""Actual common-emission ownership, independent typed order, and fail-closed guards."""
from collections import Counter
from dataclasses import replace

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer import projection
from phase178_r17_finite_cyclic_quotient_isolated.rule import RULE_NAME
from proof import ProofRule, ProofStep
from web_group_proof import build_standard_web_group_proof_view


def test_common_quotient_order_from_actual_emission(monkeypatch):
    actual = projection.project_typed_finite_quotient_order
    captures = []

    def capture(lines, model, owners, *, protected, suppressed):
        after = actual(lines, model, owners, protected=protected, suppressed=suppressed)
        captures.append((list(lines), model, dict(owners), frozenset(protected),
                         frozenset(suppressed), list(after)))
        return after

    def forbidden(*args, **kwargs):
        raise AssertionError('legacy quotient paragraph hook reached production')

    monkeypatch.setattr(projection, 'project_typed_finite_quotient_order', capture)
    monkeypatch.setattr(projection, 'project_finite_quotient_order', forbidden)
    view = build_standard_web_group_proof_view(n=5, k=6, require_catalog_match=True)
    assert view.key == 'generic-complete-proof' and view.rendered_lines
    assert len(captures) == 1
    lines, model, owners, protected, suppressed, after = captures[0]
    q, = [i for i, s in enumerate(model.steps) if getattr(s.inference_rule, 'name', None) == RULE_NAME]
    image, = [i for i, s in enumerate(model.steps) if s is model.steps[q].premises[-1]]
    assert (image, q, model.root_index) == (15, 16, 17)
    pos, text = owners[image]
    anchor, reason = owners[q]
    assert pos < anchor and after.index(reason) < after.index(text)
    assert Counter(lines) == Counter(after) and '[R6]より, ' in text
    assert actual(lines, model, owners, protected=protected, suppressed=suppressed) == after
    assert actual(after, model, owners, protected=protected, suppressed=suppressed) == after
    cases = (
        (lines, model, owners, protected | {image}, suppressed),
        (lines, model, owners, protected | {q}, suppressed),
        (lines, model, owners, protected, suppressed | {image}),
        (lines, model, owners, protected, suppressed | {q}),
        (lines, model, {i: v for i, v in owners.items() if i != image}, protected, suppressed),
        (lines + [text], model, owners, protected, suppressed),
        (lines[:pos+1] + ['intervening sentence'] + lines[pos+2:], model, owners, protected, suppressed),
        (lines, model, dict(owners) | {q: (anchor, reason + ' changed')}, protected, suppressed),
        (lines, replace(model, status=ProofSearchStatus.PARTIAL), owners, protected, suppressed),
        (lines, replace(model, open_goals=(model.steps[q].conclusion,)), owners, protected, suppressed),
    )
    extra = ProofStep('other consumer', (model.steps[image],), ProofRule.INFERENCE)
    shared = replace(model, steps=model.steps + (extra,), step_citation_numbers=model.step_citation_numbers + ((),))
    cases += ((lines, shared, owners, protected, suppressed),)
    for body, candidate, bindings, guard, hidden in cases:
        assert actual(body, candidate, bindings, protected=guard, suppressed=hidden) == body
