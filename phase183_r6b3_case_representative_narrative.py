"""Connect checked case arguments and the resulting bracket representative."""
from __future__ import annotations

from typing import NamedTuple

from barratt_hilton_rules import HomotopyGroupMembershipStatement
from expression import Composition, HomotopyElement, Multiple, ScalarSymbol, Suspension, Zero
from homotopy_groups import FreeCyclicGroup, TodaPrimaryGroup
from phase165_r12_r15_toda51 import Toda51BelowDiagonalZeroStatement
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import ProjectionRows, group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_double import CaseClaim, DefinedBracket, IndexCase, Toda12ZeroEntrySchema, Toda37RepresentativeSchema
from phase183_r6b1_exactness_narrative import _checked_rows, _checked_section_headings, _citation_labels
from phase183_r6b2_direct_consequence_narrative import _equal_relation, _latex, _zero_relation
from proof import ProofRule
from toda_rules import (
    TodaBracketMembershipStatement, TodaLemma52BracketCompositionMembershipStatement,
    TodaLemma52BracketRepresentativeStatement,
)


class CaseNarrativeEdit(NamedTuple):
    family: str
    positions: tuple[int, ...]
    keys: tuple[int, ...]
    text: str


def _replayed(model, *indices):
    return all(replayable_inference(model.steps[i].conclusion, model.steps[i]) for i in indices)


def _prior_owned(owners, index, position):
    return index in owners and owners[index][0] < position


def _given_label(model, index):
    step = model.steps[index]
    if step.rule is not ProofRule.GIVEN:
        return None
    numbers = model.step_citation_numbers[index]
    if (not numbers or len(set(numbers)) != len(numbers)
            or any(type(n) is not int or n <= 0 or len([
                c for c in model.citations if c.number == n and index in c.step_indices
                and c.statement_bodies
            ]) != 1 for n in numbers)):
        return None
    return ", ".join(f"[R{n}]" for n in numbers)


def _same_case(*claims, case):
    return bool(claims and all(type(c) is CaseClaim and type(c.index) is ScalarSymbol
                               and c.index == claims[0].index and c.case is case for c in claims))


def _condition(claim):
    from toda_human_readable_renderer import _render_scalar_latex
    index = _render_scalar_latex(claim.index)
    return index + ">3" if claim.case is IndexCase.POSITIVE_STEM else r"1\le " + index + r"\le3"


def _case_math(claim):
    body = _latex(claim.statement)
    if not body:
        return None
    return _condition(claim) + r"\quad\Longrightarrow\quad " + body


def _hypotheses(model, indices, claim, alpha):
    """Check membership and the two-torsion hypothesis; no new dimension premise."""
    if len(indices) != 2 or any(i not in model.hypothesis_indices
                                or model.steps[i].rule is not ProofRule.HYPOTHESIS for i in indices):
        return False
    statements = tuple(model.steps[i].conclusion for i in indices)
    members = [s for s in statements if type(s) is HomotopyGroupMembershipStatement]
    zeros = [s for s in statements if _zero_relation(s)]
    return (len(members) == len(zeros) == 1 and members[0].element == alpha
            and members[0].group_dimension == claim.index and members[0].sphere_dimension == 3
            and zeros[0].lhs == Multiple(2, alpha))


