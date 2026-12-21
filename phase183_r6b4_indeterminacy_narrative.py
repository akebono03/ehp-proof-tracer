"""Connect the two checked indeterminacy vanishings to the singleton."""
from __future__ import annotations

from typing import NamedTuple

from barratt_hilton_rules import HomotopyGroupMembershipStatement
from expression import Composition, ScalarSum, Suspension
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
from phase165_r14_r6_generic_iso import MapInjective
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import ProjectionRows, group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_double import ProjectedBracketCoset, ProjectedBracketSingleton, UniversalGroupClaim
from phase182_lemma52_hopf import Toda21CompositionSchema, Toda45SuspensionCompositionSchema
from phase183_r6b1_exactness_narrative import _checked_rows, _checked_section_headings, _citation_labels
from phase183_r6b2_direct_consequence_narrative import _expr, _latex, _zero_chain, _zero_relation
from phase183_r6b3_case_representative_narrative import _given_label, _prior_owned
from proof import ProofRule


class IndeterminacyNarrativeEdit(NamedTuple):
    family: str
    positions: tuple[int, ...]
    keys: tuple[int, ...]
    text: str


def _replayed(model, *indices):
    return all(replayable_inference(model.steps[i].conclusion, model.steps[i]) for i in indices)


def _source_ancestor(model, parents, index, schema):
    pending, seen, found = [index], set(), set()
    while pending:
        i = pending.pop()
        if i in seen:
            continue
        seen.add(i)
        if type(model.steps[i].conclusion) is schema:
            found.add(i)
        pending.extend(parents[i])
    if len(found) != 1:
        return None
    return _given_label(model, next(iter(found)))


def _bound_zero(claim, binding, image):
    return (type(claim) is UniversalGroupClaim and type(binding) is HomotopyGroupMembershipStatement
            and claim.binding == binding and _zero_relation(claim.relation) and claim.relation.lhs == image)


def _first_image_zero(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (1, 2), model, scope, protected)
    if keys is None:
        return None
    a, b, c = keys
    injection, lifted, first = (model.steps[i].conclusion for i in keys)
    prior = groups.get(positions[0] - 2)
    if prior is None or len(prior[1]) != 1:
        return None
    coset_index, = prior[1]
    coset = model.steps[coset_index].conclusion
    if (type(coset) is not ProjectedBracketCoset or type(coset.ambient) is not TodaPrimaryGroup
            or not _bound_zero(first, coset.first_binding, coset.first_image)
            or not _bound_zero(lifted, coset.first_binding, Suspension(coset.first_image))
            or type(injection) is not MapInjective or type(injection.map) is not TodaSuspensionMap
            or injection.map.source_group != coset.ambient
            or len(parents[a]) != 1 or len(parents[c]) != 2 or set(parents[c]) != {a, b}):
        return None
    dim, sphere = coset.ambient.group_dimension, coset.ambient.sphere_dimension
    if (type(dim) is not ScalarSum or type(dim.right) is not int or type(sphere) is not int
            or injection.map.target_group != TodaPrimaryGroup(ScalarSum(dim.left, dim.right + 1), sphere + 1)
            or coset.first_binding.group_dimension != dim or coset.first_binding.sphere_dimension != sphere + 1):
        return None
    source = model.steps[parents[a][0]].conclusion
    if (type(source) is not Toda45SuspensionCompositionSchema or not source.suspension_injective
            or sphere + 1 not in source.dimensions or not _replayed(model, coset_index, *keys)):
        return None
    inject_label = _given_label(model, parents[a][0])
    add_label = _source_ancestor(model, parents, b, Toda21CompositionSchema)
    chain = _zero_chain(model, parents, b, coset.first_binding)
    if not inject_label or not add_label or chain is None or len(chain) != 4:
        return None
    from web_group_proof_common import _ordinary_group
    map_math = "E:" + _ordinary_group(dim, sphere) + r"\to " + _ordinary_group(
        injection.map.target_group.group_dimension, sphere + 1)
    binding = _latex(coset.first_binding)
    chain_math = " = ".join(_expr(value) for value in chain)
    result = _latex(first.relation)
    if not all((binding, chain_math, result)):
        return None
    quantified = r"\forall\," + binding + r":\quad "
    reason = add_label + "および既に示した零等式より, "
    old = (inject_label + f"より, ${map_math}$ は単射.",
           reason + f"${quantified}{chain_math}$ であるから, 単射性より, ${quantified}{result}$.")
    if tuple(lines[p] for p in positions) != old:
        return None
    text = (inject_label + f"より, ${map_math}$ は単射であり, " + reason
            + f"任意の ${binding}$ に対し, ${chain_math}$ であるから, 単射性より, ${result}$.")
    return IndeterminacyNarrativeEdit("first_indeterminacy_zero", positions, keys, text)


