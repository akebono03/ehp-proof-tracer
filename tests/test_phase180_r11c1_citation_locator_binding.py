"""Source-bound (4.8) citation replacement on the canonical public model."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase174_r3_r5_finite_cyclic_extension.rule import Toda48IndexTwoDoubleSuspensionStatement
from phase174_r3_r6_r3_common_narrative.projection import project_verified_index_two_statement
from phase176_r3r56_cited_source_display_isolated import projection


@pytest.fixture(scope='module')
def canonical():
    import phase165_r52_r3_web_adapter as adapter
    import phase168_r3_41p13_trust_boundary as trust
    from web_group_proof import build_standard_web_group_proof_view
    captures, checks = [], []
    real_web = adapter.build_partial_web_group_proof_view
    verify = trust.verify_proof_tree_for_narrative

    def record_web(result, **kwargs):
        view = real_web(result, **kwargs)
        captures.append((result, kwargs.get('narrative_model'), view))
        return view

    def record_trust(result, bridge, **kwargs):
        value = verify(result, bridge, **kwargs)
        checks.append(result)
        return value

    with patch.object(adapter, 'build_partial_web_group_proof_view', record_web), \
            patch.object(trust, 'verify_proof_tree_for_narrative', record_trust):
        view = build_standard_web_group_proof_view(n=5, k=3, max_depth=2,
                                                   mode='narrative', citation_source='model')
    assert view.key == 'generic-complete-proof' and len(captures) == len(checks) == 1
    result, model, _ = captures[0]
    assert result.status is ProofSearchStatus.COMPLETE and not result.open_goals
    assert len(model.steps) == len(result.proven_steps) == len(checks[0].proven_steps) == 16
    assert all(a is b for a,b in zip(result.proven_steps, checks[0].proven_steps))
    assert len(model.citations) == 7
    index, = [s for s in model.steps if type(s.conclusion) is Toda48IndexTwoDoubleSuspensionStatement]
    old = project_verified_index_two_statement(index.conclusion, index)
    source = index.premises[1]
    j, = [i for i,s in enumerate(model.steps) if s is source]
    citation, = [c for c in model.citations if c.reference.locator == '(4.8)' and j in c.step_indices]
    assert citation.number in model.step_citation_numbers[j]
    assert old and old.startswith('Toda (4.8) と ')
    new = f'[R{citation.number}]' + old[len('Toda (4.8)'):]
    return result, model, old, new, citation, j


def test_canonical_public_replaces_only_locator(canonical):
    result, model, old, new, citation, j = canonical
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    with patch.object(projection, 'project_owned_cited_index_two_locator', side_effect=lambda lines, model, owners: lines):
        before = render_model_backed_narrative_markdown(result, model)
    after = render_model_backed_narrative_markdown(result, model)
    ref, body = before.split('\n証明\n',1)
    ref_after, body_after = after.split('\n証明\n',1)
    tag = f'[R{citation.number}]'
    anchors = (old, tag + 'より, ' + old, tag + 'を用いて, ' + old)
    assert sum(line in anchors for line in body.splitlines()) == 1
    assert ref == ref_after
    assert body_after.splitlines() == [new if line in anchors else line for line in body.splitlines()]
    assert (model.steps, model.citations, model.step_citation_numbers) == (steps, citations, numbers)
    assert all(a is b for a,b in zip(model.steps, steps))


def test_partial_missing_ownership_and_wrong_locator_fail_closed(canonical):
    _, model, old, new, citation, j = canonical
    lines = ['使用する結果', '', '証明', '', old, '', '□']
    assert projection.project_cited_index_two_locator(lines, model)[4] == new
    missing = tuple(() if i == j else ns for i,ns in enumerate(model.step_citation_numbers))
    wrong = replace(citation, reference=replace(citation.reference, locator='(9.9)'))
    for altered in (replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, root_index=None),
                    replace(model, open_goals=(model.target,)),
                    replace(model, step_citation_numbers=missing),
                    replace(model, citations=tuple(wrong if c is citation else c for c in model.citations))):
        assert projection.project_cited_index_two_locator(lines, altered) == lines


def test_reference_duplicate_wrong_tag_and_idempotence(canonical):
    _, model, old, new, citation, _ = canonical
    lines = [old, '', '証明', '', old, '', '□']
    expected = [old, '', '証明', '', new, '', '□']
    assert projection.project_cited_index_two_locator(lines, model) == expected
    assert projection.project_cited_index_two_locator(expected, model) == expected
    duplicate = lines[:-1] + [old, '', '□']
    assert projection.project_cited_index_two_locator(duplicate, model) == duplicate
    wrong_tag = next(c.number for c in model.citations if c.number != citation.number)
    unrelated = [old, '', '証明', '', f'[R{wrong_tag}]より, ' + old, '', '□']
    assert projection.project_cited_index_two_locator(unrelated, model) == unrelated


def test_owned_locator_requires_actual_body_owner(canonical):
    _, model, old, new, citation, j = canonical
    index, = [i for i, step in enumerate(model.steps)
              if type(step.conclusion) is Toda48IndexTwoDoubleSuspensionStatement]
    for text in (old, f'[R{citation.number}]より, ' + old,
                 f'[R{citation.number}]を用いて, ' + old):
        lines = [old, '', '証明', '', text, '', '□']
        owners = {index: (4, text)}
        expected = [old, '', '証明', '', new, '', '□']
        assert projection.project_owned_cited_index_two_locator(lines, model, owners) == expected
        assert projection.project_cited_index_two_locator(lines, model) == expected
        assert lines[4] == text and owners == {index: (4, text)}
        for invalid in (None, {}, {index: (0, old)}, {index: (4, 'wrong')},
                        {index: (5, text)}, {index: (True, text)}):
            assert projection.project_owned_cited_index_two_locator(lines, model, invalid) == lines
        duplicate = lines[:-1] + [text, '', '□']
        assert projection.project_owned_cited_index_two_locator(duplicate, model, owners) == duplicate
        assert projection.project_owned_cited_index_two_locator(expected, model, owners) == expected
        assert projection.project_owned_cited_index_two_locator(
            lines, replace(model, status=ProofSearchStatus.PARTIAL), owners) == lines
        assert projection.project_owned_cited_index_two_locator(
            lines, replace(model, root_index=None), owners) == lines
        missing = tuple(() if i == j else ns for i, ns in enumerate(model.step_citation_numbers))
        assert projection.project_owned_cited_index_two_locator(
            lines, replace(model, step_citation_numbers=missing), owners) == lines
