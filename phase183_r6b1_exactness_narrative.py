"""Present checked EHP exactness applications in connected sentences.

Call only on the actual final owned rows. The proof model, search and
source registry remain unchanged. An unsupported interval is left intact.
"""
from __future__ import annotations

import re
from typing import NamedTuple

from expression import MapApplication, Zero
from homotopy_groups import (
    TodaDeltaMap, TodaPrimaryGroup, TodaPrimaryGroupMembershipStatement,
    TodaSuspensionMap,
)
from map_facts import EHP_DELTA_MAP, EHP_E_MAP, EHP_H_MAP
from phase165_r14_r6_generic_iso import MapInjective
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import (
    ExpandedEmissionOwner, ProjectionRows, group_emission_owners,
)
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from proof import ProofRule, Relation, RelationType
from toda_rules import TodaDeltaZeroStatement, TodaProp42ExactnessStatement


class ExactnessNarrativeEdit(NamedTuple):
    family: str
    positions: tuple[int, ...]
    keys: tuple[int, ...]
    text: str


def _source_prefix(model, index):
    """Require the displayed citation to come from the actual bound step."""
    step = model.steps[index]
    numbers = model.step_citation_numbers[index]
    if not numbers:
        locate = {id(s): i for i, s in enumerate(model.steps)}
        numbers = tuple(dict.fromkeys(n for p in step.premises
                                      if p.rule is ProofRule.GIVEN
                                      for n in model.step_citation_numbers[locate[id(p)]]))
    if (not numbers or len(set(numbers)) != len(numbers)
            or any(type(n) is not int or n <= 0 for n in numbers)
            or not set(numbers) <= {c.number for c in model.citations}):
        return None
    return ", ".join(f"[R{n}]" for n in numbers) + "より, "


def _citation_labels(text):
    return frozenset(re.findall(r"\[R(\d+)\]", text))


def _prior_label(index, roots, owners, start):
    if index not in roots or index not in owners or owners[index][0] >= start:
        return None
    return f"({roots.index(index) + 1})"


def _checked_rows(lines, groups, owners, positions, lengths, model, scope, protected):
    """Return keys only for contiguous complete owned occurrences."""
    if (len(positions) != len(lengths) or not positions
            or positions != tuple(range(positions[0], positions[-1] + 1, 2))):
        return None
    keys = []
    for pos, length in zip(positions, lengths):
        if (pos not in groups or pos + 1 >= len(lines) or lines[pos + 1] != ""
                or pos + 1 in groups or len(groups[pos][1]) != length
                or not lines[pos].endswith(".") or "\n" in lines[pos] or "\r" in lines[pos]):
            return None
        for index in groups[pos][1]:
            if (index not in scope or isinstance(owners[index], ExpandedEmissionOwner)
                    or model.steps[index].rule is not ProofRule.INFERENCE):
                return None
            keys.append(index)
    if (len(set(keys)) != len(keys) or set(keys[:-1]) & protected
            or keys[-1] in model.hypothesis_indices):
        return None
    return tuple(keys)


def _typed_exactness_math(window, *, scoped):
    if not all(type(g) is TodaPrimaryGroup
               for g in (window.source_term, window.middle_term, window.target_term)):
        return None
    symbols = {EHP_E_MAP: "E", EHP_H_MAP: "H", EHP_DELTA_MAP: r"\Delta"}
    if window.first_map not in symbols or window.second_map not in symbols:
        return None
    if scoped:
        from toda_proof_narrative_renderer import render_toda_primary_group_latex
        display = render_toda_primary_group_latex
        gap = ""
    else:
        from phase168_r3_27_typed_statement_projection import group_tex
        display = group_tex
        gap = " "
    parts = tuple(display(g) for g in (window.source_term, window.middle_term, window.target_term))
    if not all(isinstance(p, str) and p for p in parts):
        return None
    a, b, c = parts
    f, g = symbols[window.first_map], symbols[window.second_map]
    return a + gap + rf"\xrightarrow{{{f}}}" + gap + b + gap + rf"\xrightarrow{{{g}}}" + gap + c


