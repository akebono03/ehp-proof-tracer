"""Make the verified singleton and case reasons explicit in the final owned row."""
from __future__ import annotations

from typing import NamedTuple

from expression import Composition, Multiple, ScalarSymbol, Suspension, Zero
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_double import (
    CaseClaim, IndexCase, ProjectedBracketCoset, ProjectedBracketSingleton,
    Toda37RepresentativeSchema, UniversalGroupClaim,
)
from phase182_lemma52_hopf import Toda21CompositionSchema
from phase183_r6b1_exactness_narrative import _checked_section_headings, _citation_labels
from phase183_r6b2_direct_consequence_narrative import _expr, _latex
from phase183_r6b3_case_representative_narrative import _condition, _given_label
from phase183_r6b10a_bracket_alias import _math_parts
from phase183_r6b10b_representative_alias import (
    RepresentativeAliasEdit, _is_case, _is_equal, _is_zero,
)
from toda_rules import (
    TodaBracketMembershipStatement, TodaLemma52BracketCompositionMembershipStatement,
    TodaLemma52BracketRepresentativeStatement,
)


class RepresentativeConclusionReasonEdit(NamedTuple):
    position: int
    keys: tuple[int, ...]
    before: str
    after: str


def _require(condition):
    if not condition:
        raise ValueError("representative conclusion reason not verified")


def _source_body_label(model, key, schema, locator, expected_body):
    """Check an actual given schema and the cited, displayed source body."""
    _require(model.steps[key].conclusion == schema
             and type(model.steps[key].conclusion) is type(schema))
    label = _given_label(model, key)
    numbers = model.step_citation_numbers[key]
    _require(label and len(numbers) == 1)
    citation, = [c for c in model.citations if c.number == numbers[0] and key in c.step_indices]
    _require(citation.reference.locator == locator
             and tuple(citation.statement_bodies) == (expected_body,))
    return label


_ADD_BODY = (
    '合成が定義されるとき,\n'
    r'$\alpha\circ(\beta_1\pm\beta_2)=\alpha\circ\beta_1\pm\alpha\circ\beta_2$.' '\n'
    r'$(\alpha_1\pm\alpha_2)\circ E\beta=\alpha_1\circ E\beta\pm\alpha_2\circ E\beta$.'
)
_COR_BODY = (
    r'$r$ を整数, $\beta\in\pi_{m+k}(S^m)$, $k>0$, $r\beta=0$ とする.' '\n'
    r'$r\equiv2\pmod{4}$ のとき,' '\n'
    r'$E\beta\circ\eta_{m+k+1}\in\{r\iota_{m+1},E\beta,r\iota_{m+k+1}\}_1$.' '\n'
    r'ここで $\eta_{m+k+1}$ は $\pi_{m+k+2}(S^{m+k+1})\cong\mathbb{Z}/2$ の生成元である.'
)