def _positive_representative(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (1, 1), model, scope, protected)
    if keys is None:
        return None
    a, b = keys
    defined, claim = (model.steps[i].conclusion for i in keys)
    if (type(defined) is not DefinedBracket or not _same_case(claim, case=IndexCase.POSITIVE_STEM)
            or type(claim.statement) is not TodaBracketMembershipStatement
            or claim.statement.bracket != defined.bracket or type(claim.statement.element) is not Composition
            or type(claim.statement.element.left) is not Suspension
            or claim.statement.element.left != defined.bracket.second
            or len(parents[a]) != 1 or a not in parents[b] or len(parents[b]) != 4):
        return None
    transformed = model.steps[parents[a][0]].conclusion
    if (type(transformed) is not TodaLemma52BracketCompositionMembershipStatement
            or transformed.bracket != defined.bracket or not _prior_owned(owners, parents[a][0], positions[0])):
        return None
    refs = [i for i in parents[b] if type(model.steps[i].conclusion) is Toda37RepresentativeSchema]
    if len(refs) != 1:
        return None
    source = model.steps[refs[0]].conclusion
    label = _given_label(model, refs[0])
    hypotheses = [i for i in parents[b] if i not in (a, refs[0])]
    if (not source.positive_stem_required or source.residue != 2 or source.modulus != 4 or source.eta_order != 2
            or not label or not _hypotheses(model, hypotheses, claim, claim.statement.element.left.expression)
            or not _replayed(model, *keys)):
        return None
    defined_math, implication, body = _latex(defined), _case_math(claim), _latex(claim.statement)
    if not all((defined_math, implication, body)):
        return None
    old = (f"${defined_math}$.", f"仮定および{label}を用いて, ${implication}$.")
    if tuple(lines[p] for p in positions) != old:
        return None
    text = (f"${defined_math}$ であり, 仮定および{label}を用いて, "
            f"${_condition(claim)}$ のとき, ${body}$.")
    return CaseNarrativeEdit("positive_case_representative", positions, keys, text)


def _low_dimensional_zero(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (1, 1, 1), model, scope, protected)
    if keys is None:
        return None
    a, b, c = keys
    diagonal, low, suspended = (model.steps[i].conclusion for i in keys)
    if (not _same_case(low, suspended, case=IndexCase.LOW_DIMENSION)
            or not _zero_relation(low.statement) or not _zero_relation(suspended.statement)
            or suspended.statement.lhs != Suspension(low.statement.lhs)
            or not _equal_relation(diagonal) or diagonal.lhs != TodaPrimaryGroup(3, 3)
            or type(diagonal.rhs) is not FreeCyclicGroup or type(diagonal.rhs.generator) is not HomotopyElement
            or diagonal.rhs.generator.generator is None
            or (diagonal.rhs.generator.generator.family, diagonal.rhs.generator.generator.index) != ("ι", 3)
            or len(parents[a]) != 1 or len(parents[b]) != 4 or a not in parents[b] or parents[c] != (b,)):
        return None
    below_indices = [i for i in parents[b] if type(model.steps[i].conclusion) is Toda51BelowDiagonalZeroStatement]
    if len(below_indices) != 1:
        return None
    below, = below_indices
    label = _given_label(model, below)
    group_label = _given_label(model, parents[a][0])
    hypotheses = [i for i in parents[b] if i not in (a, below)]
    if (not label or label != group_label or model.steps[below].conclusion.locator != "(5.1)"
            or not _hypotheses(model, hypotheses, low, low.statement.lhs)
            or not _replayed(model, *keys)):
        return None
    group_math, low_case, suspended_case = _latex(diagonal), _case_math(low), _case_math(suspended)
    if not all((group_math, low_case, suspended_case)):
        return None
    old = (f"{label}より, ${group_math}$.", f"仮定および{label}を用いて, ${low_case}$.",
           f"${suspended_case}$.")
    if tuple(lines[p] for p in positions) != old:
        return None
    from toda_proof_narrative_renderer import render_toda_primary_group_latex
    from toda_human_readable_renderer import _render_scalar_latex
    below_group = render_toda_primary_group_latex(TodaPrimaryGroup(low.index, 3))
    index = _render_scalar_latex(low.index)
    alpha, image = _latex(low.statement), _latex(suspended.statement)
    if not all((below_group, index, alpha, image)):
        return None
    text = (f"{label}より, ${index}<3$ のとき ${below_group}=0$ であり, ${group_math}$ であるから, "
            f"仮定より, ${_condition(low)}$ のとき, ${alpha}$ となり, ${image}$.")
    return CaseNarrativeEdit("low_dimensional_zero", positions, keys, text)