def _injective_exactness_edit(lines, model, owners, groups, positions,
                              scope, parents, protected):
    """E injective, Delta-E exact, therefore Delta is the zero map."""
    keys = _checked_rows(lines, groups, owners, positions, (1, 1, 1),
                         model, scope, protected)
    if keys is None:
        return None
    a, b, c = keys
    injective, exact, zero = (model.steps[i].conclusion for i in keys)
    if (type(injective) is not MapInjective
            or type(exact) is not TodaProp42ExactnessStatement
            or type(zero) is not TodaDeltaZeroStatement
            or len(parents[c]) != 2 or set(parents[c]) != {a, b}):
        return None
    w = exact.window
    if (w.first_map != EHP_DELTA_MAP or w.second_map != EHP_E_MAP
            or injective.map != TodaSuspensionMap(w.middle_term, w.target_term)
            or zero.map != TodaDeltaMap(w.source_term, w.middle_term)):
        return None
    from phase168_r3_27_typed_statement_projection import group_tex

    sequence = _typed_exactness_math(w, scoped=False)
    source, middle, target = (group_tex(g) for g in (w.source_term, w.middle_term, w.target_term))
    pa, pb = _source_prefix(model, a), _source_prefix(model, b)
    if None in (source, middle, target, sequence, pa, pb):
        return None
    e = rf"$E: {middle}\to {target}$ は単射"
    ex = f"${sequence}$ は完全"
    delta = rf"$\Delta: {source}\to {middle}$ は零写像."
    if tuple(lines[p] for p in positions) != (pa + e + ".", pb + ex + ".", delta):
        return None
    if not all(replayable_inference(model.steps[i].conclusion, model.steps[i]) for i in keys):
        return None
    text = pa + e + "であり, " + pb + ex + r"であるから, $\operatorname{Im}\Delta=\ker E=0$ となり, " + delta
    return ExactnessNarrativeEdit("injective_exactness_zero_map", positions, keys, text)


def _image_exactness_edits(lines, model, owners, groups, positions, scope,
                           parents, protected, roots):
    """Exact window and prior membership; substitute a proved equality.

    All six logical owners are retained across two ordinary sentences.
    The two earlier roots must really be available in earlier sections.
    """
    keys = _checked_rows(lines, groups, owners, positions, (1, 1, 1, 1, 2),
                         model, scope, protected)
    if keys is None:
        return ()
    ex, member, killed, other, equality, terminal = keys
    exact, image, zero, value, substitute, result = (model.steps[i].conclusion for i in keys)
    if (type(exact) is not TodaProp42ExactnessStatement
            or type(image) is not TodaPrimaryGroupMembershipStatement
            or type(value) is not TodaPrimaryGroupMembershipStatement
            or not all(type(r) is Relation for r in (zero, substitute, result))
            or not isinstance(image.element, MapApplication)):
        return ()
    w = exact.window
    if (image.element.map != w.first_map or image.group != w.middle_term
            or value.group != w.middle_term
            or zero.relation_type is not RelationType.ZERO or zero.rhs != Zero()
            or zero.lhs != MapApplication(w.second_map, image.element)
            or substitute.relation_type is not RelationType.EQUALITY
            or substitute.lhs != MapApplication(w.second_map, value.element)
            or substitute.rhs != zero.lhs
            or result.relation_type is not RelationType.ZERO
            or result.lhs != substitute.lhs or result.rhs != Zero()):
        return ()
    src = tuple(p for p in parents[member] if p != ex)
    alias = tuple(p for p in parents[other] if p != member)
    if (len(src) != 1 or len(alias) != 1 or src[0] == alias[0]
            or set(parents[member]) != {ex, src[0]} or len(parents[member]) != 2
            or set(parents[killed]) != {ex, src[0], member} or len(parents[killed]) != 3
            or set(parents[other]) != {member, alias[0]} or len(parents[other]) != 2
            or set(parents[equality]) != {alias[0], member, other, ex} or len(parents[equality]) != 4
            or set(parents[terminal]) != {killed, equality} or len(parents[terminal]) != 2):
        return ()
    prior_member, prior_equal = src[0], alias[0]
    origin = model.steps[prior_member].conclusion
    proved = model.steps[prior_equal].conclusion
    if (type(origin) is not TodaPrimaryGroupMembershipStatement
            or origin.element != image.element.expression or origin.group != w.source_term
            or type(proved) is not Relation or proved.relation_type is not RelationType.EQUALITY
            or proved.lhs != image.element or proved.rhs != value.element):
        return ()
    a = _prior_label(prior_member, roots, owners, positions[0])
    b = _prior_label(prior_equal, roots, owners, positions[0])
    if a is None or b is None:
        return ()
    from web_group_proof_common import _group_proof_statement_latex, _expression_latex
    from toda_proof_narrative_renderer import render_toda_primary_group_latex

    sequence = _typed_exactness_math(w, scoped=True)
    prefix = _source_prefix(model, ex)
    if sequence is None or prefix is None:
        return ()
    def latex(statement):
        text, problem = _group_proof_statement_latex(statement, scoped=True)
        return text if problem is None else None

    image_math, zero_math, value_math = (latex(x) for x in (image, zero, value))
    eq_math, root_math = (latex(x) for x in (substitute, result))
    if not all(x is not None for x in (image_math, zero_math, value_math, eq_math, root_math)):
        return ()
    s = _expression_latex(substitute.lhs)
    t = _expression_latex(substitute.rhs)
    chain = f"{s} = {t} = 0"
    if eq_math != f"{s} = {t}" or root_math != f"{s} = 0":
        return ()
    initial = prefix + f"${sequence}$ は完全"
    before = (
        initial + ".",
        a + f" より, ${image_math}$.",
        a + f" および完全性より, ${zero_math}$.",
        b + f" より, ${value_math}$.",
        b + f" より, 既に示した等式を代入して, ${chain}$.",
    )
    if tuple(lines[p] for p in positions) != before:
        return ()
    # The equality between the two members is already a numbered conclusion.
    middle = render_toda_primary_group_latex(w.middle_term)
    left, right = _expression_latex(value.element), _expression_latex(image.element)
    if image_math != rf"{right}\in {middle}" or value_math != rf"{left}\in {middle}":
        return ()
    if not all(replayable_inference(model.steps[i].conclusion, model.steps[i]) for i in keys):
        return ()
    first = initial + f"であり, {a} より, ${image_math}$."
    second = b + rf" より, ${left} = {right}\in {middle}$ であるから, 完全性より, ${chain}$."
    return (
        ExactnessNarrativeEdit("exactness_image_membership", positions[:2], keys[:2], first),
        ExactnessNarrativeEdit("exactness_image_zero_substitution", positions[2:], keys[2:], second),
    )


