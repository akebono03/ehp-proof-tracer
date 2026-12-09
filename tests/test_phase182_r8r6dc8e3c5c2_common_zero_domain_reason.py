"""Checked early zero-domain reason and no production paragraph hook."""
from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase179_r6r1_common_renderer_refinement import projection
from web_group_proof import build_standard_web_group_proof_view


@pytest.mark.parametrize('n,k,expected', [(3, 7, 17), (4, 7, 5)])
def test_zero_domain_reason_public_and_guards(n, k, expected, monkeypatch):
    original = projection.project_zero_domain_reason
    observed = []

    def record(model, index, sentence, prefix, reason, context, **kwargs):
        value = original(model, index, sentence, prefix, reason, context, **kwargs)
        if value is not None:
            observed.append((model, index, sentence, prefix, reason, context,
                             dict(kwargs, lines=list(kwargs['lines']),
                                  protected=frozenset(kwargs['protected']), suppressed=frozenset(kwargs['suppressed'])), value))
        return value

    def forbidden(*args, **kwargs):
        raise AssertionError('historical zero reason hook reached production')

    monkeypatch.setattr(projection, 'project_zero_domain_reason', record)
    monkeypatch.setattr(projection, 'project_zero_reason_lines', forbidden)
    view = build_standard_web_group_proof_view(n=n, k=k, require_catalog_match=True)
    assert view.key == 'generic-complete-proof'
    (model, index, sentence, prefix, reason, context, kwargs, value), = observed
    assert index == expected and value == 'よって, '
    assert sum(line.prefix == value and line.statement_latex == sentence.split('$')[1]
               for line in view.rendered_lines) == 1
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    assert original(model, index, sentence, prefix, reason, context, **kwargs) == value
    assert model.steps is steps and model.citations is citations and model.step_citation_numbers is numbers
    parent, = context[1][index]
    for i in (parent, index):
        assert original(model, index, sentence, prefix, reason, context,
                        **dict(kwargs, protected=kwargs['protected'] | {i})) is None
        assert original(model, index, sentence, prefix, reason, context,
                        **dict(kwargs, suppressed=kwargs['suppressed'] | {i})) is None
    assert original(model, index, sentence, '[R999]より, ', reason, context, **kwargs) is None
    assert original(model, index, sentence, prefix, '別の理由, ', context, **kwargs) is None
    assert original(model, index, sentence, prefix, reason, None, **kwargs) is None
    lines = kwargs['lines']
    for altered in (lines[:-2], lines + ['別の説明.', ''], lines + lines[-2:]):
        assert original(model, index, sentence, prefix, reason, context,
                        **dict(kwargs, lines=altered)) is None
    for invalid in (replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, open_goals=(steps[index].conclusion,))):
        assert projection.graph_context(lines, invalid, with_dependencies=True) is None


def test_statement_uses_same_reason_site_without_legacy_hook(monkeypatch):
    from web_statement_proof import LEMMA52, build_standard_web_statement_proof_view
    real = projection.project_zero_domain_reason
    calls = []

    def observe(*args, **kwargs):
        result = real(*args, **kwargs)
        calls.append(result)
        return result

    def forbidden(*args, **kwargs):
        raise AssertionError('legacy reason hook reached statement renderer')

    monkeypatch.setattr(projection, 'project_zero_domain_reason', observe)
    monkeypatch.setattr(projection, 'project_zero_reason_lines', forbidden)
    view = build_standard_web_statement_proof_view(LEMMA52)
    assert view.rendered_lines and len(view.trace) == 95
    # Multi-root graphs fail closed at the existing shared graph guard.
    assert all(value is None for value in calls)
