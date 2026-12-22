"""Connect the witnessed preparation, Hopf and signed preimage inferences."""
from __future__ import annotations

from typing import NamedTuple

from barratt_hilton_rules import HomotopyGroupMembershipStatement
from expression import Composition, HomotopyElement, IteratedSuspension, Multiple, ScalarSum, ScalarSymbol, Suspension, Zero
from homotopy_groups import FiniteCyclicGroup, FreeCyclicGroup, TodaDeltaMap, TodaPrimaryGroup, TodaSuspensionMap
from map_facts import EHP_DELTA_MAP, EHP_E_MAP
from phase165_r12_r11_prop42_unified import TodaProp42GeneralExactnessStatement
from phase165_r12_r20_eta_definition import TodaEtaFamilyGeneralDefinition
from phase165_r14_r6_generic_iso import MapInjective
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import ExpandedEmissionOwner, ProjectionRows, group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_hopf import Toda21CompositionSchema, Toda26HopfBracketSchema, Toda45SuspensionCompositionSchema
from phase183_r6b1_exactness_narrative import _checked_section_headings, _citation_labels, _typed_exactness_math
from phase183_r6b2_direct_consequence_narrative import _expr, _latex, _zero_relation
from phase183_r6b3_case_representative_narrative import _given_label, _prior_owned
from proof import ProofRule, Relation, RelationType
from toda_proof_narrative_renderer import render_toda_primary_group_latex
from toda_rules import (TodaBracketMembershipStatement, TodaDeltaImageUpToSignStatement,
                        TodaDeltaPreimageUpToSignStatement, TodaEtaFamilyDefinitionStatement,
                        TodaProp26HopfBracketConsequenceStatement, TodaProp42ExactnessStatement)


class HopfNarrativeEdit(NamedTuple):
    family: str
    positions: tuple[int, ...]
    keys: tuple[int, ...]
    text: str


def _keys(lines, model, owners, groups, positions, scope, protected, lengths):
    """Allow a source leaf only if its exact source body is bound."""
    keys = []
    for p, length in zip(positions, lengths):
        if (p not in groups or p + 1 >= len(lines) or lines[p+1] != ""
                or p+1 in groups or len(groups[p][1]) != length
                or not lines[p].endswith(".") or "\n" in lines[p] or "\r" in lines[p]):
            return None
        for i in groups[p][1]:
            step = model.steps[i]
            if (i not in scope or i in protected or isinstance(owners[i], ExpandedEmissionOwner)
                    or step.rule not in (ProofRule.GIVEN, ProofRule.INFERENCE)
                    or (step.rule is ProofRule.GIVEN and not _given_label(model, i))
                    or (step.rule is ProofRule.INFERENCE and not replayable_inference(step.conclusion, step))):
                return None
            keys.append(i)
    return tuple(keys) if len(set(keys)) == len(keys) else None


def _edges(parents, index, *expected):
    return len(parents[index]) == len(expected) and set(parents[index]) == set(expected)


def _eq(s, lhs, rhs):
    return type(s) is Relation and s.relation_type is RelationType.EQUALITY and s.lhs == lhs and s.rhs == rhs


def _zero(s, lhs):
    return _zero_relation(s) and s.lhs == lhs


def _replayed(model, *indices):
    return all(replayable_inference(model.steps[i].conclusion, model.steps[i]) for i in indices)


def _s(model, index):
    return model.steps[index].conclusion


def _generator(value, family, index):
    return (type(value) is HomotopyElement and value.generator is not None
            and value.generator.family == family and value.generator.index == index
            and value.generator.decoration is None)


def _cyclic(s, kind):
    return (type(s) is Relation and s.relation_type is RelationType.EQUALITY
            and type(s.lhs) is TodaPrimaryGroup and type(s.rhs) is kind)


def _group_math(s):
    g = render_toda_primary_group_latex(s.lhs)
    order = "" if type(s.rhs) is FreeCyclicGroup else "/" + str(s.rhs.order)
    return g + r" = \mathbb{Z}" + order + r"\{" + _expr(s.rhs.generator) + r"\}"


def _typed_source(model, index, expected):
    return _given_label(model, index) if _s(model, index) == expected else None


