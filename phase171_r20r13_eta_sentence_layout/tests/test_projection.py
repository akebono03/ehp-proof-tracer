"""Sentence layout unit checks and canonical public-search integration."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from phase171_r20r13_eta_sentence_layout.projection import (
    _split_outside_math_at_period,
    combine_adjacent_verified_eta_sentences,
    format_complete_proof_sentences,
    split_completed_proof_sentences,
    verified_eta_display_sentences,
)


def test_periods_are_newlines_only_in_proof_body():
    lines = [
        "使用する結果", "", "[R1] Proposition 5.6.", "",
        "証明", "", "最初の理由. 次の理由. $E(\\eta_{2})=\\eta_{3}$.",
        "", "□",
    ]
    actual = split_completed_proof_sentences(lines)
    assert "[R1] Proposition 5.6." in actual
    assert "最初の理由." in actual
    assert "次の理由." in actual
    assert r"$E(\eta_{2})=\eta_{3}$." in actual
    assert "最初の理由. 次の理由." not in actual


def test_periods_inside_math_and_decimals_remain_intact():
    assert _split_outside_math_at_period(r"$x=1. 2$ を用いる. 次を示す.") == [
        r"$x=1. 2$ を用いる.", "次を示す."
    ]
    assert _split_outside_math_at_period("値は3.14である. 次を示す.") == [
        "値は3.14である.", "次を示す."
    ]
    assert _split_outside_math_at_period("位数は2. また群は有限.") == [
        "位数は2.", "また群は有限."
    ]


def test_uncertified_eta_lines_are_not_merged():
    from phase165_r52_partial_proof import ProofSearchStatus
    model = SimpleNamespace(steps=(), root_index=None,
                            status=ProofSearchStatus.PARTIAL, open_goals=(),
                            citations=(), step_citation_numbers=())
    lines = ["証明", "", r"[R3]より, $E(\eta_{2})=\eta_{3}$.", "",
             r"[R3]より, $E(\eta_{3}^{2})=\eta_{4}^{2}$."]
    assert combine_adjacent_verified_eta_sentences(lines, model) == lines
    assert format_complete_proof_sentences(lines, model) == lines


@pytest.fixture(scope="module")
def canonical_pi63():
    from phase165_r52_partial_proof import ProofSearchStatus
    from phase165_r52_r9_shared_math import build_shared_typed_bridge
    from phase165_r55_nk_only_goal import search_group_from_registered_goal
    from phase166_r3t_goal_source_binding.goal_source import resolve_specialized_goal_citing_id
    from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
    from phase168_r3_41p13_trust_boundary import verify_proof_tree_for_narrative
    original = build_shared_typed_bridge()
    contexts = []
    result = search_group_from_registered_goal(
        n=3, k=3, bridge=original, context_sink=contexts.append,
    )
    assert result.status is ProofSearchStatus.COMPLETE
    assert not result.open_goals
    assert len(contexts) == 1
    citing = resolve_specialized_goal_citing_id(original, result.conclusion)
    assert citing is not None
    verify_proof_tree_for_narrative(result, contexts[0], citing_assertion_id=citing)
    return result, build_linked_proof_narrative_model(result, contexts[0])


def test_real_derived_eta_prose_has_verified_citation(canonical_pi63):
    _, model = canonical_pi63
    eligible = verified_eta_display_sentences(model)
    assert len(eligible) >= 3
    assert sum(line.startswith("[R3]より, $E(") for line in eligible) >= 3


def test_real_public_proof_joins_eta_and_retains_order_four(canonical_pi63):
    from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
    from unittest.mock import patch
    from phase171_r20r13_eta_sentence_layout import projection
    result, model = canonical_pi63
    # Exercise the historical text-keyed view explicitly when comparing with
    # the historical uncompressed double-image presentation. Production must
    # not bypass the order-summary protection when that projection is disabled.
    real_format = projection.format_complete_proof_sentences

    def compatibility(lines, model, **kwargs):
        kwargs.pop('equation_owners', None)
        kwargs.pop('equation_protected', None)
        return real_format(lines, model, **kwargs)

    with patch.object(projection, 'format_complete_proof_sentences', side_effect=compatibility), patch.object(
            projection, 'project_cited_double_image', side_effect=lambda lines, model: lines):
        original = render_model_backed_narrative_markdown(result, model)
    markdown = render_model_backed_narrative_markdown(result, model)
    refs, body = markdown.split("\n証明\n", 1)
    old_refs, old_body = original.split("\n証明\n", 1)
    eligible = verified_eta_display_sentences(model)
    assert len(model.citations) == 11 and len(model.steps) == 60
    assert refs == old_refs
    assert "[R3] Chapter V, i)." in refs
    assert r"\operatorname{ord}" in body
    assert r"\neq0" in body
    assert r"\quad E(" in old_body
    assert r"[R3], [R5]より, $2\nu' = E\left(\eta_{2}^{3}\right)$." in body
    assert r"\quad E(" not in body
    assert any(source not in body for source in eligible if source.startswith("[R3]より,"))
    assert "による導出も同じ群構造を示す" not in body


def test_owned_grouping_on_verified_public_proof():
    from dataclasses import replace
    from unittest.mock import patch
    from phase165_r52_partial_proof import ProofSearchStatus
    import phase168_r3_5_model_renderer as renderer
    from web_group_proof import build_standard_web_group_proof_view
    from phase171_r20r13_eta_sentence_layout import projection

    render_model_backed_narrative_markdown = renderer.render_model_backed_narrative_markdown
    captured = []

    def record(result, model):
        captured.append((result, model))
        return render_model_backed_narrative_markdown(result, model)

    with patch.object(renderer, 'render_model_backed_narrative_markdown', record):
        view = build_standard_web_group_proof_view(n=3, k=5, require_catalog_match=True)
    assert view.key == 'generic-complete-proof' and not view.partial_result
    (result, model), = captured
    from phase176_r3r59r3_definitional_suspension_elision_isolated import projection as elision
    from phase176_r3r60r1_citation_premise_elision_isolated import projection as citation_elision

    saved_steps = model.steps
    saved_citations = model.citations
    saved_numbers = model.step_citation_numbers
    citation_snapshot = tuple((c.number, c.reference, c.step_indices, c.assertion_ids,
                               c.reference_ids, c.statement_bodies) for c in model.citations)
    real = projection.project_owned_cited_equations
    real_elision = elision.project_definitional_suspension_elision
    real_citation_elision = citation_elision.project_citation_premise_elision
    recorded, downstream, citation_events = [], [], []

    def observe_citation_elision(markdown, model):
        output, plan = real_citation_elision(markdown, model)
        citation_events.append((markdown, output, plan))
        return output, plan

    def observe_elision(markdown, model):
        output, plan = real_elision(markdown, model)
        downstream.append((markdown, output, plan))
        return output, plan

    def observe(lines, model, owners, protected):
        before = dict(owners)
        output = real(lines, model, owners, protected)
        recorded.append((list(lines), model, before, dict(owners), frozenset(protected), output))
        return output

    def forbidden(*args, **kwargs):
        raise AssertionError('Historical eta text lookup reached production')

    with patch.object(projection, 'project_owned_cited_equations', side_effect=observe), patch.object(
            projection, 'combine_adjacent_verified_eta_sentences', side_effect=forbidden), patch.object(
            elision, 'project_definitional_suspension_elision', side_effect=observe_elision), patch.object(
            citation_elision, 'project_citation_premise_elision', side_effect=observe_citation_elision):
        markdown = render_model_backed_narrative_markdown(result, model)
    (lines, actual, owners, after_owners, protected, output), = recorded
    assert actual is model
    entries = projection.verified_eta_step_sentences(model)
    indices = [i for i in entries if i in owners and owners[i][1] in lines]
    assert len(indices) == 3
    indices.sort(key=lambda i: owners[i][0])
    assert indices == [29, 36, 43]
    tag = entries[indices[0]][0]
    expected = tag + '$' + r',\quad '.join(entries[i][1] for i in indices) + '$.'
    assert output != lines and output.count(expected) == 1
    assert (len(lines), len(output)) == (95, 91)
    assert set(owners) - set(after_owners) == set(indices)
    assert set(after_owners) == set(owners) - set(indices)
    assert {i: (owners[i][0], after_owners[i][0]) for i in after_owners
            if owners[i] != after_owners[i]} == {56: (88, 84), 58: (90, 86), 61: (92, 88)}
    assert all(output[p] == text for p, text in after_owners.values())
    assert len({p for p, text in after_owners.values()}) == len(after_owners)
    assert 82 not in {p for p, text in after_owners.values()}
    # Reference preservation belongs at the grouping boundary, before R59/R60.
    boundary = lines.index('証明')
    assert output.index('証明') == boundary
    assert output[:boundary+1] == lines[:boundary+1]
    (elision_input, elision_output, plan), = downstream
    assert plan['witness_indices'] == indices
    assert expected in elision_input and expected not in elision_output
    assert expected in plan['removed_sentences']
    (citation_input, citation_output, citation_plan), = citation_events
    assert citation_input == elision_output
    assert citation_plan['removed_reference'] == 9
    family_heading = '**[R9] Chapter V, iii).**'
    assert family_heading in citation_input.splitlines()
    assert family_heading not in citation_output.splitlines()
    assert all(lines[owners[i][0]] == owners[i][1] for i in indices)

    def unchanged(rows, passed_model, current_owners, excluded):
        snapshot = dict(current_owners)
        assert real(rows, passed_model, current_owners, excluded) == rows
        assert current_owners == snapshot

    unchanged(output, model, after_owners, protected)
    unchanged(lines, model, {}, protected)
    middle = indices[1]
    unchanged(lines, model, owners, protected | {middle})
    unchanged(lines, model, {i:v for i,v in owners.items() if i != middle}, protected)
    wrong = dict(owners)
    wrong[middle] = (owners[middle][0]+1, owners[middle][1])
    unchanged(lines, model, wrong, protected)
    wrong = dict(owners)
    wrong[middle] = (owners[middle][0], owners[indices[0]][1])
    unchanged(lines, model, wrong, protected)
    wrong = dict(owners)
    wrong[len(model.steps)] = owners[middle]
    unchanged(lines, model, wrong, protected)
    unchanged(lines, replace(model, status=ProofSearchStatus.PARTIAL), owners, protected)
    unchanged(lines, replace(model, citations=()), owners, protected)
    unchanged(lines, replace(model, root_index=None), owners, protected)
    blocked = list(lines)
    blocked[owners[middle][0]] = '別の証明済み等式.'
    unchanged(blocked, model, owners, protected)
    downstream.clear()
    citation_events.clear()
    with patch.object(projection, 'project_owned_cited_equations', side_effect=lambda lines,*args: lines), patch.object(
            elision, 'project_definitional_suspension_elision', side_effect=observe_elision), patch.object(
            citation_elision, 'project_citation_premise_elision', side_effect=observe_citation_elision):
        ordinary = render_model_backed_narrative_markdown(result, model)
    assert ordinary != markdown and expected not in ordinary
    (ordinary_elision_input, ordinary_elision_output, ordinary_plan), = downstream
    assert ordinary_plan == {} and ordinary_elision_output == ordinary_elision_input
    (ordinary_citation_input, ordinary_citation_output, ordinary_citation_plan), = citation_events
    assert ordinary_citation_input == ordinary_elision_output
    assert ordinary_citation_plan == {} and ordinary_citation_output == ordinary_citation_input
    # Disabling grouping blocks the dependent display-only removals.
    assert family_heading in ordinary.split('\n証明\n', 1)[0].splitlines()
    assert family_heading not in markdown.split('\n証明\n', 1)[0].splitlines()
    assert model.steps is saved_steps
    assert model.citations is saved_citations
    assert model.step_citation_numbers is saved_numbers
    assert tuple((c.number, c.reference, c.step_indices, c.assertion_ids,
                  c.reference_ids, c.statement_bodies) for c in model.citations) == citation_snapshot


def test_common_equation_grouping_preserves_all_math_and_boundaries():
    from phase179_r33_common_equality_chain_renderer.projection import group_cited_equation_rows

    lines = ['証明', '', '[R1]より, $a=b$.', '', '[R1]より, $c=d$.', '', '[R2]より, $e=f$.', '', '□']
    rows = {2:('[R1]より, ','a=b'), 4:('[R1]より, ','c=d'), 6:('[R2]より, ','e=f')}
    assert group_cited_equation_rows(lines, rows) == [
        '証明', '', r'[R1]より, $a=b,\quad c=d$.', '', '[R2]より, $e=f$.', '', '□']
    assert group_cited_equation_rows(lines, {2:rows[2],6:rows[6]}) == lines
    assert lines[2] == '[R1]より, $a=b$.'


def test_common_grouping_synchronizes_owners():
    from phase179_r33_common_equality_chain_renderer.projection import group_cited_equation_rows

    lines = ['証明', '', '[R1]より, $a=b$.', '', '[R1]より, $c=d$.', '',
             '[R2]より, $e=f$.', '', '[R2]より, $g=h$.', '', 'tail', '', '□']
    before = list(lines)
    rows = {2: ('[R1]より, ', 'a=b'), 4: ('[R1]より, ', 'c=d'),
            6: ('[R2]より, ', 'e=f'), 8: ('[R2]より, ', 'g=h')}
    owners = {i: (i, lines[i]) for i in (2, 4, 6, 8, 10)}
    expected = ['証明', '', r'[R1]より, $a=b,\quad c=d$.', '',
                r'[R2]より, $e=f,\quad g=h$.', '', 'tail', '', '□']
    assert group_cited_equation_rows(lines, rows) == expected
    assert group_cited_equation_rows(lines, rows, owners=owners) == expected
    assert owners == {10: (6, 'tail')}
    assert lines == before

    unmerged = {2: (2, lines[2]), 6: (6, lines[6]), 10: (10, lines[10])}
    snapshot = dict(unmerged)
    assert group_cited_equation_rows(lines, {2: rows[2], 6: rows[6]}, owners=unmerged) == lines
    assert unmerged == snapshot

    # Equal-valued rows outside the edit retain their own actual occurrences.
    repeated = ['same', '', '[R1]より, $a=b$.', '', '[R1]より, $c=d$.', '', 'same']
    owners = {1: (0, 'same'), 2: (2, repeated[2]), 3: (4, repeated[4]), 4: (6, 'same')}
    assert group_cited_equation_rows(repeated, {2: rows[2], 4: rows[4]}, owners=owners) == [
        'same', '', r'[R1]より, $a=b,\quad c=d$.', '', 'same']
    assert owners == {1: (0, 'same'), 4: (4, 'same')}
