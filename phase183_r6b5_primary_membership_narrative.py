"""Connect checked annihilation and Toda primary group membership."""
from __future__ import annotations

from typing import NamedTuple

from barratt_hilton_rules import HomotopyGroupMembershipStatement
from expression import Composition, Multiple, Zero
from homotopy_groups import PrimaryComponent, PrimaryComponentMembershipStatement, TodaPrimaryGroup, TodaPrimaryGroupMembershipStatement
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import ProjectionRows, group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_closure import Toda43PrimaryGroupDefinition
from phase182_lemma52_hopf import Toda21CompositionSchema
from phase183_r6b1_exactness_narrative import _checked_rows, _checked_section_headings, _citation_labels
from phase183_r6b2_direct_consequence_narrative import _expr, _latex, _zero_relation
from phase183_r6b3_case_representative_narrative import _given_label, _prior_owned
from proof import ProofRule, Relation, RelationType


class PrimaryMembershipNarrativeEdit(NamedTuple):
    family: str
    positions: tuple[int, ...]
    keys: tuple[int, ...]
    text: str


def _replayed(model, *indices):
    return all(replayable_inference(model.steps[i].conclusion, model.steps[i]) for i in indices)


def _equation(statement, lhs, rhs):
    return (type(statement) is Relation and statement.relation_type is RelationType.EQUALITY
            and statement.lhs == lhs and statement.rhs == rhs)


def _vanishing(statement, lhs):
    return _zero_relation(statement) and statement.lhs == lhs


def _fourfold_zero(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (1, 4), model, scope, protected)
    if keys is None:
        return None
    a, b, c, d, e = keys
    statements = tuple(s.conclusion for s in model.steps)
    zero, add, composite_zero, doubled_zero, four_zero = (statements[i] for i in keys)
    if (not _zero_relation(zero) or not _zero_relation(four_zero)
            or type(four_zero.lhs) is not Multiple or four_zero.lhs.coefficient != 4
            or type(zero.lhs) is not Composition or type(zero.lhs.right) is not Multiple
            or zero.lhs.right.coefficient != 2 or len(parents[a]) != 1 or len(parents[b]) != 2):
        return None
    beta = four_zero.lhs.expression
    rep = zero.lhs.right.expression
    composed = Composition(zero.lhs.left, rep)
    doubled_beta = Multiple(2, beta)
    two_rep = Multiple(2, rep)
    twice = Multiple(2, doubled_beta)
    doubled_composite = Multiple(2, composed)
    prior_zero, = parents[a]
    if (not _vanishing(statements[prior_zero], two_rep)
            or not _prior_owned(owners, prior_zero, positions[0])):
        return None
    sources = [i for i in parents[b] if type(statements[i]) is Toda21CompositionSchema]
    if len(sources) != 1:
        return None
    source, = sources
    prior, = [i for i in parents[b] if i != source]
    roots = tuple(model.root_indices or (model.root_index,))
    if (prior not in roots or not _prior_owned(owners, prior, positions[0])
            or not _equation(statements[prior], doubled_beta, composed)
            or not _equation(add, doubled_composite, zero.lhs)
            or not _vanishing(composite_zero, doubled_composite)
            or not _vanishing(doubled_zero, twice)
            or len(parents[c]) != 2 or set(parents[c]) != {a, b}
            or len(parents[d]) != 2 or c not in parents[d]
            or len(parents[e]) != 2 or d not in parents[e]):
        return None
    double_eq, = [i for i in parents[d] if i != c]
    four_eq, = [i for i in parents[e] if i != d]
    if (double_eq in owners or four_eq in owners or parents[double_eq] != (prior,)
            or not _equation(statements[double_eq], twice, doubled_composite)
            or not _equation(statements[four_eq], four_zero.lhs, twice)
            or len(parents[four_eq]) != 1):
        return None
    ambient, = parents[four_eq]
    member = statements[ambient]
    if (type(member) is not HomotopyGroupMembershipStatement or member.element != beta
            or not _prior_owned(owners, ambient, positions[0])
            or not _replayed(model, prior_zero, prior, ambient, double_eq, four_eq, *keys)):
        return None
    label = _given_label(model, source)
    if not label:
        return None
    reference = f"({roots.index(prior) + 1})"
    chain = " = ".join(_expr(v) for v in (four_zero.lhs, twice, doubled_composite, zero.lhs, Zero()))
    old_zero, prior_math = _latex(zero), _latex(statements[prior_zero])
    if not all((chain, old_zero, prior_math)):
        return None
    old = (f"${old_zero}$.", reference + f" および{label}および既に示した零等式より, ${chain}$.")
    if tuple(lines[p] for p in positions) != old:
        return None
    text = (f"既に示した ${prior_math}$ を用い, {reference} および{label}より, ${chain}$.")
    return PrimaryMembershipNarrativeEdit("fourfold_zero", positions, keys, text)


def _primary_membership(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (1, 1), model, scope, protected)
    if keys is None:
        return None
    a, b = keys
    statements = tuple(s.conclusion for s in model.steps)
    component, member = statements[a], statements[b]
    if (type(component) is not PrimaryComponentMembershipStatement
            or type(component.component) is not PrimaryComponent or component.component.prime != 2
            or type(member) is not TodaPrimaryGroupMembershipStatement
            or type(member.group) is not TodaPrimaryGroup or member.element != component.element
            or member.group != TodaPrimaryGroup(component.component.group_dimension, component.component.sphere_dimension)
            or len(parents[a]) != 2 or len(parents[b]) != 2 or a not in parents[b]):
        return None
    source, = [i for i in parents[b] if i != a]
    if type(statements[source]) is not Toda43PrimaryGroupDefinition or statements[source] != Toda43PrimaryGroupDefinition():
        return None
    ordinary = HomotopyGroupMembershipStatement(component.element, component.component.group_dimension, component.component.sphere_dimension)
    witnesses = [i for i in parents[a] if statements[i] == ordinary]
    if len(witnesses) != 1:
        return None
    ambient, = witnesses
    four, = [i for i in parents[a] if i != ambient]
    if (not _vanishing(statements[four], Multiple(4, component.element))
            or not all(_prior_owned(owners, i, positions[0]) for i in (ambient, four))
            or not _replayed(model, ambient, four, *keys)):
        return None
    label = _given_label(model, source)
    part, result, zero = _latex(component), _latex(member), _latex(statements[four])
    if not all((part, result, zero, label)):
        return None
    if tuple(lines[p] for p in positions) != (f"${part}$.", f"{label}を用いて, ${result}$."):
        return None
    text = f"${zero}$ より, ${part}$ であり, {label}より, ${result}$."
    return PrimaryMembershipNarrativeEdit("primary_membership", positions, keys, text)


def project_owned_primary_membership_narrative(lines, model, owners):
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
            for selector, length in ((_fourfold_zero, 2), (_primary_membership, 2)):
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
