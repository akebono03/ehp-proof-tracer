"""Public-path and fail-closed tests for a verified composite-zero display."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase175_r4r14r4_general_zero_transport.rule import RULE_NAME
from phase179_r6r1_common_renderer_refinement import projection
from proof import ProofRule, ProofStep


@pytest.fixture(scope='module')
def canonical():
    import phase165_r52_r3_web_adapter as adapter
    import phase168_r3_41p13_trust_boundary as trust
    from web_group_proof import build_standard_web_group_proof_view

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
        view = build_standard_web_group_proof_view(
            n=6, k=4, max_depth=2, mode='narrative', citation_source='model')
    assert view.key == 'generic-complete-proof'
    assert len(captures) == len(checks) == 1
    result, model, actual_view = captures[0]
    assert result.status is ProofSearchStatus.COMPLETE and not result.open_goals
    assert len(result.proven_steps) == len(checks[0].proven_steps) == len(model.steps) == 14
    assert all(a is b for a, b in zip(result.proven_steps, checks[0].proven_steps))
    assert len(model.citations) == 4
    raw, guards = [], []
    from phase178_r17r3_common_renderer import projection as common
    from phase171_r20r13_eta_sentence_layout import projection as layout
    original = common.project_typed_finite_quotient_order
    formatter = layout.format_complete_proof_sentences

    def record_order(lines, passed_model, owners, *, protected, suppressed):
        assert passed_model is model
        guards.append(frozenset(protected))
        return original(lines, passed_model, owners, protected=protected, suppressed=suppressed)

    def record_formatted(lines, passed_model, **kwargs):
        assert passed_model is model and len(guards) == 1
        assert kwargs['cited_bindings_projected'] is True
        assert kwargs['source_citations_emitted'] is True
        assert isinstance(kwargs['equation_owners'], dict)
        assert 'equation_protected' in kwargs
        output = formatter(lines, passed_model, **kwargs)
        raw.append((list(output), guards[0]))
        return output

    # Capture the formatted, unelided body without using the retired hook.
    with patch.object(projection, 'project_typed_zero_inference_elision_indices', return_value=frozenset()), \
            patch.object(common, 'project_typed_finite_quotient_order', side_effect=record_order), \
            patch.object(layout, 'format_complete_proof_sentences', side_effect=record_formatted):
        before = render_model_backed_narrative_markdown(result, model)
    assert len(raw) == 1
    return result, model, raw[0][0], raw[0][1], before, actual_view


def target_steps(model):
    final, = [s for s in model.steps if getattr(s.inference_rule, 'name', None) == RULE_NAME]
    image, relation = final.premises
    return final, image, relation, *image.premises


def expected_lines(model):
    from phase168_r3_27_typed_statement_projection import typed_sentence
    final, image, relation, first, second = target_steps(model)
    hidden = (typed_sentence(first.conclusion, first),
              typed_sentence(second.conclusion, second),
              '[R4]より, ' + typed_sentence(relation.conclusion, relation))
    retained = '[R4]より, ' + projection.zero_generator_sentence(final)
    return hidden, retained


def test_public_exact_elision_and_tree_identity(canonical):
    result, model, raw, protected, before, view = canonical
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    hidden, retained = expected_lines(model)
    ref0, body0 = before.split('\n証明\n', 1)
    rows = [s for s in body0.splitlines() if s.strip()]
    assert len([s for s in rows if s != '□']) in (11, 12)
    assert all(rows.count(s) == 1 for s in (*hidden, retained))
    start = rows.index(hidden[0])
    assert tuple(rows[start:start + 4]) == (*hidden, retained)
    after = render_model_backed_narrative_markdown(result, model)
    ref1, body1 = after.split('\n証明\n', 1)
    assert ref0 == ref1
    assert [s for s in body1.splitlines() if s.strip()] == [s for s in rows if s not in hidden]
    assert len([s for s in body1.splitlines() if s.strip()]) == len(rows) - 3
    compact = projection.project_cited_composite_zero(raw, model, protected)
    assert compact != raw
    assert projection.project_cited_composite_zero(compact, model, protected) == compact
    assert model.steps is steps and model.citations is citations and model.step_citation_numbers is numbers
    body = view.rendered_lines[next(i for i, line in enumerate(view.rendered_lines) if line.kind == 'separator') + 1:]
    final = retained.split('$')[1]
    assert sum(line.statement_latex == final and line.prefix == '[R4]より, ' for line in body) == 1
    assert all(not any(line.statement_latex == text.split('$')[1] for line in body) for text in hidden)


def test_incomplete_and_missing_citation_fail_closed(canonical):
    _, model, raw, protected, _, _ = canonical
    final, image, relation, first, second = target_steps(model)
    leaf, = relation.premises
    i, = [i for i, s in enumerate(model.steps) if s is leaf]
    numbers = list(model.step_citation_numbers)
    numbers[i] = ()
    for invalid in (replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, root_index=None),
                    replace(model, open_goals=(final.conclusion,)),
                    replace(model, step_citation_numbers=tuple(numbers)),
                    replace(model, citations=tuple(c for c in model.citations if c.number != 4))):
        assert projection.project_cited_composite_zero(raw, invalid, protected) == raw


@pytest.mark.parametrize('which', range(5))
def test_protected_steps_not_hidden(canonical, which):
    _, model, raw, protected, _, _ = canonical
    step = target_steps(model)[which]
    i, = [i for i, s in enumerate(model.steps) if s is step]
    assert projection.project_cited_composite_zero(raw, model, protected | {i}) == raw


@pytest.mark.parametrize('which', (1, 2, 3, 4))
def test_shared_premise_not_hidden(canonical, which):
    _, model, raw, protected, _, _ = canonical
    premise = target_steps(model)[which]
    extra = ProofStep('other consumer', (premise,), ProofRule.INFERENCE)
    shared = replace(model, steps=model.steps + (extra,),
                     step_citation_numbers=model.step_citation_numbers + ((),))
    assert projection.project_cited_composite_zero(raw, shared, protected) == raw


def test_ambiguous_interrupted_or_missing_display(canonical):
    _, model, raw, protected, _, _ = canonical
    hidden, retained = expected_lines(model)
    pos = raw.index(hidden[0])
    for changed in (raw[:pos] + [hidden[0], ''] + raw[pos:],
                    raw[:pos+1] + ['別の説明.'] + raw[pos+1:],
                    [s for s in raw if s != retained],
                    [s for s in raw if not s.startswith('**[R4] ')]):
        assert projection.project_cited_composite_zero(changed, model, protected) == changed
