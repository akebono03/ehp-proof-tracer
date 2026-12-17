"""Shared certified finite-cyclic Hopf-lift conclusion presentation.

This module reads a completed, verified Proof Tree and already rendered lines.
It never performs a search, registers a mathematical rule or adds a ProofStep.
It refuses presentation changes if any source, image or displayed anchor is
ambiguous. It is intentionally independent of concrete sphere dimensions.
"""
from __future__ import annotations

from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
from phase165_r12_r2_quotient_rules import CyclicStructureStatement
from phase165_r14_r6_generic_iso import MapInjective
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from phase168_r3_27_typed_statement_projection import group_tex, map_symbol_tex, typed_sentence
from phase175_r3_pi73_hopf_lift.rule import RULE_NAME, hopf_lift_inputs
from proof import ProofRule, Relation, RelationType
from toda_human_readable_renderer import render_toda_public_group_generator_latex
from web_group_proof_common import _group_proof_statement_latex

VERIFIED_PRIOR_LIFT_NAME = "verified prior DB Hopf cyclic generator preimage lift"


def _unique_index_by_identity(steps: tuple, wanted: object, scope: frozenset[int]) -> int | None:
    """Require an actual ProofStep object, not a merely equal fake step."""
    found = [i for i in scope if steps[i] is wanted]
    return found[0] if len(found) == 1 else None


def _source_numbers(model, step_index: int, scope: frozenset[int]) -> tuple[int, ...]:
    """Return citation numbers of real GIVEN ancestors of one proved step."""
    try:
        ancestry = root_ancestor_step_indices(model.steps, step_index)
    except ValueError:
        return ()
    if not ancestry.issubset(scope):
        return ()
    source_numbers = set()
    for index in ancestry:
        step = model.steps[index]
        if step.rule is ProofRule.GIVEN:
            source_numbers.update(model.step_citation_numbers[index])
    known = {citation.number for citation in model.citations}
    if not source_numbers.issubset(known):
        return ()
    return tuple(sorted(source_numbers))


def _certified_hopf_lift(model):
    """Identify one consumed instance of the existing general Hopf lift rule."""
    if (getattr(model, "status", None) is not ProofSearchStatus.COMPLETE
            or getattr(model, "open_goals", ())):
        return None
    steps = getattr(model, "steps", None)
    citations = getattr(model, "step_citation_numbers", None)
    registered_citations = getattr(model, "citations", None)
    root_index = getattr(model, "root_index", None)
    if (not isinstance(steps, tuple) or not isinstance(citations, tuple)
            or len(steps) != len(citations)
            or not isinstance(registered_citations, tuple) or not registered_citations
            or type(root_index) is not int
            or not 0 <= root_index < len(steps)):
        return None
    try:
        scope = root_ancestor_step_indices(steps, root_index)
    except ValueError:
        return None
    root = steps[root_index]
    claim = root.conclusion
    if (root.rule is not ProofRule.INFERENCE
            or not isinstance(claim, Relation)
            or claim.relation_type is not RelationType.EQUALITY
            or not isinstance(claim.lhs, TodaPrimaryGroup)
            or not isinstance(claim.rhs, FiniteCyclicGroup)):
        return None
    candidates = []
    for index in scope:
        step = steps[index]
        cyclic = step.conclusion
        name = getattr(getattr(step, "inference_rule", None), "name", None)
        if (index == root_index or step.rule is not ProofRule.INFERENCE
                or not isinstance(cyclic, CyclicStructureStatement)
                or cyclic.group != claim.lhs or cyclic.order != claim.rhs.order
                or name not in (RULE_NAME, VERIFIED_PRIOR_LIFT_NAME)
                or len(step.premises) != 3 or citations[index]):
            continue
        injectivity, codomain, image = step.premises
        if (injectivity.rule is not ProofRule.INFERENCE
                or image.rule is not ProofRule.INFERENCE
                or not isinstance(injectivity.conclusion, MapInjective)):
            continue
        # The original general lift proves the codomain by INFERENCE.
        # The verified-prior variant explicitly admits a citation-bearing
        # earlier database GIVEN, validated by its own existing rule/trust gate.
        if (name == RULE_NAME and codomain.rule is not ProofRule.INFERENCE):
            continue
        if (name == VERIFIED_PRIOR_LIFT_NAME
                and (codomain.rule is not ProofRule.GIVEN
                     or bool(codomain.premises))):
            continue
        required = hopf_lift_inputs(cyclic, codomain.conclusion, image.conclusion)
        if required is None or tuple(parent.conclusion for parent in step.premises) != required:
            continue
        positions = tuple(
            _unique_index_by_identity(steps, parent, scope)
            for parent in step.premises
        )
        if any(pos is None for pos in positions) or len(set(positions)) != 3:
            continue
        # The lift must be on the actual root path; all three certified
        # premises must be the exact premises consumed by that inference.
        candidates.append((scope, root, step, positions))
    return candidates[0] if len(candidates) == 1 else None


