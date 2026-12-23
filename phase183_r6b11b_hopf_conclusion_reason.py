"""Make the witnessed sign and suspended hypothesis explicit in the owned Hopf conclusion."""
from __future__ import annotations

from typing import NamedTuple

from expression import Composition, IteratedSuspension, MapApplication, Multiple
from map_facts import EHP_H_MAP
from phase165_r14_r6_generic_iso import MapInjective
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_hopf import HopfValueUpToSign, Toda21CompositionSchema
from phase183_r6b1_exactness_narrative import _checked_section_headings, _citation_labels
from phase183_r6b2_direct_consequence_narrative import _expr, _latex, _negative_identity
from phase183_r6b3_case_representative_narrative import _given_label
from phase183_r6b6_hopf_narrative import _eq, _generator, _zero
from phase183_r6b11a_representative_conclusion_reason import _ADD_BODY, _source_body_label
from proof import ProofRule
from toda_rules import (TodaDeltaImageUpToSignStatement, TodaDeltaPreimageUpToSignStatement,
                        TodaProp26HopfBracketConsequenceStatement)


class HopfConclusionReasonEdit(NamedTuple):
    position: int
    keys: tuple[int, ...]
    before: str
    after: str


def _require(condition):
    if not condition:
        raise ValueError("Hopf conclusion reason not verified")