def _prepare(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _keys(lines, model, owners, groups, positions, scope, protected, (1, 1, 1))
    if keys is None:
        return None
    a, source, b = keys
    eta, diagonal, identity = (_s(model, i) for i in keys)
    if (type(eta) is not Relation or type(eta.lhs) is not Suspension
            or type(eta.rhs) is not HomotopyElement or eta.relation_type is not RelationType.EQUALITY
            or type(eta.rhs.dimension) is not int or eta.rhs.dimension < 3
            or not _generator(eta.rhs, "η", eta.rhs.dimension)
            or not _generator(eta.lhs.expression, "η", eta.rhs.dimension-1)
            or len(parents[a]) != 1 or not _cyclic(diagonal, FreeCyclicGroup)
            or type(diagonal.lhs.group_dimension) is not ScalarSymbol
            or diagonal.lhs.group_dimension != diagonal.lhs.sphere_dimension
            or not _generator(diagonal.rhs.generator, "ι", diagonal.lhs.sphere_dimension)
            or not _edges(parents, b, source)
            or type(identity) is not Relation or type(identity.lhs) is not Suspension
            or type(identity.lhs.expression) is not Multiple or type(identity.rhs) is not Multiple
            or identity.relation_type is not RelationType.EQUALITY):
        return None
    inner = identity.lhs.expression
    if (inner.coefficient != identity.rhs.coefficient
            or not _generator(inner.expression, "ι", eta.rhs.dimension)
            or not _generator(identity.rhs.expression, "ι", eta.rhs.dimension+1)):
        return None
    definition, = parents[a]
    d = _s(model, definition)
    if (type(d) is not TodaEtaFamilyDefinitionStatement or d.index != eta.rhs.dimension
            or d.element != eta.rhs or d.iterated_suspension != IteratedSuspension(eta.lhs.expression, 1)
            or len(parents[definition]) != 1 or not _replayed(model, definition)):
        return None
    eta_source, = parents[definition]
    label = _typed_source(model, eta_source, TodaEtaFamilyGeneralDefinition())
    diagonal_label = _given_label(model, source)
    if not label or not diagonal_label:
        return None
    x, y, z = _latex(eta), _group_math(diagonal), _latex(identity)
    if not all((x, y, z)) or tuple(lines[p] for p in positions) != (
            f"{label}より, ${x}$.", f"{diagonal_label}より, ${y}$.", f"{diagonal_label}より, ${z}$."):
        return None
    # The general diagonal formula remains in its source body and ownership.
    return HopfNarrativeEdit("suspension_preparation", positions, keys,
                             f"{label}および{diagonal_label}より, ${x}$, ${z}$.")


def _suspension_zero(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _keys(lines, model, owners, groups, positions, scope, protected, (1, 1, 1, 1, 2))
    if keys is None:
        return None
    a, b, c, d, e, f = keys
    inj, general, group, torsion, image_zero, result = (_s(model, i) for i in keys)
    if (type(inj) is not MapInjective or type(inj.map) is not TodaSuspensionMap
            or not _cyclic(general, FiniteCyclicGroup) or not _cyclic(group, FiniteCyclicGroup)
            or type(general.lhs.sphere_dimension) is not ScalarSymbol
            or general.lhs.group_dimension != ScalarSum(general.lhs.sphere_dimension, 1)
            or not _generator(general.rhs.generator, "η", general.lhs.sphere_dimension)
            or general.rhs.order != 2 or group.rhs.order != 2
            or type(group.lhs.sphere_dimension) is not int
            or group.lhs.group_dimension != group.lhs.sphere_dimension+1
            or not _generator(group.rhs.generator, "η", group.lhs.sphere_dimension)
            or not _edges(parents, c, b) or not _edges(parents, d, c)
            or not _zero(torsion, Multiple(2, group.rhs.generator))
            or not _zero_relation(result) or type(result.lhs) is not Multiple or result.lhs.coefficient != 2
            or not _generator(result.lhs.expression, "η", group.lhs.sphere_dimension-1)
            or inj.map.target_group != group.lhs
            or inj.map.source_group != TodaPrimaryGroup(group.lhs.group_dimension-1, group.lhs.sphere_dimension-1)
            or not _zero(image_zero, Suspension(result.lhs)) or not _edges(parents, f, a, e)
            or len(parents[a]) != 1 or len(parents[e]) != 2 or d not in parents[e]):
        return None
    source, = parents[a]
    eq, = (i for i in parents[e] if i != d)
    if (eq in owners or not _eq(_s(model, eq), image_zero.lhs, torsion.lhs)
            or len(parents[eq]) != 2 or not _replayed(model, eq, *parents[eq])):
        return None
    definitions = [_s(model, i) for i in parents[eq]]
    if (any(type(v) is not TodaEtaFamilyDefinitionStatement for v in definitions)
            or {v.element for v in definitions} != {result.lhs.expression, group.rhs.generator}
            or any(len(parents[i]) != 1 for i in parents[eq])
            or parents[parents[eq][0]] != parents[parents[eq][1]]):
        return None
    eta_source, = parents[parents[eq][0]]
    eta_label = _typed_source(model, eta_source, TodaEtaFamilyGeneralDefinition())
    inj_label = _typed_source(model, source, Toda45SuspensionCompositionSchema())
    group_label = _given_label(model, b)
    if not all((eta_label, inj_label, group_label)):
        return None
    inj_math = _latex(inj)
    if not inj_math or r"\hookrightarrow" not in inj_math:
        return None
    inj_math = inj_math.replace(r"\hookrightarrow ", r"\to ")
    x, y, z = _group_math(general), _group_math(group), _latex(torsion)
    chain = " = ".join(_expr(v) for v in (image_zero.lhs, torsion.lhs, Zero()))
    final = _latex(result)
    if not all((x, y, z, chain, final)) or tuple(lines[p] for p in positions) != (
        f"{inj_label}より, ${inj_math}$ は単射.",
        f"{group_label}より, ${x}$.", f"{group_label}より, ${y}$.",
        f"生成元の位数より, ${z}$.",
        f"{eta_label}の定義と既に示した零等式より, ${chain}$ であるから, 単射性より, ${final}$."):
        return None
    return HopfNarrativeEdit("suspension_order_zero", positions, keys,
        f"{group_label}より, ${y}$ であるから, {eta_label}の定義より, ${chain}$ となり, "
        f"{inj_label}の ${inj_math}$ の単射性より, ${final}$.")


def _hopf_conditions(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _keys(lines, model, owners, groups, positions, scope, protected, (1, 1, 2, 1))
    if keys is None:
        return None
    a, b, c, d, e = keys
    additive, first, composition, second, hopf = (_s(model, i) for i in keys)
    if (type(hopf) is not TodaProp26HopfBracketConsequenceStatement or hopf.sign != -1
            or type(hopf.delta_preimage_value) is not Composition
            or type(hopf.right_factor) is not IteratedSuspension or hopf.right_factor.exponent != 2):
        return None
    x, y, alpha = hopf.delta_preimage_value.left, hopf.delta_preimage_value.right, hopf.right_factor.expression
    if (type(y) is not Multiple or y.coefficient != 2
            or not _eq(additive, hopf.delta_preimage_value, Multiple(2, x))
            or not _zero(first, Suspension(hopf.delta_preimage_value))
            or not _eq(composition, Composition(y, alpha), Multiple(2, alpha))
            or not _zero(second, composition.lhs)
            or len(parents[a]) != 1 or len(parents[b]) != 2 or len(parents[c]) != 2
            or len(parents[d]) != 2 or c not in parents[d] or len(parents[e]) != 7
            or b not in parents[e] or d not in parents[e]):
        return None
    add_source, = parents[a]
    add_label = _typed_source(model, add_source, Toda21CompositionSchema())
    suspend_nodes = [i for i in parents[b] if _eq(_s(model, i), first.lhs, Multiple(2, hopf.bracket.first))]
    if len(suspend_nodes) != 1:
        return None
    suspend, = suspend_nodes
    prior, = (i for i in parents[b] if i != suspend)
    if (suspend in owners or not _zero(_s(model, prior), _s(model, suspend).rhs)
            or not _prior_owned(owners, prior, positions[0])
            or len(parents[suspend]) != 2 or a not in parents[suspend]):
        return None
    eta, = (i for i in parents[suspend] if i != a)
    if not _eq(_s(model, eta), Suspension(x), hopf.bracket.first):
        return None
    torsion_hyp, = (i for i in parents[d] if i != c)
    if (torsion_hyp not in model.hypothesis_indices or model.steps[torsion_hyp].rule is not ProofRule.HYPOTHESIS
            or not _zero(_s(model, torsion_hyp), composition.rhs)):
        return None
    source = [i for i in parents[c] if _s(model, i) == Toda45SuspensionCompositionSchema()]
    if len(source) != 1:
        return None
    source, = source
    ambient, = (i for i in parents[c] if i != source)
    if (ambient not in model.hypothesis_indices or model.steps[ambient].rule is not ProofRule.HYPOTHESIS
            or type(_s(model, ambient)) is not HomotopyGroupMembershipStatement or _s(model, ambient).element != alpha):
        return None
    extra = set(parents[e]) - {b, d, ambient, eta}
    sources = [i for i in extra if _s(model, i) == Toda26HopfBracketSchema()]
    brackets = [i for i in extra if type(_s(model, i)) is TodaBracketMembershipStatement]
    identities = [i for i in extra if _eq(_s(model, i), Suspension(y), hopf.bracket.second)]
    if not (len(sources) == len(brackets) == len(identities) == 1):
        return None
    source_hopf, = sources
    member, = brackets
    ident, = identities
    if (member not in model.hypothesis_indices or model.steps[member].rule is not ProofRule.HYPOTHESIS
            or _s(model, member).bracket != hopf.bracket or _s(model, member).element != hopf.bracket_element
            or hopf.bracket.index != 1 or hopf.bracket.third != Suspension(alpha)
            or not _prior_owned(owners, eta, positions[0]) or not _prior_owned(owners, ident, positions[0])
            or not _replayed(model, suspend, prior, eta, ident)):
        return None
    composition_label = _typed_source(model, source, Toda45SuspensionCompositionSchema())
    hopf_label = _typed_source(model, source_hopf, Toda26HopfBracketSchema())
    math_a, math_e = _latex(additive), _latex(hopf)
    chain1 = " = ".join(_expr(v) for v in (first.lhs, _s(model, suspend).rhs, Zero()))
    chain2 = " = ".join(_expr(v) for v in (composition.lhs, composition.rhs, Zero()))
    if not all((add_label, composition_label, hopf_label, math_a, math_e, chain1, chain2)):
        return None
    if tuple(lines[p] for p in positions) != (
            f"{add_label}より, ${math_a}$.", f"${chain1}$.",
            f"仮定および{composition_label}より, ${chain2}$.",
            f"仮定および{hopf_label}を用いて, ${math_e}$."):
        return None
    return HopfNarrativeEdit("hopf_zero_conditions", positions, keys,
        f"{add_label}より, ${math_a}$ であり, ${chain1}$ となり, "
        f"仮定および{composition_label}より, ${chain2}$ であるから, "
        f"仮定および{hopf_label}を用いて, ${math_e}$.")


def _delta_inverse(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _keys(lines, model, owners, groups, positions, scope, protected, (1, 1, 1, 1, 1, 1))
    if keys is None:
        return None
    a, b, c, d, e, f = keys
    exact, domain, codomain, image, inj, preimage = (_s(model, i) for i in keys)
    if (type(exact) is not TodaProp42ExactnessStatement or exact.window.first_map != EHP_DELTA_MAP
            or exact.window.second_map != EHP_E_MAP
            or not _cyclic(domain, FreeCyclicGroup) or not _cyclic(codomain, FreeCyclicGroup)
            or type(image) is not TodaDeltaImageUpToSignStatement
            or type(inj) is not MapInjective or type(inj.map) is not TodaDeltaMap
            or type(preimage) is not TodaDeltaPreimageUpToSignStatement
            or image.map != inj.map or preimage.map != inj.map
            or domain.lhs != inj.map.source_group or codomain.lhs != inj.map.target_group
            or exact.window.source_term != domain.lhs or exact.window.middle_term != codomain.lhs
            or domain.rhs.generator != image.element or image.element != preimage.positive_preimage
            or type(image.positive_value) is not Multiple or type(image.positive_value.coefficient) is not int
            or image.positive_value.coefficient <= 0 or image.positive_value.expression != codomain.rhs.generator
            or preimage.value != image.positive_value
            or not _edges(parents, e, a, b, c, d) or not _edges(parents, f, e, d)
            or len(parents[a]) != 1 or len(parents[b]) != 1):
        return None
    source, = parents[a]
    diagonal, = parents[b]
    ex_label = _typed_source(model, source, TodaProp42GeneralExactnessStatement())
    diagonal_label = _given_label(model, diagonal)
    label_c, label_d = _given_label(model, c), _given_label(model, d)
    if (not all((ex_label, diagonal_label, label_c, label_d)) or label_c != label_d
            or not _cyclic(_s(model, diagonal), FreeCyclicGroup)
            or not _prior_owned(owners, diagonal, positions[0])):
        return None
    seq = _typed_exactness_math(exact.window, scoped=True)
    x, y, z, v = _group_math(domain), _group_math(codomain), _latex(image), _latex(preimage)
    inj_math = _latex(inj)
    if not inj_math or r"\hookrightarrow " not in inj_math:
        return None
    inj_math = inj_math.replace(r"\hookrightarrow ", r"\to ")
    if not all((seq, x, y, z, v)) or tuple(lines[p] for p in positions) != (
        f"{ex_label}より, ${seq}$ は完全.", f"{diagonal_label}より, ${x}$.",
        f"{label_c}より, ${y}$.", f"{label_d}より, ${z}$.",
        f"{label_d}を用いて, ${inj_math}$ は単射.", f"{label_d}を用いて, ${v}$."):
        return None
    return HopfNarrativeEdit("delta_infinite_cyclic_preimage", positions, keys,
        f"{ex_label}より, ${seq}$ は完全であり, {diagonal_label}および{label_c}より, ${x}$, ${y}$, "
        f"${z}$ であるから, ${inj_math}$ は単射となり, ${v}$.")


def project_owned_hopf_narrative(lines, model, owners):
    """Merge only complete checked owner intervals; do not alter proof objects."""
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
            for selector, length in ((_prepare, 3), (_suspension_zero, 5), (_hopf_conditions, 4), (_delta_inverse, 6)):
                positions = tuple(range(pos, pos + length*2, 2))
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
        for edit in reversed(edits):
            projection.replace(edit.positions[0], edit.positions[-1]+1, [edit.text], [edit.positions])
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