def _retain_owned_lift_insertion(lines, owners, inserted, result, anchors, cyclic_index):
    """Insert only unowned prose; require the original certified anchors."""
    from phase178_r17r3_common_renderer.projection import (
        MergedEmissionOwner, ProjectionRows, group_emission_owners,
    )

    try:
        if (type(cyclic_index) is not int or cyclic_index in owners
                or len(anchors) != 4
                or len({index for _, index in anchors}) != 4
                or lines.count("証明") != 1 or lines.count("□") != 1):
            return None
        groups = group_emission_owners(owners, lines)
        positions = tuple(pos for pos, _ in anchors)
        final_at = positions[-1]
        if (positions != tuple(sorted(set(positions)))
                or not lines.index("証明") < positions[0] < final_at < lines.index("□")):
            return None
        for j, (pos, index) in enumerate(anchors):
            entry = owners.get(index)
            group = groups.get(pos)
            if j == 2 and isinstance(entry, MergedEmissionOwner):
                if (entry.position != pos or entry.text != lines[pos]
                        or group != (lines[pos], entry.step_indices)
                        or index not in entry.step_indices):
                    return None
            elif (type(entry) is not tuple or entry != (pos, lines[pos])
                    or group != (lines[pos], (index,))):
                return None
        output = ProjectionRows(lines)
        output.replace(final_at, final_at, inserted, [None] * len(inserted))
        updated = dict(owners)
        projected = output.synchronize(lines, updated)
        if (set(updated) != set(owners) or len(projected) != len(result)
                or any(a is not b for a, b in zip(projected, result))):
            return None
        final_groups = group_emission_owners(updated, projected)
        root_index = anchors[-1][1]
        if (any(pos in final_groups for pos in range(final_at, final_at + len(inserted)))
                or updated[root_index] != (final_at + len(inserted), lines[final_at])):
            return None
        return updated
    except (TypeError, ValueError, IndexError):
        return None


