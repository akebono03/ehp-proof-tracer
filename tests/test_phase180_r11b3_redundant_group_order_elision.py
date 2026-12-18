"""Real completed public models and negative guards for presentation cardinality."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase178_r6_finite_group_cardinality_isolated.rule import RULE_NAME, cardinality_inputs
from phase179_r18_common_finite_order_renderer import projection
from proof import ProofRule, ProofStep
from web_group_proof_common import _group_proof_statement_latex

CASES = ((3, 3, ((4, 2), (5, 3))),
         (3, 6, ((9, 5), (7, 2))),
         (3, 7, ((10, 5), (8, 2))))


def body_rows(markdown):
    return [row for row in markdown.split('\n証明\n', 1)[1].splitlines() if row.strip()]


def find_cardinalities(model, groups):
    found = []
    for degree, sphere in groups:
        matches = [s for s in model.steps
                   if getattr(s.inference_rule, 'name', None) == RULE_NAME
                   and type(s.conclusion) is projection.FiniteGroupCardinality
                   and s.conclusion.group.group_dimension == degree
                   and s.conclusion.group.sphere_dimension == sphere]
        assert len(matches) == 1, (degree, sphere, len(matches))
        step, = matches
        assert step.conclusion.order == 2
        assert len(step.premises) == 1
        assert cardinality_inputs(step.conclusion, step.premises[0].conclusion) == (step.premises[0].conclusion,)
        found.append(step)
    return tuple(found)


def standalone_line(rows, step):
    formula = '$' + projection.finite_statement_latex(step.conclusion) + '$.'
    hits = [line for line in rows if line == formula or line.endswith('より, ' + formula)]
    assert len(hits) == 1, (formula, hits)
    return hits[0]


@pytest.fixture(scope='module', params=CASES, ids=['pi63', 'pi93', 'pi103'])
def canonical(request):
    import phase165_r52_r3_web_adapter as adapter
    import phase168_r3_41p13_trust_boundary as trust
    from web_group_proof import build_standard_web_group_proof_view

    n, k, groups = request.param
    captures, checks = [], []
    web = adapter.build_partial_web_group_proof_view
    verify = trust.verify_proof_tree_for_narrative

    def record_web(result, **kwargs):
        view = web(result, **kwargs)
        captures.append((result, kwargs.get('narrative_model'), view))
        return view

    def record_trust(result, bridge, **kwargs):
        value = verify(result, bridge, **kwargs)
        checks.append(result)
        return value

    with patch.object(adapter, 'build_partial_web_group_proof_view', record_web), \
            patch.object(trust, 'verify_proof_tree_for_narrative', record_trust):
        view = build_standard_web_group_proof_view(n=n, k=k, max_depth=2,
                                                   mode='narrative', citation_source='model')
    assert view.key == 'generic-complete-proof' and len(captures) == len(checks) == 1
    result, model, actual_view = captures[0]
    assert result.status is ProofSearchStatus.COMPLETE and not result.open_goals
    assert len(result.proven_steps) == len(checks[0].proven_steps) == len(model.steps)
    assert all(a is b for a,b in zip(result.proven_steps, checks[0].proven_steps))
    cards = find_cardinalities(model, groups)
    raw = []

    original = projection.project_owned_redundant_group_order_lines
    def without_elision(lines, passed_model, owners):
        assert passed_model is model
        result = original(lines, passed_model, owners)
        assert result is not None
        projected, updated, ledger = result
        assert projected == projection.project_redundant_group_order_lines(lines, model)
        assert set(updated) | {r.plan.suppressed_index for r in ledger} == set(owners)
        assert not set(updated) & {r.plan.suppressed_index for r in ledger}
        assert len(ledger) == 2
        raw.append(list(lines))
        return lines, dict(owners), ()

    with patch.object(projection, 'project_owned_redundant_group_order_lines', side_effect=without_elision):
        before = render_model_backed_narrative_markdown(result, model)
    assert len(raw) == 1
    return result, model, actual_view, cards, raw[0], before


def test_public_removes_only_two_standalone_orders(canonical):
    result, model, view, cards, raw, before = canonical
    old_ref, _ = before.split('\n証明\n', 1)
    rows = body_rows(before)
    hidden = tuple(standalone_line(rows, s) for s in cards)
    identity = model.steps, model.citations, model.step_citation_numbers
    after = render_model_backed_narrative_markdown(result, model)
    assert after.split('\n証明\n', 1)[0] == old_ref
    assert body_rows(after) == [line for line in rows if line not in hidden]
    assert any('は単射' in line and '|' in line for line in rows)
    assert all(line in body_rows(after) for line in rows if '|' in line and line not in hidden)
    compact = projection.project_redundant_group_order_lines(raw, model)
    assert compact != raw
    assert projection.project_redundant_group_order_lines(compact, model) == compact
    assert all(a is b for a,b in zip(identity, (model.steps, model.citations, model.step_citation_numbers)))
    boundary = next(i for i, line in enumerate(view.rendered_lines) if line.kind == 'separator')
    body = view.rendered_lines[boundary + 1:]
    assert all(not any(line.statement_latex == projection.finite_statement_latex(s.conclusion)
                       for line in body) for s in cards)


def test_incomplete_bad_root_and_source_fail_closed(canonical):
    _, model, _, cards, raw, _ = canonical
    for invalid in (replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, open_goals=(cards[0].conclusion,)),
                    replace(model, root_index=None),
                    replace(model, citations=())):
        assert projection.project_redundant_group_order_lines(raw, invalid) == raw


def test_missing_presentation_and_ambiguous_order_preserved(canonical):
    _, model, _, cards, raw, _ = canonical
    card = cards[0]
    hidden = standalone_line(raw[raw.index('証明') + 1:], card)
    latex, fallback = _group_proof_statement_latex(card.premises[0].conclusion)
    assert latex and fallback is None
    sentence = '$' + latex + '$.'
    body = raw.index('証明')
    missing = [s for i,s in enumerate(raw) if i <= body or not s.endswith(sentence)]
    assert len(missing) < len(raw)
    assert hidden in projection.project_redundant_group_order_lines(missing, model)
    pos = raw.index(hidden)
    duplicate = raw[:pos] + [hidden, ''] + raw[pos:]
    assert projection.project_redundant_group_order_lines(duplicate, model).count(hidden) == 2
    intervening = raw[:pos + 1] + ['別の説明.'] + raw[pos + 1:]
    assert hidden in projection.project_redundant_group_order_lines(intervening, model)


def test_duplicate_typed_cardinality_cannot_own_one_line(canonical):
    _, model, _, cards, raw, _ = canonical
    card = cards[0]
    hidden = standalone_line(raw[raw.index('証明') + 1:], card)
    extra = replace(card, note='independent synthetic display witness')
    altered = replace(model, steps=model.steps + (extra,),
                      step_citation_numbers=model.step_citation_numbers + ((),))
    assert hidden in projection.project_redundant_group_order_lines(raw, altered)


def test_root_cardinality_is_not_elided(canonical):
    _, model, _, cards, raw, _ = canonical
    card = cards[0]
    idx, = [i for i,s in enumerate(model.steps) if s is card]
    hidden = standalone_line(raw[raw.index('証明') + 1:], card)
    assert hidden in projection.project_redundant_group_order_lines(raw, replace(model, root_index=idx))


def test_shared_dependency_context_is_used(canonical, monkeypatch):
    from phase178_r17r3_common_renderer import projection as common

    _, model, _, _, raw, _ = canonical
    real = common.graph_context
    calls = []

    def record(lines, passed_model, *, with_dependencies=False):
        calls.append((passed_model is model, with_dependencies))
        return real(lines, passed_model, with_dependencies=with_dependencies)

    monkeypatch.setattr(common, 'graph_context', record)
    assert projection.project_redundant_group_order_lines(raw, model) != raw
    assert calls == [(True, True)]


def test_existing_citation_number_with_wrong_step_owner_fails_closed(canonical):
    _, model, _, _, raw, _ = canonical
    index, number = next((i, ns[0]) for i, ns in enumerate(model.step_citation_numbers) if ns)
    wrong = tuple(replace(citation, step_indices=tuple(j for j in citation.step_indices if j != index))
                  if citation.number == number else citation for citation in model.citations)
    assert any(c.number == number for c in wrong)
    assert all(index not in c.step_indices for c in wrong if c.number == number)
    assert projection.project_redundant_group_order_lines(raw, replace(model, citations=wrong)) == raw
