"""Merge the checked final exactness window and substitution, preserving owners."""
from __future__ import annotations

from typing import NamedTuple

from expression import MapApplication, Zero
from homotopy_groups import TodaPrimaryGroupMembershipStatement
from map_facts import EHP_DELTA_MAP, EHP_H_MAP
from phase165_r12_r11_prop42_unified import TodaProp42GeneralExactnessStatement
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import ProjectionRows, group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase183_r6b1_exactness_narrative import (
    _checked_rows, _checked_section_headings, _citation_labels, _prior_label,
    _typed_exactness_math,
)
from phase183_r6b2_direct_consequence_narrative import _expr, _latex
from phase183_r6b11a_representative_conclusion_reason import _source_body_label
from proof import Relation, RelationType
from toda_rules import TodaProp42ExactnessStatement


_SOURCE = (r"$\pi_i^n\xrightarrow{E}\pi_{i+1}^{n+1}\xrightarrow{H}"
           r"\pi_{i+1}^{2n+1}\xrightarrow{\Delta}\pi_{i-1}^{n}"
           r"\xrightarrow{E}\pi_i^{n+1}$ は完全.")


class ExactnessConclusionEdit(NamedTuple):
    positions: tuple[int, ...]
    keys: tuple[int, ...]
    before: tuple[str, ...]
    after: str


def _require(condition):
    if not condition:
        raise ValueError("exactness conclusion not verified")


def project_owned_exactness_conclusion_narrative(lines, model, owners):
    """Apply a single typed, source-checked many-to-one narrative projection."""
    unchanged = (lines, owners, ())
    try:
        if model.root_index is not None or not isinstance(owners, dict) or not owners:
            return unchanged
        reps = project_step_representatives(model, preserve_recorded_indices=False)
        context = narrative_graph_context(model, representatives=reps)
        if context is None:
            return unchanged
        scope, raw_parents, _, _ = context
        parents = tuple(tuple(reps[p] for p in ps) for ps in raw_parents)
        roots = tuple(model.root_indices)
        _require(roots and len(set(roots)) == len(roots) and set(roots) <= set(owners)
                 and all(k in scope and reps[k] == k for k in owners)
                 and lines.count("証明") == lines.count("□") == 1
                 and _checked_section_headings(lines, model, owners, reps, raw_parents, roots))
        groups = group_emission_owners(owners, lines)
        protected = set(roots) | set(model.hypothesis_indices)

        def claim(k):
            return model.steps[k].conclusion

        # Select the final root's complete owned interval, not a route or row number.
        terminal = roots[-1]
        last = owners[terminal][0]
        pos = last - 2
        _require(last + 2 == lines.index("□") and pos >= 0)
        keys = _checked_rows(lines, groups, owners, (pos, last), (2, 4),
                             model, scope, protected)
        _require(keys is not None and keys[-1] == terminal)
        ex, member, killed, other, equality, final = keys
        exact, image, zero, value, sub, result = map(claim, keys)
        _require(type(exact) is TodaProp42ExactnessStatement
                 and type(image) is type(value) is TodaPrimaryGroupMembershipStatement
                 and type(zero) is type(sub) is type(result) is Relation
                 and type(image.element) is MapApplication)
        w = exact.window
        _require(w.first_map == EHP_H_MAP and w.second_map == EHP_DELTA_MAP
                 and image.element.map == w.first_map and image.group == value.group == w.middle_term
                 and zero.relation_type is RelationType.ZERO and zero.rhs == Zero()
                 and zero.lhs == MapApplication(w.second_map, image.element)
                 and sub.relation_type is RelationType.EQUALITY
                 and sub.lhs == MapApplication(w.second_map, value.element) and sub.rhs == zero.lhs
                 and result.relation_type is RelationType.ZERO and result.lhs == sub.lhs
                 and result.rhs == Zero())
        src, = [k for k in parents[member] if k != ex]
        alias, = [k for k in parents[other] if k != member]
        _require(src != alias and len(parents[member]) == 2 and ex in parents[member]
                 and len(parents[other]) == 2 and member in parents[other]
                 and len(parents[killed]) == 3 and set(parents[killed]) == {ex, src, member}
                 and len(parents[equality]) == 4 and set(parents[equality]) == {alias, member, other, ex}
                 and len(parents[final]) == 2 and set(parents[final]) == {killed, equality})
        origin, proved = claim(src), claim(alias)
        _require(type(origin) is TodaPrimaryGroupMembershipStatement
                 and origin.element == image.element.expression and origin.group == w.source_term
                 and type(proved) is Relation and proved.relation_type is RelationType.EQUALITY
                 and proved.lhs == image.element and proved.rhs == value.element
                 and all(replayable_inference(claim(k), model.steps[k]) for k in (*keys, src, alias)))
        a, b = (_prior_label(k, roots, owners, pos) for k in (src, alias))
        _require(a is not None and b is not None)
        source, = parents[ex]
        label = _source_body_label(model, source, TodaProp42GeneralExactnessStatement(),
                                   "Proposition 4.2 (4.4)", _SOURCE)
        from toda_proof_narrative_renderer import render_toda_primary_group_latex

        sequence = _typed_exactness_math(w, scoped=True)
        middle = render_toda_primary_group_latex(w.middle_term)
        left, right = _expr(value.element), _expr(image.element)
        beta = _expr(origin.element)
        s, t = _expr(sub.lhs), _expr(sub.rhs)
        _require(all(isinstance(x, str) and x for x in (sequence, middle, left, right, beta, s, t))
                 and _latex(image) == rf"{right}\in {middle}"
                 and _latex(value) == rf"{left}\in {middle}"
                 and _latex(sub) == f"{s} = {t}" and _latex(result) == f"{s} = 0")
        membership = rf"{left} = {right}\in {middle}"
        chain = f"{s} = {t} = 0"
        before = (f"{label}より, ${sequence}$ は完全であり, {a} より, ${_latex(image)}$.",
                  f"{b} より, ${membership}$ であるから, 完全性より, ${chain}$.")
        _require((lines[pos], lines[last]) == before)
        after = (f"{a} より, {label} の完全列 ${sequence}$ の $H$ を ${beta}$ に適用でき, "
                 f"{b} より, ${membership}$ であるから, 完全性より, ${chain}$.")
        _require(_citation_labels(after) == _citation_labels(" ".join(before))
                 and "\n" not in after and "\r" not in after)
        projection = ProjectionRows(lines)
        projection.replace(pos, last + 1, [after], [(pos, last)])
        updated = dict(owners)
        output = projection.synchronize(lines, updated)
        actual = group_emission_owners(updated, output)
        expected = {p if p < pos else p - 2: group for p, group in groups.items()
                    if p not in (pos, last)}
        expected[pos] = (after, keys)
        _require(set(updated) == set(owners) and actual == expected
                 and output == [*lines[:pos], after, *lines[last + 1:]]
                 and _checked_section_headings(output, model, updated, reps, raw_parents, roots))
        return output, updated, (ExactnessConclusionEdit((pos, last), keys, before, after),)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return unchanged
