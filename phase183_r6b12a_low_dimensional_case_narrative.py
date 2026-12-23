"""Connect the checked low-dimensional vanishing and representative arguments."""
from __future__ import annotations

from typing import NamedTuple

from expression import Composition, HomotopyElement, Suspension, Zero
from homotopy_groups import FreeCyclicGroup, TodaPrimaryGroup
from phase165_r12_r15_toda51 import Toda51BelowDiagonalZeroStatement
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import ProjectionRows, group_emission_owners
from phase182_lemma52_double import CaseClaim, DefinedBracket, IndexCase, Toda12ZeroEntrySchema
from phase183_r6b1_exactness_narrative import _checked_rows, _checked_section_headings, _citation_labels
from phase183_r6b2_direct_consequence_narrative import _equal_relation, _expr, _latex, _zero_relation
from phase183_r6b3_case_representative_narrative import (
    _condition, _given_label, _hypotheses, _replayed, _same_case,
)
from toda_rules import TodaBracketMembershipStatement, TodaLemma52BracketCompositionMembershipStatement


_DIAGONAL_BODIES = (
    r"$\pi_{n}^{n} = \mathbb{Z}\{\iota_{n}\}\quad(n\ge 1)$.",
    r"$\pi_i^n=0\quad(i<n)$.",
)
_ZERO_ENTRY_BODY = (
    r"$\alpha,\beta,\gamma$ のいずれかが $0$ ならば," "\n"
    r"$0\in\{\alpha,E^n\beta,E^n\gamma\}_n$."
)


class LowDimensionalCaseEdit(NamedTuple):
    positions: tuple[int, ...]
    keys: tuple[int, ...]
    before: tuple[str, ...]
    after: str


def _require(condition):
    if not condition:
        raise ValueError("low-dimensional case not verified")


def _checked_source(model, keys, locator, bodies):
    labels = tuple(_given_label(model, k) for k in keys)
    numbers = tuple(model.step_citation_numbers[k] for k in keys)
    _require(labels[0] and len(set(labels)) == 1 and len(numbers[0]) == 1
             and all(n == numbers[0] for n in numbers))
    citation, = [c for c in model.citations if c.number == numbers[0][0]]
    _require(citation.reference.locator == locator and set(keys) <= set(citation.step_indices)
             and tuple(citation.statement_bodies) == bodies)
    return labels[0]


