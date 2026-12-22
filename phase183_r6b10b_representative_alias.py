"""Introduce a display-only representative alias across checked proof sections."""
from __future__ import annotations

import re
from typing import NamedTuple

from expression import Composition, Multiple, ScalarSymbol, Suspension, Zero
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_double import CaseClaim, DefinedBracket, IndexCase
from phase183_r6b1_exactness_narrative import _checked_section_headings, _citation_labels
from phase183_r6b2_direct_consequence_narrative import _equal_relation, _expr, _latex, _zero_relation
from phase183_r6b3_case_representative_narrative import _condition
from phase183_r6b10a_bracket_alias import _math_parts
from toda_rules import (TodaBracketMembershipStatement,
                        TodaLemma52BracketCompositionMembershipStatement,
                        TodaLemma52BracketRepresentativeStatement)


class RepresentativeAliasEdit(NamedTuple):
    position: int
    keys: tuple[int, ...]
    before: str
    after: str
    occurrences: int
    defines_alias: bool


def _require(condition):
    if not condition:
        raise ValueError("representative alias not verified")


def _is_equal(claim, left, right):
    return _equal_relation(claim) and claim.lhs == left and claim.rhs == right


def _is_zero(claim, left):
    return _zero_relation(claim) and claim.lhs == left


def _is_case(claim, index, case):
    return type(claim) is CaseClaim and claim.index == index and claim.case is case


def _checked_math_row(row, old, new):
    parts = _math_parts(row)
    _require(tuple(parts[1::2]) == tuple(old) and len(old) == len(new))
    parts[1::2] = new
    replacement = "$".join(parts)
    # All prose and all math spans not selected by this typed plan are unchanged.
    inverse = _math_parts(replacement)
    _require(tuple(inverse[1::2]) == tuple(new))
    inverse[1::2] = old
    _require("$".join(inverse) == row)
    return replacement


