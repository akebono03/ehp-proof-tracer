"""Connect verified degree-two preparation and signed Toda bracket transformations."""
from __future__ import annotations

from typing import NamedTuple

from barratt_hilton_rules import HomotopyGroupMembershipStatement
from expression import Composition, HomotopyElement, IteratedSuspension, Multiple, ScalarSum, ScalarSymbol, Suspension, TodaBracket, Zero
from homotopy_groups import FreeCyclicGroup
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import ProjectionRows, group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_double import Toda13SuspensionSchema, Toda14CompositionSchema
from phase182_lemma52_hopf import Toda21CompositionSchema
from phase183_r6b1_exactness_narrative import _checked_section_headings, _citation_labels
from phase183_r6b2_direct_consequence_narrative import _expr, _latex
from phase183_r6b3_case_representative_narrative import _given_label, _prior_owned
from phase183_r6b6_hopf_narrative import _keys, _eq, _zero, _edges, _s, _generator, _cyclic, _typed_source
from proof import ProofRule, Relation
from toda_rules import TodaBracketMembershipStatement, TodaLemma52BracketCompositionMembershipStatement


class BracketNarrativeEdit(NamedTuple):
    family: str
    positions: tuple[int, ...]
    keys: tuple[int, ...]
    text: str


def _replayed(model, *indices):
    return all(replayable_inference(_s(model, i), model.steps[i]) for i in indices)


def _hypothesis(model, i):
    return i in model.hypothesis_indices and model.steps[i].rule is ProofRule.HYPOTHESIS


def _two_identity(value, degree):
    return (type(value) is Multiple and value.coefficient == 2
            and _generator(value.expression, "ι", degree)
            and value.expression.dimension == degree)


def _section(lines, position):
    headings = [row for row in lines[:position] if row.startswith("### (") and row.endswith(") の証明")]
    return headings[-1][4:-4] if headings else None


def _prior_math(lines, model, owners, index, position):
    if not _prior_owned(owners, index, position) or not _replayed(model, index):
        return False
    claim = _s(model, index)
    math = _latex(claim)
    spans = lines[owners[index][0]].split("$")[1::2]
    if math and math in spans:
        return True
    if type(claim) is Relation and _zero(claim, claim.lhs):
        return any(part.startswith(_expr(claim.lhs) + " = ") and part.endswith(" = 0") for part in spans)
    return False