def _second_image_and_singleton(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (1, 1), model, scope, protected)
    if keys is None:
        return None
    a, b = keys
    second, singleton = (model.steps[i].conclusion for i in keys)
    if (type(singleton) is not ProjectedBracketSingleton
            or len(parents[b]) != 3 or a not in parents[b] or len(parents[a]) != 1):
        return None
    cosets = [i for i in parents[b] if type(model.steps[i].conclusion) is ProjectedBracketCoset]
    if len(cosets) != 1:
        return None
    coset_index, = cosets
    coset = model.steps[coset_index].conclusion
    first_index, = [i for i in parents[b] if i not in (a, coset_index)]
    first = model.steps[first_index].conclusion
    if (coset.membership != singleton.membership or coset.ambient != singleton.ambient
            or not _bound_zero(first, coset.first_binding, coset.first_image)
            or not _bound_zero(second, coset.second_binding, coset.second_image)
            or coset.first_binding == coset.second_binding
            or not all(_prior_owned(owners, i, positions[0]) for i in (coset_index, first_index))):
        return None
    zero_index, = parents[a]
    zero = model.steps[zero_index].conclusion
    image = coset.second_image
    if (not _zero_relation(zero) or type(image) is not Composition or type(image.right) is not Composition
            or image.right.right != Suspension(coset.second_binding.element)
            or zero.lhs != Composition(image.left, image.right.left)
            or not _prior_owned(owners, zero_index, positions[0])
            or not _replayed(model, coset_index, first_index, zero_index, *keys)):
        return None
    zero_math, binding, result, old_second, size = (
        _latex(zero), _latex(coset.second_binding), _latex(second.relation), _latex(second), _latex(singleton))
    if not all((zero_math, binding, result, old_second, size)):
        return None
    if tuple(lines[p] for p in positions) != (f"${old_second}$.", f"${size}$."):
        return None
    text = (f"既に示した ${zero_math}$ より, 任意の ${binding}$ に対し, ${result}$ であるから, "
            f"二つの不定性部分群はいずれも零となり, ${size}$.")
    return IndeterminacyNarrativeEdit("second_indeterminacy_singleton", positions, keys, text)


def project_owned_indeterminacy_narrative(lines, model, owners):
    """A common typed final-owner projection; decline unverified intervals."""
    unchanged = (lines, owners, ())
    try:
        reps = project_step_representatives(model, preserve_recorded_indices=model.root_index is not None)
        context = narrative_graph_context(model, representatives=reps)
        if context is None or not isinstance(owners, dict) or not owners:
            return unchanged
        scope, raw_parents, _, _ = context
        parents = tuple(tuple(reps[p] for p in ps) for ps in raw_parents)
        if lines.count("証明") != 1 or lines.count("□") != 1:
            return unchanged
        begin, end = lines.index("証明"), lines.index("□")
        if begin >= end or any(row.strip() for row in lines[end+1:]):
            return unchanged
        roots = tuple(model.root_indices or (model.root_index,))
        if (not roots or len(set(roots)) != len(roots)
                or any(r not in owners or reps[r] != r for r in roots)
                or any(i not in scope or reps[i] != i for i in owners)):
            return unchanged
        protected = set(roots) | set(model.hypothesis_indices)
        groups = group_emission_owners(owners, lines)
        if any(not begin < p < end for p in groups):
            return unchanged
        if model.root_index is None and not _checked_section_headings(lines, model, owners, reps, raw_parents, roots):
            return unchanged
        edits, used = [], set()
        for pos in sorted(groups):
            if pos in used:
                continue
            for selector, length in ((_first_image_zero, 2), (_second_image_and_singleton, 2)):
                positions = tuple(range(pos, pos + length * 2, 2))
                if positions[-1] >= end or used.intersection(positions):
                    continue
                edit = selector(lines, model, owners, groups, positions, scope, parents, protected)
                if edit is None:
                    continue
                if (_citation_labels(edit.text) != _citation_labels(" ".join(lines[p] for p in positions))
                        or not edit.text.endswith(".") or "\n" in edit.text or "\r" in edit.text):
                    return unchanged
                edits.append(edit)
                used.update(positions)
                break
        if not edits:
            return unchanged
        projection = ProjectionRows(lines)
        for e in reversed(edits):
            projection.replace(e.positions[0], e.positions[-1] + 1, [e.text], [e.positions])
        updated = dict(owners)
        output = projection.synchronize(lines, updated)
        actual = group_emission_owners(updated, output)
        expected = {}
        for p, origin in enumerate(projection.origins):
            if type(origin) is tuple:
                expected[p] = (output[p], tuple(k for q in origin for k in groups[q][1]))
            elif origin in groups:
                expected[p] = groups[origin]
            elif origin is not None and output[p] is not lines[origin]:
                return unchanged
        if set(updated) != set(owners) or actual != expected:
            return unchanged
        if model.root_index is None and not _checked_section_headings(output, model, updated, reps, raw_parents, roots):
            return unchanged
        return output, updated, tuple(edits)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return unchanged