def project_owned_representative_alias(lines, model, owners):
    """Apply only when the positive/low cases, signed representative, final
    equality and subsequent fourfold zero chain have the checked ownership and
    dependency structure. The displayed conclusion itself stays expanded.

    The symbol x is defined at the first representative use and remains in
    scope through the immediately following conclusion's proof. No proof
    object, source or owner key changes. Unverified input is returned intact.
    """
    unchanged = (lines, owners, ())
    try:
        if model.root_index is not None or not isinstance(owners, dict) or not owners:
            return unchanged
        reps = project_step_representatives(model, preserve_recorded_indices=False)
        context = narrative_graph_context(model, representatives=reps)
        if context is None:
            return unchanged
        scope, raw_parents, _, _ = context
        roots = tuple(model.root_indices)
        parents = tuple(tuple(reps[p] for p in ps) for ps in raw_parents)
        _require(roots and len(set(roots)) == len(roots) and set(roots) <= set(owners)
                 and all(k in scope and reps[k] == k for k in owners)
                 and _checked_section_headings(lines, model, owners, reps, raw_parents, roots)
                 and lines.count("証明") == lines.count("□") == 1)
        begin, end = lines.index("証明"), lines.index("□")
        groups = group_emission_owners(owners, lines)
        _require(begin < end and all(begin < p < end for p in groups))
        # Do not shadow an existing variable in the source or proof math.
        _require(not any(re.search(r"(?<![A-Za-z\\])x(?![A-Za-z])", part)
                         for row in lines for part in _math_parts(row)[1::2]))

        def claim(k):
            return model.steps[k].conclusion

        def owned_group(k):
            _require(k in owners)
            pos = owners[k][0]
            text, keys = groups[pos]
            _require(text == lines[pos] and k in keys)
            return pos, tuple(keys)

        def replay(*keys):
            return all(replayable_inference(claim(k), model.steps[k]) for k in keys)

        # Find the actual case join. There must be one typed member with exactly
        # two exhaustive case parents proving that very same membership.
        joins = []
        for k in owners:
            member = claim(k)
            if type(member) is not TodaBracketMembershipStatement or len(parents[k]) != 2:
                continue
            a, b = parents[k]
            ca, cb = claim(a), claim(b)
            if (type(ca) is CaseClaim and type(cb) is CaseClaim and
                    type(ca.index) is ScalarSymbol and ca.index == cb.index and
                    ca.statement == cb.statement == member and
                    {ca.case, cb.case} == {IndexCase.POSITIVE_STEM, IndexCase.LOW_DIMENSION}):
                joins.append((k, a if ca.case is IndexCase.POSITIVE_STEM else b,
                              b if ca.case is IndexCase.POSITIVE_STEM else a))
        _require(len(joins) == 1)
        join, positive, low = joins[0]
        member = claim(join)
        rep = member.element
        bracket = member.bracket
        index = claim(positive).index
        _require(type(rep) is Composition and type(rep.left) is Suspension and rep.left == bracket.second)
        xmath, bmath = _expr(rep), _expr(bracket)
        _require(isinstance(xmath, str) and xmath and isinstance(bmath, str) and bmath)

        p1, g1 = owned_group(positive)
        _require(len(g1) == 2 and g1[-1] == positive and type(claim(g1[0])) is DefinedBracket
                 and claim(g1[0]).bracket == bracket and g1[0] in parents[positive])
        definition = g1[0]
        _require(len(parents[definition]) == 1)
        seed, = parents[definition]
        membership = claim(seed)
        _require(type(membership) is TodaLemma52BracketCompositionMembershipStatement and
                 membership.bracket == bracket and membership.bracket_sign == -1 and
                 membership.bracket_suspension_exponent == 0)
        seed_pos, _ = owned_group(seed)
        b_declaration = "$B=" + bmath + "$ とおくと, "
        _require(seed_pos < p1 and lines[seed_pos].startswith(b_declaration)
                 and sum(row.count(b_declaration) for row in lines) == 1)

        p2, g2 = owned_group(low)
        _require(len(g2) == 3 and g2[-1] == low)
        low_member, low_zero, _ = g2
        zmember, zrep = claim(low_member), claim(low_zero)
        _require(_is_case(zmember, index, IndexCase.LOW_DIMENSION) and
                 _is_case(zrep, index, IndexCase.LOW_DIMENSION) and
                 type(zmember.statement) is TodaBracketMembershipStatement and
                 isinstance(zmember.statement.element, Zero) and zmember.statement.bracket == bracket and
                 _is_zero(zrep.statement, rep) and set(parents[low]) == {low_member, low_zero})

        p3, g3 = owned_group(join)
        _require(len(g3) == 2 and g3[0] == join)
        projected_key = g3[1]
        projected = claim(projected_key)
        outer = membership.outer_left
        minus = Multiple(-1, rep)
        double = Multiple(2, rep)
        signed = Composition(outer, minus)
        unsigned = Composition(outer, rep)
        _require(type(projected) is TodaLemma52BracketRepresentativeStatement and
                 projected.membership == membership and projected.representative == signed and
                 set(parents[projected_key]) == {seed, join})

        # Recover the complete owned sign chain. The root is not abbreviated:
        # its last displayed expression is explicitly preserved in the output.
        matches = [i for i in roots if _is_equal(claim(i), membership.element, unsigned)]
        _require(len(matches) == 1)
        root = matches[0]
        p4, g4 = owned_group(root)
        _require(len(g4) == 5 and g4[-1] == root)
        identified, zero_key, sign_key, lift, _ = g4
        _require(_is_equal(claim(identified), membership.element, signed) and
                 _is_zero(claim(zero_key), double) and
                 _is_equal(claim(sign_key), minus, rep) and
                 _is_equal(claim(lift), signed, unsigned) and
                 parents[sign_key] == (zero_key,) and parents[lift] == (sign_key,) and
                 set(parents[root]) == {identified, lift} and
                 {seed, projected_key} <= set(parents[identified]))
        branches = parents[zero_key]
        _require(len(branches) == 2 and
                 {claim(k).case for k in branches if type(claim(k)) is CaseClaim} ==
                 {IndexCase.POSITIVE_STEM, IndexCase.LOW_DIMENSION} and
                 all(type(claim(k)) is CaseClaim and claim(k).index == index
                     and _is_zero(claim(k).statement, double) for k in branches))

        # Follow the actual representative zero and root into the next proof.
        postdouble = Composition(outer, double)
        post_matches = [k for k in owners if _is_zero(claim(k), postdouble)
                        and parents[k] == (zero_key,)]
        _require(len(post_matches) == 1)
        post = post_matches[0]
        p5, g5 = owned_group(post)
        _require(len(g5) == 5 and g5[0] == post and
                 type(membership.element) is Multiple and membership.element.coefficient == 2)
        _, bilinear, subzero, twice, four = g5
        _require(_is_equal(claim(bilinear), Multiple(2, unsigned), postdouble) and
                 _is_zero(claim(subzero), Multiple(2, unsigned)) and
                 _is_zero(claim(twice), Multiple(2, membership.element)) and
                 _is_zero(claim(four), Multiple(4, membership.element.expression)) and
                 root in parents[bilinear] and set(parents[subzero]) == {post, bilinear} and
                 subzero in parents[twice] and twice in parents[four])

        positions = (p1, p2, p3, p4, p5)
        keygroups = (g1, g2, g3, g4, g5)
        selected = {k for keys in keygroups for k in keys}
        _require(seed_pos < p1 < p2 < p3 < p4 < p5 < end and
                 selected.intersection(roots) == {root} and
                 not selected.intersection(model.hypothesis_indices) and
                 replay(seed, *branches, *selected))
        section = roots.index(root) + 1
        _require(section < len(roots))
        current_heading = lines.index(f"### ({section}) の証明")
        next_heading = lines.index(f"### ({section + 1}) の証明")
        next_end = (lines.index(f"### ({section + 2}) の証明")
                    if section + 1 < len(roots) else end)
        _require(current_heading < seed_pos < p1 < p4 < next_heading < p5 < next_end)

        # Exact math inventory derived from the typed claims. In a merged
        # equality chain, intermediate expressions can be shared by two edges;
        # check the visible span, not a naive count of expression-tree nodes.
        def with_b(c):
            value = _latex(c)
            _require(isinstance(value, str))
            return value.replace(bmath, "B")
        def eq_chain(*values):
            rendered = tuple(_expr(v) for v in values)
            _require(all(isinstance(v, str) and v for v in rendered))
            return " = ".join(rendered)

        outermath = _expr(outer)
        # Replace whole checked expression renderings, including redundant
        # parentheses around a composite now represented by a single symbol.
        signed_alias = outermath + r" \circ \left(-x\right)"
        unsigned_alias = outermath + r" \circ x"
        post_alias = outermath + r" \circ \left(2x\right)"
        left_alias = _expr(membership.element)
        signed_member = with_b(projected)
        signed_math = _expr(signed)
        _require(signed_member.startswith(signed_math + r"\in "))
        old1 = (with_b(claim(definition)), _condition(claim(positive)), with_b(member))
        old2 = (_condition(claim(low)), with_b(zmember.statement), _latex(zrep.statement), with_b(member))
        old3 = (with_b(member), signed_member)
        old4 = (_latex(claim(zero_key)), _latex(claim(sign_key)),
                eq_chain(membership.element, signed, unsigned))
        old5 = (_latex(claim(zero_key)), eq_chain(claim(four).lhs, claim(twice).lhs,
                                                    claim(bilinear).lhs, postdouble, Zero()))
        new1 = (old1[0], old1[1], r"x\in B")
        new2 = (old2[0], old2[1], "x = 0", r"x\in B")
        new3 = (r"x\in B", signed_alias + signed_member[len(signed_math):])
        new4 = ("2x = 0", "-x = x",
                left_alias + " = " + signed_alias + " = " + _expr(unsigned))
        new5 = ("2x = 0", " = ".join((_expr(claim(four).lhs), _expr(claim(twice).lhs),
                                      r"2\left(" + unsigned_alias + r"\right)", post_alias, "0")))
        maths = ((old1, new1), (old2, new2), (old3, new3), (old4, new4), (old5, new5))
        _require([p for p in range(begin+1, end)
                  if any(xmath in s for s in _math_parts(lines[p])[1::2])] == list(positions))

        output, updated, edits = list(lines), dict(owners), []
        for p, keys, (old, new) in zip(positions, keygroups, maths):
            row = lines[p]
            replacement = _checked_math_row(row, old, new)
            count = sum(s.count(xmath) for s in old) - sum(s.count(xmath) for s in new)
            _require(count > 0)
            if p == p1:
                prefix = "$" + old1[0] + "$ であり, "
                _require(replacement.startswith(prefix))
                replacement = prefix + "$x=" + xmath + "$ とおくと, " + replacement[len(prefix):]
            if p == p5:
                prefix = "既に示した "
                _require(replacement.startswith(prefix))
                replacement = f"({section}) の証明で得た " + replacement[len(prefix):]
            _require(_citation_labels(row) == _citation_labels(replacement)
                     and replacement.endswith(".") and "\n" not in replacement and "\r" not in replacement)
            output[p] = replacement
            owner = MergedEmissionOwner(p, replacement, keys)
            for k in keys:
                updated[k] = owner
            edits.append(RepresentativeAliasEdit(p, keys, row, replacement, count, p == p1))
        checked = group_emission_owners(updated, output)
        _require(set(updated) == set(owners) and set(checked) == set(groups)
                 and all(checked[p][1] == groups[p][1] for p in groups)
                 and _checked_section_headings(output, model, updated, reps, raw_parents, roots)
                 and _math_parts(output[p4])[-2].endswith(" = " + _expr(unsigned)))
        return output, updated, tuple(edits)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return unchanged