def _select(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (3, 3), model, scope, protected)
    if keys is None or set(keys) & protected:
        return None
    try:
        a, b, c, d, e, f = keys
        def claim(k):
            return model.steps[k].conclusion

        diagonal, low, suspended, zero_member, zero_rep, rep = map(claim, keys)
        _require(_same_case(low, suspended, zero_member, zero_rep, rep, case=IndexCase.LOW_DIMENSION)
                 and _equal_relation(diagonal) and diagonal.lhs == TodaPrimaryGroup(3, 3)
                 and type(diagonal.rhs) is FreeCyclicGroup
                 and type(diagonal.rhs.generator) is HomotopyElement
                 and diagonal.rhs.generator.generator is not None
                 and (diagonal.rhs.generator.generator.family, diagonal.rhs.generator.generator.index) == ("ι", 3)
                 and _zero_relation(low.statement) and _zero_relation(suspended.statement)
                 and suspended.statement.lhs == Suspension(low.statement.lhs)
                 and len(parents[a]) == 1 and len(parents[b]) == 4 and a in parents[b]
                 and parents[c] == (b,))
        below, = [k for k in parents[b] if type(claim(k)) is Toda51BelowDiagonalZeroStatement]
        _require(claim(below).locator == "(5.1)"
                 and _hypotheses(model, [k for k in parents[b] if k not in (a, below)],
                                 low, low.statement.lhs))
        label = _checked_source(model, (parents[a][0], below), "(5.1)", _DIAGONAL_BODIES)
        _require(type(zero_member.statement) is TodaBracketMembershipStatement
                 and type(zero_member.statement.element) is Zero
                 and _zero_relation(zero_rep.statement) and type(zero_rep.statement.lhs) is Composition
                 and zero_rep.statement.lhs.left == suspended.statement.lhs
                 and type(rep.statement) is TodaBracketMembershipStatement
                 and rep.statement.element == zero_rep.statement.lhs
                 and rep.statement.bracket == zero_member.statement.bracket
                 and rep.statement.bracket.second == suspended.statement.lhs
                 and parents[e] == (c,) and len(parents[f]) == 2 and set(parents[f]) == {d, e}
                 and len(parents[d]) == 3 and c in parents[d])
        definition, = [k for k in parents[d] if type(claim(k)) is DefinedBracket]
        source, = [k for k in parents[d] if type(claim(k)) is Toda12ZeroEntrySchema]
        bracket, element = rep.statement.bracket, rep.statement.element
        _require(claim(definition).bracket == bracket and claim(source).zero_entry_contains_zero
                 and len(parents[definition]) == 1)
        label_zero = _checked_source(model, (source,), "Proposition 1.2", (_ZERO_ENTRY_BODY,))
        seed, = parents[definition]
        membership = claim(seed)
        _require(type(membership) is TodaLemma52BracketCompositionMembershipStatement
                 and membership.bracket == bracket and membership.bracket_sign == -1
                 and membership.bracket_suspension_exponent == 0)
        join, = [k for k in owners if type(claim(k)) is TodaBracketMembershipStatement
                 and claim(k) == rep.statement and len(parents[k]) == 2 and f in parents[k]]
        positive, = [k for k in parents[join] if k != f]
        _require(_same_case(claim(positive), case=IndexCase.POSITIVE_STEM)
                 and claim(positive).index == rep.index and claim(positive).statement == rep.statement
                 and definition in parents[positive]
                 and all(k in owners for k in (seed, definition, positive, join)))
        pos, last = positions
        seed_pos, positive_pos, join_pos = (owners[k][0] for k in (seed, positive, join))
        _require(seed_pos < positive_pos < pos < last < join_pos
                 and groups[positive_pos][1] == (definition, positive)
                 and owners[definition][0] == positive_pos
                 and _replayed(model, *keys, seed, definition, positive, join))
        bmath, xmath = _expr(bracket), _expr(element)
        _require(bmath and xmath)
        bdecl = "$B=" + bmath + "$ とおくと, "
        xdecl = "$x=" + xmath + "$ とおくと, "
        _require(lines[seed_pos].startswith(bdecl) and xdecl in lines[positive_pos]
                 and sum(row.count(bdecl) for row in lines) == sum(row.count(xdecl) for row in lines) == 1)
        # The declarations, both case arguments and their exhaustive join must be
        # in the same conclusion section.
        _require(not any(row.startswith("### ") for row in lines[seed_pos:join_pos+1]))
        from toda_proof_narrative_renderer import render_toda_primary_group_latex
        from toda_human_readable_renderer import _render_scalar_latex

        group_math = _latex(diagonal)
        below_group = render_toda_primary_group_latex(TodaPrimaryGroup(low.index, 3))
        index = _render_scalar_latex(low.index)
        alpha, image = _latex(low.statement), _latex(suspended.statement)
        _require(all((group_math, below_group, index, alpha, image)))
        first = (f"{label}より, ${index}<3$ のとき ${below_group}=0$ であり, ${group_math}$ であるから, "
                 f"仮定より, ${_condition(low)}$ のとき, ${alpha}$ となり, ${image}$.")
        second = (f"{label_zero}を用いて, ${_condition(rep)}$ のとき, "
                  r"$0\in B$ であり, $x = 0$ であるから, $x\in B$.")
        before = (first, second)
        _require(tuple(lines[p] for p in positions) == before)
        after = (first[:-1] + f" であるから, $x = 0$ であり, {label_zero}より, "
                 r"$0\in B$ が成り立つので, $x\in B$.")
        _require(_citation_labels(after) == _citation_labels(" ".join(before))
                 and "\n" not in after and "\r" not in after)
        return LowDimensionalCaseEdit(positions, keys, before, after)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return None


def project_owned_low_dimensional_case_narrative(lines, model, owners):
    """Merge only one verified complete low-dimensional case; preserve all owners."""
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
        begin, end = lines.index("証明"), lines.index("□")
        _require(begin < end and all(begin < p < end for p in groups))
        protected = set(roots) | set(model.hypothesis_indices)
        edits = [edit for p in sorted(groups) if p + 2 < end
                 if (edit := _select(lines, model, owners, groups, (p, p+2),
                                     scope, parents, protected)) is not None]
        _require(len(edits) == 1)
        edit, = edits
        pos, last = edit.positions
        projection = ProjectionRows(lines)
        projection.replace(pos, last+1, [edit.after], [edit.positions])
        updated = dict(owners)
        output = projection.synchronize(lines, updated)
        actual = group_emission_owners(updated, output)
        expected = {p if p < pos else p-2: group for p, group in groups.items()
                    if p not in edit.positions}
        expected[pos] = (edit.after, edit.keys)
        _require(set(updated) == set(owners) and actual == expected
                 and output == [*lines[:pos], edit.after, *lines[last+1:]]
                 and _checked_section_headings(output, model, updated, reps, raw_parents, roots))
        return output, updated, (edit,)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return unchanged