def project_owned_hopf_conclusion_reason(lines, model, owners):
    """Rewrite one complete owned sign-resolution row, preserving all proof objects."""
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
        begin, end = lines.index("証明"), lines.index("□")
        groups = group_emission_owners(owners, lines)
        _require(begin < end and all(begin < p < end for p in groups))

        def claim(k):
            return model.steps[k].conclusion

        def owned(k):
            _require(k in owners)
            pos = owners[k][0]
            text, keys = groups[pos]
            _require(k in keys and lines[pos] == text)
            return pos

        def replay(*keys):
            return all(replayable_inference(claim(k), model.steps[k]) for k in keys)

        # Identify by typed conclusion and an intact four-key owner group.
        pos, = [p for p, (_, keys) in groups.items() if len(keys) == 4
                and keys[-1] in roots and type(claim(keys[0])) is HopfValueUpToSign]
        before, keys = groups[pos]
        a, b, c, root = keys
        signed, zero, negative, result = (claim(k) for k in keys)
        value = signed.positive_value
        _require(type(value) is IteratedSuspension and value.exponent == 2
                 and _negative_identity(zero, negative)
                 and zero.lhs.expression == value
                 and _eq(result, MapApplication(EHP_H_MAP, signed.element), value)
                 and parents[c] == (b,) and len(parents[root]) == 2
                 and set(parents[root]) == {a, c}
                 and len(parents[b]) == 1
                 and set(keys).intersection(roots) == {root}
                 and not set(keys).intersection(model.hypothesis_indices)
                 and all(type(owners[k]) is MergedEmissionOwner for k in keys))
        hyp, = parents[b]
        _require(hyp in model.hypothesis_indices and model.steps[hyp].rule is ProofRule.HYPOTHESIS
                 and _zero(claim(hyp), Multiple(2, value.expression))
                 and model.steps[b].inference_rule.name == "double suspension preserves the zero multiple"
                 and model.steps[b].inference_rule.description ==
                 "E^2 is a homomorphism, so 2E^2 alpha=E^2(2alpha)=0.")

        # Signed normalization actually uses the additive equality, the signed
        # preimage, the bracket Hopf consequence, and the cited left additivity.
        pred = parents[a]
        _require(len(pred) == 4)
        h, = [k for k in pred if type(claim(k)) is TodaProp26HopfBracketConsequenceStatement]
        inv, = [k for k in pred if type(claim(k)) is TodaDeltaPreimageUpToSignStatement]
        add, = [k for k in pred if type(claim(k)) is Toda21CompositionSchema]
        eq, = set(pred) - {h, inv, add}
        hopf, inverse, equal = claim(h), claim(inv), claim(eq)
        _require(hopf.sign == -1 and hopf.bracket_element == signed.element
                 and hopf.right_factor == value
                 and type(hopf.delta_preimage_value) is Composition
                 and _eq(equal, hopf.delta_preimage_value, inverse.value)
                 and parents[eq] == (add,)
                 and model.steps[a].inference_rule.name == "normalize the signed Hopf value"
                 and model.steps[a].inference_rule.description ==
                 "Substitute the equal Delta argument and the signed identity preimage; composition with E^2 alpha is additive in the left factor by (2.1). The leading minus is absorbed in the sign.")
        label = _source_body_label(model, add, Toda21CompositionSchema(), "(2.1)", _ADD_BODY)
        _require(len(parents[inv]) == 2)
        image, = [k for k in parents[inv] if type(claim(k)) is TodaDeltaImageUpToSignStatement]
        inj, = [k for k in parents[inv] if type(claim(k)) is MapInjective]
        _require(claim(image).map == inverse.map == claim(inj).map
                 and claim(image).element == inverse.positive_preimage
                 and claim(image).positive_value == inverse.value
                 and image in parents[inj]
                 and _given_label(model, image)
                 and _generator(inverse.positive_preimage, "ι", 5)
                 and type(inverse.value) is Multiple
                 and inverse.value.coefficient == 2
                 and _generator(inverse.value.expression, "η", 2)
                 and replay(*keys, eq, h, inv, inj))
        section = roots.index(root) + 1
        start = lines.index(f"### ({section}) の証明")
        stop = lines.index(f"### ({section+1}) の証明") if section < len(roots) else end
        _require(start < owned(eq) == owned(h) < owned(image) == owned(inj) == owned(inv) < pos < stop)
        eq_math, hopf_math, inverse_math = map(_latex, (equal, hopf, inverse))
        _require(all(isinstance(v, str) and v for v in (eq_math, hopf_math, inverse_math))
                 and eq_math in lines[owned(eq)].split("$")[1::2]
                 and hopf_math in lines[owned(h)].split("$")[1::2]
                 and inverse_math in lines[owned(inv)].split("$")[1::2]
                 and _latex(claim(image)) in lines[owned(image)].split("$")[1::2])
        singleton, sign_set = inverse_math.split(r",\quad")
        _require(sign_set == r"\varepsilon\in\{1,-1\}"
                 and singleton.endswith(r"=\{\varepsilon \iota_{5}\}"))
        signed_math, zero_math, negative_math, final_math = map(_latex, (signed, zero, negative, result))
        _require(all(isinstance(v, str) and v for v in (signed_math, zero_math, negative_math, final_math)))
        old = (f"{label}を用いて, ${signed_math}$ であり, 仮定より, ${zero_math}$ であるから, "
               f"${negative_math}$ となり, 符号を解消して, ${final_math}$.")
        _require(before == old and lines[pos] == old)
        result_left, result_right = final_math.split(" = ")
        zero_left, zero_right = zero_math.split(" = ")
        _require(result_right == _expr(value) and zero_right == "0"
                 and zero_left == _expr(zero.lhs) and _expr(claim(hyp).lhs))
        suspended_hyp = r"E^{2}(" + _expr(claim(hyp).lhs) + ")"
        chain = result_left + r" = -\varepsilon " + result_right + " = " + result_right
        after = (f"仮定より, ${zero_left} = {suspended_hyp} = 0$ であるから, "
                 f"${negative_math}$ となり, 既に示した ${eq_math}$ および ${singleton}$ と "
                 f"{label}より, ${chain}$.")
        _require(_citation_labels(after) == _citation_labels(before)
                 and after.endswith(".") and "\n" not in after and "\r" not in after)
        output, updated = list(lines), dict(owners)
        output[pos] = after
        replacement = MergedEmissionOwner(pos, after, keys)
        for k in keys:
            updated[k] = replacement
        checked = group_emission_owners(updated, output)
        _require(set(updated) == set(owners) and set(checked) == set(groups)
                 and all(checked[p][1] == groups[p][1] for p in groups)
                 and _checked_section_headings(output, model, updated, reps, raw_parents, roots))
        return output, updated, (HopfConclusionReasonEdit(pos, keys, before, after),)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return unchanged