def project_owned_representative_conclusion_reason(lines, model, owners, alias_edits):
    """After the verified B10B alias, enrich just the owned sign-chain row.

    Require the actual complete representative alias edits, the typed
    membership/singleton/equality edges, both zero cases and their cited
    sources. Never change the proof, a row position, or an owner key.
    """
    unchanged = (lines, owners, ())
    try:
        if model.root_index is not None or not isinstance(owners, dict) or not owners or not alias_edits:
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
        begin, end = lines.index("証明"), lines.index("□")
        groups = group_emission_owners(owners, lines)
        _require(begin < end and all(begin < p < end for p in groups)
                 and all(type(e) is RepresentativeAliasEdit and e.position in groups
                         and groups[e.position] == (e.after, e.keys)
                         and lines[e.position] == e.after for e in alias_edits)
                 and len({e.position for e in alias_edits}) == len(alias_edits))

        def claim(k):
            return model.steps[k].conclusion

        def owned(k):
            _require(k in owners)
            pos = owners[k][0]
            text, keys = groups[pos]
            _require(k in keys and lines[pos] == text)
            return pos

        def prior(k, position):
            return owned(k) < position

        def replay(*keys):
            return all(replayable_inference(claim(k), model.steps[k]) for k in keys)

        # Locate by ownership and typed conclusion, not route, ordinal or row number.
        candidates = [e for e in alias_edits if len(e.keys) == 5 and e.keys[-1] in roots]
        _require(len(candidates) == 1)
        edit = candidates[0]
        identified, zero_key, sign_key, lift, root = edit.keys
        pos = edit.position
        first, zero, negative, substitution, result = (claim(k) for k in edit.keys)
        _require(type(zero.lhs) is Multiple and zero.lhs.coefficient == 2)
        rep = zero.lhs.expression
        _require(type(rep) is Composition and type(rep.left) is Suspension
                 and _is_zero(zero, Multiple(2, rep))
                 and type(first.rhs) is Composition)
        outer = first.rhs.left
        signed, unsigned = Composition(outer, Multiple(-1, rep)), Composition(outer, rep)
        _require(_is_equal(first, result.lhs, signed)
                 and _is_equal(negative, Multiple(-1, rep), rep)
                 and _is_equal(substitution, signed, unsigned)
                 and _is_equal(result, first.lhs, unsigned)
                 and parents[sign_key] == (zero_key,) and parents[lift] == (sign_key,)
                 and len(parents[root]) == 2 and set(parents[root]) == {identified, lift})

        # First equality follows from two memberships in one actual singleton.
        pred = parents[identified]
        _require(len(pred) == 3)
        seed, = [k for k in pred if type(claim(k)) is TodaLemma52BracketCompositionMembershipStatement]
        projected, = [k for k in pred if type(claim(k)) is TodaLemma52BracketRepresentativeStatement]
        singleton, = [k for k in pred if type(claim(k)) is ProjectedBracketSingleton]
        member, representative, single = claim(seed), claim(projected), claim(singleton)
        _require(member.element == first.lhs and member.outer_left == outer
                 and member.bracket_sign == -1 and member.bracket_suspension_exponent == 0
                 and representative.membership == member and representative.representative == signed
                 and single.membership == member and all(prior(k, pos) for k in pred))
        join, = [k for k in parents[projected] if type(claim(k)) is TodaBracketMembershipStatement]
        _require(len(parents[projected]) == 2 and set(parents[projected]) == {seed, join}
                 and claim(join).element == rep and claim(join).bracket == member.bracket
                 and owned(join) == owned(projected))
        _require(len(parents[singleton]) == 3)
        coset_key, = [k for k in parents[singleton] if type(claim(k)) is ProjectedBracketCoset]
        coset = claim(coset_key)
        zeros = [k for k in parents[singleton] if type(claim(k)) is UniversalGroupClaim]
        _require(coset.membership == member and coset.ambient == single.ambient
                 and len(zeros) == 2 and all(prior(k, pos) for k in (coset_key, *zeros))
                 and len([k for k in zeros if claim(k).binding == coset.first_binding
                          and _is_zero(claim(k).relation, coset.first_image)]) == 1
                 and len([k for k in zeros if claim(k).binding == coset.second_binding
                          and _is_zero(claim(k).relation, coset.second_image)]) == 1)

        # The two cases have the same conclusion, with their actual separate reasons.
        branches = parents[zero_key]
        _require(len(branches) == 2 and all(type(claim(k)) is CaseClaim for k in branches))
        pos_key, = [k for k in branches if claim(k).case is IndexCase.POSITIVE_STEM]
        low_key, = [k for k in branches if claim(k).case is IndexCase.LOW_DIMENSION]
        pos_claim, low_claim = claim(pos_key), claim(low_key)
        index = pos_claim.index
        _require(type(index) is ScalarSymbol and index == low_claim.index
                 and pos_claim.statement == low_claim.statement == zero
                 and len(parents[pos_key]) == 3 and len(parents[low_key]) == 1)
        cor, = [k for k in parents[pos_key] if type(claim(k)) is Toda37RepresentativeSchema]
        add, = [k for k in parents[pos_key] if type(claim(k)) is Toda21CompositionSchema]
        positive, = [k for k in parents[pos_key] if _is_case(claim(k), index, IndexCase.POSITIVE_STEM)]
        low_zero, = parents[low_key]
        _require(_is_case(claim(low_zero), index, IndexCase.LOW_DIMENSION)
                 and _is_zero(claim(low_zero).statement, rep)
                 and claim(positive).statement == claim(join)
                 and positive in parents[join]
                 and cor in parents[positive]
                 and prior(positive, pos) and prior(low_zero, pos))
        low_member, = [k for k in parents[join] if _is_case(claim(k), index, IndexCase.LOW_DIMENSION)]
        _require(len(parents[join]) == 2 and claim(low_member).statement == claim(join)
                 and low_zero in parents[low_member] and owned(low_member) == owned(low_zero))
        cor_label = _source_body_label(model, cor, Toda37RepresentativeSchema(), "Corollary 3.7", _COR_BODY)
        add_label = _source_body_label(model, add, Toda21CompositionSchema(), "(2.1)", _ADD_BODY)
        _require(replay(*edit.keys, *pred, join, coset_key, *zeros, *branches,
                        positive, low_zero, low_member))

        # Alias definition, witness memberships and singleton must still be visible.
        bracket = _expr(member.bracket)
        rep_text = _expr(rep)
        outer_text = _expr(outer)
        left_text = _expr(first.lhs)
        unsigned_text = _expr(unsigned)
        eta_text = _expr(rep.right)
        middle_text = _expr(Composition(rep.left, Multiple(2, rep.right)))
        _require(all(isinstance(v, str) and v for v in
                     (bracket, rep_text, outer_text, left_text, unsigned_text, eta_text, middle_text)))
        declaration, = [e for e in alias_edits if e.defines_alias]
        _require(positive in declaration.keys and declaration.position == owned(positive)
                 and f"$x={rep_text}$ とおくと, " in declaration.after
                 and sum(row.count(f"$x={rep_text}$ とおくと, ") for row in lines) == 1
                 and lines[owned(seed)].startswith(f"$B={bracket}$ とおくと, "))
        signed_text = outer_text + r" \circ \left(-x\right)"
        member_math = _latex(member)
        projected_math = _latex(representative)
        single_math = _latex(single)
        _require(all(isinstance(v, str) and v for v in (member_math, projected_math, single_math)))
        projected_full = _expr(signed)
        _require(projected_math.startswith(projected_full + r"\in "))
        _require(member_math.replace(bracket, "B") in _math_parts(lines[owned(seed)])[1::2]
                 and signed_text + projected_math[len(projected_full):].replace(bracket, "B")
                 in _math_parts(lines[owned(projected)])[1::2]
                 and single_math.replace(bracket, "B") in _math_parts(lines[owned(singleton)])[1::2]
                 and "x = 0" in _math_parts(lines[owned(low_zero)])[1::2])
        section = roots.index(root) + 1
        start = lines.index(f"### ({section}) の証明")
        stop = lines.index(f"### ({section+1}) の証明") if section < len(roots) else end
        _require(start < owned(seed) < declaration.position < owned(low_zero) < owned(projected)
                 < owned(coset_key) < owned(singleton) < pos < stop
                 and not set(edit.keys).intersection(model.hypothesis_indices)
                 and set(edit.keys).intersection(roots) == {root})

        # The terminal math chain and the two cited labels remain intact.
        chain = left_text + " = " + signed_text + " = " + unsigned_text
        before = lines[pos]
        tags = _citation_labels(add_label + cor_label)
        _require(_citation_labels(before) == tags
                 and tuple(_math_parts(before)[1::2]) == ("2x = 0", "-x = x", chain)
                 and before.endswith("."))
        after = (
            f"${left_text}$ と ${signed_text}$ はともにこの一元集合に属するから等しく, "
            f"${_condition(pos_claim)}$ のときは {cor_label}より ${eta_text}$ の位数は 2 であり, "
            f"{add_label}より, $2x = {middle_text} = 0$ となり, "
            f"${_condition(low_claim)}$ のときは既に示した $x = 0$ より, $2x = 0$ であるから, "
            f"いずれの場合も $-x = x$ となり, ${chain}$."
        )
        _require(_citation_labels(after) == tags and "\n" not in after and "\r" not in after)
        output, updated = list(lines), dict(owners)
        output[pos] = after
        replacement = MergedEmissionOwner(pos, after, edit.keys)
        for k in edit.keys:
            updated[k] = replacement
        checked = group_emission_owners(updated, output)
        _require(set(updated) == set(owners) and set(checked) == set(groups)
                 and all(checked[p][1] == groups[p][1] for p in groups)
                 and _checked_section_headings(output, model, updated, reps, raw_parents, roots))
        return output, updated, (RepresentativeConclusionReasonEdit(pos, edit.keys, before, after),)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return unchanged