def project_verified_hopf_lift_conclusion(lines: list[str], model,
                                          owners=None, publish=None) -> list[str]:
    """Explain the certified Hopf lift, with or without a duplicate conclusion.

    This is a presentation consequence of the existing typed premises, not a
    new MapSurjective or MapIsomorphism proof step. Ambiguous anchors fail closed.
    """
    original = list(lines)
    if original.count("証明") != 1 or original.count("□") != 1:
        return original
    certificate = _certified_hopf_lift(model)
    if certificate is None:
        return original
    scope, root, cyclic_step, positions = certificate
    injective_step, codomain_step, image_step = cyclic_step.premises
    group_relation = root.conclusion
    codomain_relation = codomain_step.conclusion
    root_latex, root_fallback = _group_proof_statement_latex(group_relation)
    codomain_latex, codomain_fallback = _group_proof_statement_latex(codomain_relation)
    if (root_fallback is not None or codomain_fallback is not None
            or not root_latex or not codomain_latex):
        return original
    source_group = group_tex(group_relation.lhs)
    target_group = group_tex(codomain_relation.lhs)
    if not source_group or not target_group:
        return original
    try:
        generator_tex = render_toda_public_group_generator_latex(
            codomain_relation.rhs.generator,
        )
    except (TypeError, ValueError, AttributeError):
        return original
    if not generator_tex:
        return original
    boundary = original.index("証明")
    end = original.index("□")
    if end <= boundary or any(line.strip() for line in original[end + 1:]):
        return original
    final = f"以上より, ${root_latex}$."
    intermediate = f"${root_latex}$."
    intermediate_indices = [
        i for i in range(boundary + 1, end)
        if original[i] == intermediate
    ]
    final_indices = [
        i for i in range(boundary + 1, end)
        if original[i] == final
    ]
    image_sources = _source_numbers(model, positions[2], scope)
    image_prefix = (
        ", ".join(f"[R{number}]" for number in image_sources)
        + "より, $H("
    )
    image_indices = [
        i for i in range(boundary + 1, end)
        if len(image_sources) >= 2
        and original[i].startswith(image_prefix)
        and original[i].endswith(f"={generator_tex}$.")
        and original[i].count("$") == 2
    ]
    injectivity_sentence = typed_sentence(
        injective_step.conclusion, injective_step,
    )
    if (not isinstance(injectivity_sentence, str)
            or not injectivity_sentence.endswith("は単射.")):
        return original
    injection_indices = [
        i for i in range(boundary + 1, end)
        if original[i] == injectivity_sentence
    ]
    if (len(intermediate_indices) > 1 or len(final_indices) != 1
            or len(image_indices) != 1 or len(injection_indices) != 1):
        return original
    final_at = final_indices[0]
    if not (injection_indices[0] < image_indices[0] < final_at):
        return original
    if any(line.strip() for line in original[final_at + 1:end]):
        return original
    duplicate_at = intermediate_indices[0] if intermediate_indices else None
    if duplicate_at is not None and not image_indices[0] < duplicate_at < final_at:
        return original
    source_numbers = _source_numbers(model, positions[1], scope)
    if len(source_numbers) != 1:
        return original
    expected = f"[R{source_numbers[0]}]より, ${codomain_latex}$."
    if original.count(expected) != 1:
        return original
    target_at = original.index(expected)
    if not boundary < target_at < image_indices[0]:
        return original
    symbol = map_symbol_tex(injective_step.conclusion.map)
    if not symbol:
        return original
    map_tex = rf"{symbol}: {source_group}\to {target_group}"
    surjective = f"よって, ${map_tex}$ は全射."
    isomorphism = f"よって, ${map_tex}$ は同型."
    # Do not append a second explanation or complete a partially displayed one.
    if any(line in (surjective, isomorphism) for line in original[boundary + 1:end]):
        return original
    if duplicate_at is not None:
        return original[:duplicate_at] + [surjective, "", isomorphism] + original[duplicate_at + 1:]
    # The common simplifier may already have removed the intermediate group
    # conclusion. Preserve every other line and insert before the final root.
    prefix = original[:final_at]
    inserted = [""] if prefix and prefix[-1] != "" else []
    inserted += [surjective, "", isomorphism, ""]
    result = prefix + inserted + original[final_at:]
    if owners and callable(publish):
        cyclic_index = _unique_index_by_identity(model.steps, cyclic_step, scope)
        anchors = (
            (injection_indices[0], positions[0]), (target_at, positions[1]),
            (image_indices[0], positions[2]), (final_at, model.root_index),
        )
        updated = _retain_owned_lift_insertion(
            original, owners, inserted, result, anchors, cyclic_index,
        )
        if updated is not None:
            publish(result, updated)
    return result