def _suspensions(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _keys(lines, model, owners, groups, positions, scope, protected, (1, 1))
    if keys is None or not _replayed(model, *keys):
        return None
    a, b = keys
    first, second = (_s(model, i) for i in keys)
    if (type(first) is not Relation or type(second) is not Relation
            or type(first.lhs) is not Suspension or type(second.lhs) is not IteratedSuspension
            or type(first.lhs.expression) is not Multiple or type(first.lhs.expression.expression) is not HomotopyElement
            or second.lhs.exponent != 2 or second.lhs.expression != first.lhs.expression
            or len(parents[a]) != 1):
        return None
    degree = first.lhs.expression.expression.dimension
    source, = parents[a]
    if (type(degree) is not ScalarSymbol or not _two_identity(first.lhs.expression, degree)
            or not _two_identity(first.rhs, ScalarSum(degree, 1))
            or not _two_identity(second.rhs, ScalarSum(degree, 2))
            or not _eq(first, first.lhs, first.rhs) or not _eq(second, second.lhs, second.rhs)
            or not _edges(parents, b, a, source)):
        return None
    diagonal = _s(model, source)
    if (not _cyclic(diagonal, FreeCyclicGroup)
            or type(diagonal.lhs.sphere_dimension) is not ScalarSymbol
            or diagonal.lhs.group_dimension != diagonal.lhs.sphere_dimension
            or not _generator(diagonal.rhs.generator, "ι", diagonal.lhs.sphere_dimension)):
        return None
    label = _given_label(model, source)
    x, y = _latex(first), _latex(second)
    if not label or not x or not y or tuple(lines[p] for p in positions) != (
            f"{label}より, ${x}$.", f"{label}を用いて, ${y}$."):
        return None
    return BracketNarrativeEdit("symbolic_degree_suspensions", positions, keys,
                                f"{label}より, ${x}$, ${y}$.")


def _zero_conditions(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _keys(lines, model, owners, groups, positions, scope, protected, (2, 2))
    if keys is None or not _replayed(model, *keys):
        return None
    a, b, c, d = keys
    first, first_zero, second, second_zero = (_s(model, i) for i in keys)
    if (type(first) is not Relation or type(second) is not Relation
            or type(first.lhs) is not Composition or type(second.lhs) is not Composition
            or not _eq(first, first.lhs, Multiple(2, first.lhs.left))
            or not _eq(second, second.lhs, Multiple(2, second.lhs.left))
            or not _zero(first_zero, first.lhs) or not _zero(second_zero, second.lhs)
            or type(first.lhs.left) is not HomotopyElement or type(second.lhs.left) is not HomotopyElement
            or not _two_identity(first.lhs.right, ScalarSum(first.lhs.left.dimension, 1)
                                 if type(first.lhs.left.dimension) is ScalarSymbol else first.lhs.left.dimension + 1)
            or not _two_identity(second.lhs.right, second.lhs.left.dimension)
            or len(parents[a]) != 1 or len(parents[c]) != 2 or len(parents[b]) != 2
            or len(parents[d]) != 2 or a not in parents[b] or c not in parents[d]):
        return None
    source, = parents[a]
    prior, = (i for i in parents[b] if i != a)
    hyp_zero, = (i for i in parents[d] if i != c)
    if source not in parents[c]:
        return None
    hyp_group, = (i for i in parents[c] if i != source)
    label = _typed_source(model, source, Toda21CompositionSchema())
    if (not label or not _zero(_s(model, prior), first.rhs)
            or not _prior_math(lines, model, owners, prior, positions[0])
            or not _hypothesis(model, hyp_zero) or not _zero(_s(model, hyp_zero), second.rhs)
            or not _hypothesis(model, hyp_group)
            or type(_s(model, hyp_group)) is not HomotopyGroupMembershipStatement
            or _s(model, hyp_group).element != second.lhs.left):
        return None
    prev = _section(lines, owners[prior][0])
    current = _section(lines, positions[0])
    if not prev or prev == current:
        return None
    x = " = ".join(_expr(v) for v in (first.lhs, first.rhs, Zero()))
    y = " = ".join(_expr(v) for v in (second.lhs, second.rhs, Zero()))
    if tuple(lines[p] for p in positions) != (
            f"{label}および既に示した零等式より, ${x}$.",
            f"仮定および{label}より, ${y}$."):
        return None
    return BracketNarrativeEdit("degree_two_zero_conditions", positions, keys,
        f"{label}および{prev} の証明で得た零等式より, ${x}$, 仮定および{label}より, ${y}$.")


def _bracket_transform(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _keys(lines, model, owners, groups, positions, scope, protected, (1, 1, 1))
    if keys is None or not _replayed(model, *keys):
        return None
    a, b, c = keys
    degree, first, second = (_s(model, i) for i in keys)
    if (type(first) is not TodaLemma52BracketCompositionMembershipStatement
            or type(second) is not TodaLemma52BracketCompositionMembershipStatement
            or type(first.element) is not Multiple or first.element.coefficient != 2
            or first.element != second.element or first.outer_left != second.outer_left
            or type(first.bracket) is not TodaBracket or type(second.bracket) is not TodaBracket
            or first.bracket_sign != 1 or first.bracket_suspension_exponent != 1 or first.bracket.index is not None
            or second.bracket_sign != -1 or second.bracket_suspension_exponent != 0 or second.bracket.index != 1
            or type(first.bracket.second) is not HomotopyElement
            or second.bracket.second != Suspension(first.bracket.second)
            or type(degree) is not Relation or type(degree.lhs) is not Composition
            or not _eq(degree, degree.lhs, first.element) or degree.lhs.left != first.element.expression
            or len(parents[a]) != 2 or len(parents[b]) != 9 or len(parents[c]) != 7
            or a not in parents[b] or b not in parents[c]):
        return None
    alpha, beta, eta = first.bracket.second, first.element.expression, first.outer_left
    idx = alpha.dimension
    if (type(idx) is not ScalarSymbol or type(eta) is not HomotopyElement or type(eta.dimension) is not int
            or not _two_identity(first.bracket.first, eta.dimension)
            or not _two_identity(second.bracket.first, eta.dimension + 1)
            or not _two_identity(first.bracket.third, idx)
            or not _two_identity(second.bracket.third, ScalarSum(idx, 1))
            or not _two_identity(degree.lhs.right, ScalarSum(idx, 2))):
        return None
    def unique(indices, predicate):
        matched = [i for i in indices if predicate(_s(model, i))]
        return matched[0] if len(matched) == 1 else None
    add = unique(parents[a], lambda s: s == Toda21CompositionSchema())
    prop14 = unique(parents[b], lambda s: s == Toda14CompositionSchema())
    prop13 = unique(parents[c], lambda s: s == Toda13SuspensionSchema())
    if None in (add, prop14, prop13):
        return None
    lab_add, lab14, lab13 = (_given_label(model, i) for i in (add, prop14, prop13))
    if not all((lab_add, lab14, lab13)):
        return None
    member, = (i for i in parents[a] if i != add)
    hyp = _s(model, member)
    if (not _hypothesis(model, member) or type(hyp) is not TodaBracketMembershipStatement
            or hyp.element != beta or hyp.bracket != TodaBracket(eta, second.bracket.first, second.bracket.second, index=1)):
        return None
    hgroup = unique(parents[b], lambda s: type(s) is HomotopyGroupMembershipStatement and s.element == alpha
                    and s.group_dimension == idx and s.sphere_dimension == eta.dimension)
    e0 = unique(parents[b], lambda s: _eq(s, Suspension(first.bracket.first), second.bracket.first))
    e1 = unique(parents[c], lambda s: _eq(s, Suspension(first.bracket.third), second.bracket.third))
    e2 = unique(parents[b], lambda s: _eq(s, IteratedSuspension(first.bracket.third, 2), degree.lhs.right))
    z0 = unique(parents[b], lambda s: _zero(s, Composition(eta, second.bracket.first)))
    z1 = unique(parents[b], lambda s: _zero(s, Composition(first.bracket.first, alpha)))
    z2 = unique(parents[b], lambda s: _zero(s, Composition(alpha, first.bracket.third)))
    if (None in (hgroup, e0, e1, e2, z0, z1, z2) or not _hypothesis(model, hgroup)
            or not _edges(parents, b, prop14, hgroup, member, e0, e2, z0, z1, z2, a)
            or not _edges(parents, c, prop13, b, hgroup, e0, e1, z1, z2)
            or not all(_prior_math(lines, model, owners, i, positions[0]) for i in (e0, e1, e2, z0, z1, z2))):
        return None
    # Only explicitly refer to a previous section if the zero condition is
    # present there, including in a previously merged equality chain.
    prior_section = _section(lines, owners[z1][0])
    if not prior_section or prior_section == _section(lines, positions[0]):
        return None
    z1rel = _s(model, z1)
    zero_math = _latex(z1rel)
    if not zero_math:
        return None
    x, y, z = _latex(degree), _latex(first), _latex(second)
    if not all((x, y, z)) or tuple(lines[p] for p in positions) != (
        f"仮定および{lab_add}を用いて, ${x}$.",
        f"仮定および{lab14}を用いて, ${y}$.",
        f"仮定および{lab13}を用いて, ${z}$."):
        return None
    return BracketNarrativeEdit("signed_bracket_transformation", positions, keys,
        f"{prior_section} の証明で得た ${zero_math}$ を用い, 仮定および{lab_add}より, ${x}$ であり, "
        f"仮定および{lab14}を用いて, ${y}$ となるから, {lab13}より, ${z}$.")


def project_owned_bracket_narrative(lines, model, owners):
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
            for selector, length in ((_suspensions, 2), (_zero_conditions, 2), (_bracket_transform, 3)):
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
