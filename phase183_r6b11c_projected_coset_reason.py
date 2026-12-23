"""Expose the typed coset premise in an already owned bracket row."""
from __future__ import annotations

from typing import NamedTuple

from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_double import (
    DefinedBracket, ProjectedBracketCoset, ProjectedBracketSingleton, Toda11CosetSchema,
)
from phase182_lemma52_hopf import Toda21CompositionSchema
from phase183_r6b1_exactness_narrative import _checked_section_headings, _citation_labels
from phase183_r6b2_direct_consequence_narrative import _expr, _latex
from phase183_r6b4_indeterminacy_narrative import _bound_zero
from phase183_r6b11a_representative_conclusion_reason import _ADD_BODY, _source_body_label
from toda_rules import TodaLemma52BracketCompositionMembershipStatement


_COSET_BODY = (
    r"$[E^{n+1}W,Z]$ がアーベル群, 特に $n>0$ の場合," "\n"
    r"$\{\alpha,E^n\beta,E^n\gamma\}_n$ は $[E^{n+1}W,Z]$ の中で次の部分群の剰余類である." "\n"
    r"$[E^{n+1}X,Z]\circ E^{n+1}\gamma+\alpha\circ E^n([EW,Y])$."
)


class ProjectedCosetReasonEdit(NamedTuple):
    position: int
    keys: tuple[int, ...]
    before: str
    after: str


def _require(condition):
    if not condition:
        raise ValueError("projected coset reason not verified")


def project_owned_projected_coset_reason(lines, model, owners):
    """Express the already-replayed coset conclusion without new proof steps."""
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

        def claim(key):
            return model.steps[key].conclusion

        def owned(key):
            _require(key in owners)
            pos = owners[key][0]
            _require(key in groups[pos][1] and lines[pos] == groups[pos][0])
            return pos

        def replay(*keys):
            return all(replayable_inference(claim(k), model.steps[k]) for k in keys)

        key, = [k for k in owners if type(claim(k)) is ProjectedBracketCoset]
        pos = owned(key)
        text, keys = groups[pos]
        coset = claim(key)
        _require(keys == (key,) and key not in roots and key not in model.hypothesis_indices
                 and type(owners[key]) is tuple and len(owners[key]) == 2
                 and len(parents[key]) == 4)
        given, = [k for k in parents[key] if type(claim(k)) is Toda11CosetSchema]
        additive, = [k for k in parents[key] if type(claim(k)) is Toda21CompositionSchema]
        defined, = [k for k in parents[key] if type(claim(k)) is DefinedBracket]
        member, = [k for k in parents[key]
                   if type(claim(k)) is TodaLemma52BracketCompositionMembershipStatement]
        membership = claim(member)
        _require(coset.membership == membership and claim(defined).bracket == membership.bracket
                 and membership.bracket_sign == -1 and membership.bracket_suspension_exponent == 0
                 and membership.bracket.index == 1 and parents[defined] == (member,)
                 and owned(member) < owned(defined) < pos and replay(key, defined, member))
        a = _source_body_label(model, additive, Toda21CompositionSchema(), "(2.1)", _ADD_BODY)
        c = _source_body_label(model, given, Toda11CosetSchema(), "LABEL lem:double-coset", _COSET_BODY)
        _require(model.steps[key].inference_rule.name == "Toda Lemma 1.1: signed postcomposed bracket coset"
                 and model.steps[key].inference_rule.description ==
                 "At n=1 take X=W=S^i,Y=S^3,Z=S^4; apply the negative sign and the homomorphism given by postcomposition with eta3. The subgroups are invariant under negation.")

        # Require the downstream singleton and both checked zero images.
        singleton, = [k for k in owners if type(claim(k)) is ProjectedBracketSingleton
                      and key in parents[k]]
        _require(claim(singleton).membership == membership
                 and claim(singleton).ambient == coset.ambient
                 and len(parents[singleton]) == 3)
        first, = [k for k in parents[singleton] if _bound_zero(
            claim(k), coset.first_binding, coset.first_image)]
        second, = [k for k in parents[singleton] if _bound_zero(
            claim(k), coset.second_binding, coset.second_image)]
        _require(first != second and set(parents[singleton]) == {key, first, second}
                 and pos < owned(first) < owned(second) == owned(singleton)
                 and replay(first, second, singleton))
        start = max(p for p in range(pos) if lines[p].startswith("### ("))
        end = next((p for p in range(pos + 1, len(lines)) if
                    lines[p].startswith("### (") or lines[p] == "□"), len(lines))
        _require(start < owned(member) < owned(singleton) < end)
        bracket = _expr(membership.bracket)
        _require(bracket and lines[owned(member)].startswith(f"$B={bracket}$ とおくと, "))
        formula = _latex(coset)
        outer = r"\operatorname{Ind}\left("
        _require(formula and formula.startswith(outer) and formula.count(bracket) == 1)
        aliased = formula.replace(bracket, "B")
        subject, subgroup = aliased[len(outer):].split(r"\right)=", 1)
        _require(subject == _expr(membership.outer_left) + r"\circ\left(-B\right)"
                 and subgroup.startswith(r"\{") and subgroup.endswith(r"\}")
                 and f"${_latex(membership).replace(bracket, 'B')}$" in lines[owned(member)])
        before = f"{a}, {c}を用いて, ${aliased}$."
        _require(text == before)
        after = f"{a}, {c}より, ${subject}$ は部分群 ${subgroup}$ の剰余類である."
        _require(_citation_labels(after) == _citation_labels(before) and "\n" not in after)
        output, updated = list(lines), dict(owners)
        output[pos] = after
        updated[key] = (pos, after)
        checked = group_emission_owners(updated, output)
        _require(set(updated) == set(owners) and set(checked) == set(groups)
                 and all(checked[p][1] == groups[p][1] for p in groups)
                 and _checked_section_headings(output, model, updated, reps, raw_parents, roots))
        return output, updated, (ProjectedCosetReasonEdit(pos, keys, before, after),)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return unchanged