def _low_dimensional_representative(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (1, 1, 1), model, scope, protected)
    if keys is None:
        return None
    a, b, c = keys
    zero_member, zero_rep, rep = (model.steps[i].conclusion for i in keys)
    if (not _same_case(zero_member, zero_rep, rep, case=IndexCase.LOW_DIMENSION)
            or type(zero_member.statement) is not TodaBracketMembershipStatement
            or type(zero_member.statement.element) is not Zero
            or not _zero_relation(zero_rep.statement) or type(zero_rep.statement.lhs) is not Composition
            or type(rep.statement) is not TodaBracketMembershipStatement
            or rep.statement.bracket != zero_member.statement.bracket or rep.statement.element != zero_rep.statement.lhs
            or len(parents[b]) != 1 or len(parents[c]) != 2 or set(parents[c]) != {a, b}):
        return None
    low, = parents[b]
    claim = model.steps[low].conclusion
    if (not _same_case(zero_member, claim, case=IndexCase.LOW_DIMENSION)
            or not _zero_relation(claim.statement) or type(claim.statement.lhs) is not Suspension
            or zero_rep.statement.lhs.left != claim.statement.lhs
            or zero_member.statement.bracket.second != claim.statement.lhs
            or len(parents[a]) != 3 or low not in parents[a]
            or not _prior_owned(owners, low, positions[0])):
        return None
    defs = [i for i in parents[a] if type(model.steps[i].conclusion) is DefinedBracket]
    refs = [i for i in parents[a] if type(model.steps[i].conclusion) is Toda12ZeroEntrySchema]
    if (len(defs) != 1 or len(refs) != 1
            or model.steps[defs[0]].conclusion.bracket != zero_member.statement.bracket
            or not model.steps[refs[0]].conclusion.zero_entry_contains_zero
            or not _prior_owned(owners, defs[0], positions[0]) or not _replayed(model, low, *keys)):
        return None
    label = _given_label(model, refs[0])
    maths = tuple(_case_math(x) for x in (zero_member, zero_rep, rep))
    bodies = tuple(_latex(x.statement) for x in (zero_member, zero_rep, rep))
    if not label or not all(maths) or not all(bodies):
        return None
    old = (f"{label}を用いて, ${maths[0]}$.", f"${maths[1]}$.", f"${maths[2]}$.")
    if tuple(lines[p] for p in positions) != old:
        return None
    text = (f"{label}を用いて, ${_condition(rep)}$ のとき, ${bodies[0]}$ であり, "
            f"${bodies[1]}$ であるから, ${bodies[2]}$.")
    return CaseNarrativeEdit("low_dimensional_representative", positions, keys, text)


def _exhaustive_representative(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (1, 1), model, scope, protected)
    if keys is None:
        return None
    a, b = keys
    member, projected = (model.steps[i].conclusion for i in keys)
    if (type(member) is not TodaBracketMembershipStatement
            or type(projected) is not TodaLemma52BracketRepresentativeStatement
            or len(parents[a]) != 2 or len(parents[b]) != 2 or a not in parents[b]):
        return None
    branches = tuple(model.steps[i].conclusion for i in parents[a])
    if (not all(type(x) is CaseClaim and type(x.index) is ScalarSymbol and x.statement == member for x in branches)
            or branches[0].index != branches[1].index
            or {x.case for x in branches} != {IndexCase.POSITIVE_STEM, IndexCase.LOW_DIMENSION}
            or any(not _prior_owned(owners, i, positions[0]) for i in parents[a])):
        return None
    prior, = [i for i in parents[b] if i != a]
    membership = model.steps[prior].conclusion
    if (type(membership) is not TodaLemma52BracketCompositionMembershipStatement
            or membership != projected.membership or membership.bracket != member.bracket
            or membership.bracket_sign != -1 or membership.bracket_suspension_exponent != 0
            or projected.representative != Composition(membership.outer_left, Multiple(-1, member.element))
            or not _prior_owned(owners, prior, positions[0]) or not _replayed(model, *parents[a], *keys)):
        return None
    first, second = _latex(member), _latex(projected)
    if not first or not second or tuple(lines[p] for p in positions) != (f"${first}$.", f"${second}$."):
        return None
    return CaseNarrativeEdit("exhaustive_case_representative", positions, keys,
                             f"いずれの場合も ${first}$ であるから, ${second}$.")


def project_owned_case_representative_narrative(lines, model, owners):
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
            for selector, length in ((_low_dimensional_zero, 3), (_low_dimensional_representative, 3),
                                     (_positive_representative, 2), (_exhaustive_representative, 2)):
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