def _checked_section_headings(lines, model, owners, reps, parents, roots):
    from phase183_r3b_proof_sections import plan_owned_proof_sections

    headings = [(p, i) for i in range(1, len(roots) + 1)
                for p, text in enumerate(lines) if text == f"### ({i}) の証明"]
    if (len(headings) != len(roots) or headings != sorted(headings)
            or any(p + 1 >= len(lines) or lines[p + 1] != "" for p, _ in headings)):
        return False
    projection = ProjectionRows(lines)
    for p, _ in reversed(headings):
        projection.replace(p, p + 2, [], [])
    current = dict(owners)
    output = projection.synchronize(lines, current)
    plan = plan_owned_proof_sections(output, roots, parents, reps, current)
    return (set(current) == set(owners)
            and plan == tuple((p - 2 * (i - 1), i) for p, i in headings))


def project_owned_exactness_narrative(lines, model, owners):
    """Return rows, exact owners and a ledger; leave unsupported input intact."""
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
        if begin >= end or any(line.strip() for line in lines[end + 1:]):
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
        if model.root_index is None and not _checked_section_headings(
                lines, model, owners, reps, raw_parents, roots):
            return unchanged
        edits = []
        used = set()
        for p in sorted(groups):
            if p in used:
                continue
            positions = tuple(range(p, p + 6, 2))
            edit = (_injective_exactness_edit(
                lines, model, owners, groups, positions, scope, parents, protected)
                if positions[-1] < end else None)
            matches = (edit,) if edit is not None else ()
            if not matches and model.root_index is None:
                positions = tuple(range(p, p + 10, 2))
                if positions[-1] < end:
                    matches = _image_exactness_edits(
                        lines, model, owners, groups, positions, scope, parents, protected, roots)
            if not matches:
                continue
            if any(_citation_labels(e.text) != _citation_labels(" ".join(lines[q] for q in e.positions))
                   or not e.text.endswith(".") or "\n" in e.text or "\r" in e.text
                   for e in matches):
                return unchanged
            edits.extend(matches)
            used.update(p for e in matches for p in e.positions)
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
                keys = tuple(k for q in origin for k in groups[q][1])
                expected[p] = (output[p], keys)
            elif origin in groups:
                expected[p] = groups[origin]
            elif origin is not None and output[p] is not lines[origin]:
                return unchanged
        if (set(updated) != set(owners) or actual != expected
                or any(output[p] != e.text
                       for e in edits for p in [updated[e.keys[-1]][0]])):
            return unchanged
        if model.root_index is None and not _checked_section_headings(
                output, model, updated, reps, raw_parents, roots):
            return unchanged
        return output, updated, tuple(edits)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return unchanged
