"""Phase 180 R11G2: certified explanation independent of duplicate root prose."""
from __future__ import annotations

from dataclasses import replace

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r55_nk_only_goal import search_group_from_registered_goal
from phase166_r3t_goal_source_binding.goal_source import resolve_specialized_goal_citing_id
from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase168_r3_41p13_trust_boundary import verify_proof_tree_for_narrative
from phase175_r3r12_hopf_conclusion import projection


@pytest.fixture(scope="module")
def verified():
    bridge = build_shared_typed_bridge()
    contexts = []
    result = search_group_from_registered_goal(n=3, k=4, bridge=bridge, context_sink=contexts.append)
    assert result.status is ProofSearchStatus.COMPLETE
    assert not result.open_goals and len(contexts) == 1
    citing = resolve_specialized_goal_citing_id(bridge, result.conclusion)
    assert citing is not None
    verify_proof_tree_for_narrative(result, contexts[0], citing_assertion_id=citing)
    model = build_linked_proof_narrative_model(result, contexts[0])
    assert projection._certified_hopf_lift(model) is not None
    return result, model


@pytest.fixture
def anchors(verified):
    """Use actual pre-projection lines from the live renderer, not guessed TeX."""
    result, model = verified
    calls = []
    original = projection.project_verified_hopf_lift_conclusion
    def capture(lines, supplied_model, owners=None, publish=None):
        assert supplied_model is model
        calls.append(list(lines))
        return original(lines, supplied_model, owners, publish)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(projection, "project_verified_hopf_lift_conclusion", capture)
        render_model_backed_narrative_markdown(result, model)
    assert len(calls) == 1
    scope, root, cyclic, positions = projection._certified_hopf_lift(model)
    root_tex, fallback = projection._group_proof_statement_latex(root.conclusion)
    assert root_tex and fallback is None
    map_ = cyclic.premises[0].conclusion.map
    map_tex = (f"{projection.map_symbol_tex(map_)}: "
               + projection.group_tex(map_.source_group) + r"\to "
               + projection.group_tex(map_.target_group))
    final = f"以上より, ${root_tex}$."
    duplicate = f"${root_tex}$."
    surj = f"よって, ${map_tex}$ は全射."
    iso = f"よって, ${map_tex}$ は同型."
    assert calls[0].count(final) == 1
    assert calls[0].count(duplicate) <= 1
    lines = [line for line in calls[0] if line not in (duplicate, surj, iso)]
    return model, lines, final, duplicate, surj, iso


def test_live_public_hopf_explanation(verified):
    result, model = verified
    ids = tuple(map(id, model.steps))
    text = render_model_backed_narrative_markdown(result, model)
    _, body = text.split("\n証明\n", 1)
    surj = r"よって, $H: \pi_{7}^{3}\to \pi_{7}^{5}$ は全射."
    iso = r"よって, $H: \pi_{7}^{3}\to \pi_{7}^{5}$ は同型."
    assert body.count(surj) == body.count(iso) == 1
    final = [line for line in body.splitlines() if line.startswith("以上より, ")][-1]
    assert body.index(surj) < body.index(iso) < body.rindex(final)
    assert tuple(map(id, model.steps)) == ids


def test_missing_duplicate_still_explains(anchors):
    model, lines, final, duplicate, surj, iso = anchors
    changed = projection.project_verified_hopf_lift_conclusion(lines, model)
    assert changed.count(surj) == changed.count(iso) == changed.count(final) == 1
    assert duplicate not in changed
    assert changed.index(surj) < changed.index(iso) < changed.index(final)
    assert [s for s in changed if s.strip() and s not in (surj, iso)] == [s for s in lines if s.strip()]
    assert projection.project_verified_hopf_lift_conclusion(changed, model) == changed


def test_legacy_duplicate_is_replaced(anchors):
    model, lines, final, duplicate, surj, iso = anchors
    at = lines.index(final)
    legacy = lines[:at] + [duplicate, ""] + lines[at:]
    changed = projection.project_verified_hopf_lift_conclusion(legacy, model)
    assert duplicate not in changed
    assert changed.count(final) == changed.count(surj) == changed.count(iso) == 1
    assert changed.index(surj) < changed.index(iso) < changed.index(final)


def test_multiple_duplicates_are_ambiguous(anchors):
    model, lines, final, duplicate, _, _ = anchors
    at = lines.index(final)
    damaged = lines[:at] + [duplicate, "", duplicate, ""] + lines[at:]
    assert projection.project_verified_hopf_lift_conclusion(damaged, model) == damaged


def test_missing_injectivity_or_image_or_target_is_unchanged(anchors):
    model, lines, _, _, _, _ = anchors
    scope, _, cyclic, positions = projection._certified_hopf_lift(model)
    injective = cyclic.premises[0]
    injection = projection.typed_sentence(injective.conclusion, injective)
    target_tex, fallback = projection._group_proof_statement_latex(cyclic.premises[1].conclusion)
    assert fallback is None
    numbers = projection._source_numbers(model, positions[1], scope)
    assert len(numbers) == 1
    target = f"[R{numbers[0]}]より, ${target_tex}$."
    image_sources = projection._source_numbers(model, positions[2], scope)
    prefix = ", ".join(f"[R{n}]" for n in image_sources) + "より, $H("
    image, = [line for line in lines if line.startswith(prefix)]
    for anchor in (injection, image, target):
        assert lines.count(anchor) == 1
        damaged = [line for line in lines if line != anchor]
        assert projection.project_verified_hopf_lift_conclusion(damaged, model) == damaged


def test_partial_model_and_partial_explanation_fail_closed(anchors):
    model, lines, final, _, surj, _ = anchors
    assert projection.project_verified_hopf_lift_conclusion(lines, replace(model, status=ProofSearchStatus.PARTIAL)) == lines
    at = lines.index(final)
    partial = lines[:at] + [surj, ""] + lines[at:]
    assert projection.project_verified_hopf_lift_conclusion(partial, model) == partial
