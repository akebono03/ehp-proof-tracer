"""Combine direct checked consequences at the final owned narrative boundary."""
from __future__ import annotations

import re
from typing import NamedTuple

from expression import Composition, MapApplication, Multiple, Suspension, Zero
from homotopy_groups import (
    TodaDeltaMap, TodaHopfInvariantMap, TodaPrimaryGroup, TodaPrimaryGroupZeroStatement,
    TodaSuspensionMap,
)
from map_facts import EHP_DELTA_MAP, EHP_E_MAP, EHP_H_MAP
from map_property_rules import ImageZeroStatement
from phase165_r14_r6_generic_iso import MapInjective
from phase168_r3_27_typed_statement_projection import group_tex
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import ProjectionRows, group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_double import CaseClaim, IndexCase, UniversalGroupClaim
from phase182_lemma52_hopf import HopfValueUpToSign
from phase183_r6b1_exactness_narrative import (
    _checked_rows, _checked_section_headings, _citation_labels, _source_prefix,
    _typed_exactness_math,
)
from proof import ProofRule, Relation, RelationType
from toda_rules import (
    TodaDeltaInjectiveStatement, TodaDeltaZeroStatement, TodaHopfInvariantInjectiveStatement,
    TodaHopfInvariantZeroStatement, TodaProp42ExactnessStatement, TodaSuspensionInjectiveStatement,
    TodaSuspensionZeroStatement,
)


class ConsequenceNarrativeEdit(NamedTuple):
    family: str
    positions: tuple[int, ...]
    keys: tuple[int, ...]
    text: str


_INJECTIVE = (MapInjective, TodaDeltaInjectiveStatement,
              TodaHopfInvariantInjectiveStatement, TodaSuspensionInjectiveStatement)
_ZERO_MAP = (ImageZeroStatement, TodaDeltaZeroStatement,
             TodaHopfInvariantZeroStatement, TodaSuspensionZeroStatement)
_MAPS = {EHP_E_MAP: (TodaSuspensionMap, "E"), EHP_H_MAP: (TodaHopfInvariantMap, "H"),
         EHP_DELTA_MAP: (TodaDeltaMap, r"\Delta")}


def _replayed(model, *indices):
    return all(replayable_inference(model.steps[i].conclusion, model.steps[i]) for i in indices)


def _ancestral_citations(model, parents, index):
    pending, seen, numbers = [index], set(), set()
    while pending:
        i = pending.pop()
        if i in seen:
            continue
        seen.add(i)
        numbers.update(model.step_citation_numbers[i])
        pending.extend(parents[i])
    return {str(n) for n in numbers if type(n) is int and n > 0
            and any(c.number == n for c in model.citations)}


def _plain_or_cited(row, canonical, model, parents, index, *, require_citation=False):
    if row == canonical:
        return not require_citation
    match = re.fullmatch(r"((?:\[R\d+\], )*\[R\d+\])より, " + re.escape(canonical), row)
    return bool(match and _citation_labels(match[1]) <= _ancestral_citations(model, parents, index))


def _group_consequence(lines, model, owners, groups, positions, scope, parents, protected):
    """Exact typed zero image or injectivity followed by its direct consequence."""
    keys = _checked_rows(lines, groups, owners, positions, (1,) * len(positions),
                         model, scope, protected)
    if keys is None:
        return None
    a, b = keys[0], keys[-1]
    first, last = model.steps[a].conclusion, model.steps[b].conclusion
    hidden = tuple(p for p in parents[b] if p != a)
    if len(hidden) != 1 or len(parents[b]) != 2 or a not in parents[b]:
        return None
    ex = hidden[0]
    exact = model.steps[ex].conclusion
    if type(exact) is not TodaProp42ExactnessStatement:
        return None
    if len(keys) == 3:
        if keys[1] != ex:
            return None
    elif ex in owners:
        return None
    w = exact.window
    if any(type(g) is not TodaPrimaryGroup for g in (w.source_term, w.middle_term, w.target_term)):
        return None
    if w.first_map not in _MAPS or w.second_map not in _MAPS:
        return None
    f, fs = _MAPS[w.first_map]
    g, gs = _MAPS[w.second_map]
    source, middle, target = (group_tex(t) for t in (w.source_term, w.middle_term, w.target_term))
    if not all((source, middle, target)):
        return None
    f_map, g_map = f(w.source_term, w.middle_term), g(w.middle_term, w.target_term)
    # Permit only exact typed direct inferences with the original canonical prose.
    if (type(first) in _ZERO_MAP and first.map == f_map and
            type(last) in _INJECTIVE and last.map == g_map):
        first_math = (rf"${fs}:{source}\to {middle}$ は零写像." if type(first) is ImageZeroStatement
                      else rf"${fs}: {source}\to {middle}$ は零写像.")
        last_math = rf"${gs}: {middle}\to {target}$ は単射."
        identity = rf"\ker {gs}=\operatorname{{Im}}{fs}=0"
        old_last = (f"完全性より, ${identity}$ なので, " + last_math
                    if (w.first_map, w.second_map) == (EHP_DELTA_MAP, EHP_E_MAP)
                    else "完全性より, " + last_math)
        family = "zero_map_exactness_injectivity"
    elif (type(first) is TodaPrimaryGroupZeroStatement and first.group == w.source_term
          and type(last) in _INJECTIVE and last.map == g_map
          and (w.first_map, w.second_map) == (EHP_E_MAP, EHP_H_MAP)):
        first_math = f"${source} = 0$."
        last_math = rf"${gs}: {middle}\to {target}$ は単射."
        identity = rf"\ker {gs}=\operatorname{{Im}}{fs}=0"
        old_last = "完全性より, " + last_math
        family = "zero_group_exactness_injectivity"
    elif (type(first) in _INJECTIVE and first.map == g_map and
          type(last) in _ZERO_MAP and last.map == f_map and
          (w.first_map, w.second_map) == (EHP_H_MAP, EHP_DELTA_MAP)):
        first_math = rf"${gs}: {middle}\to {target}$ は単射."
        last_math = rf"${fs}: {source}\to {middle}$ は零写像."
        identity = rf"\operatorname{{Im}}{fs}=\ker{gs}=0"
        old_last = f"完全性より, ${identity}$ なので, " + last_math
        family = "injectivity_exactness_zero_map"
    else:
        return None
    first_row = lines[positions[0]]
    if (not _plain_or_cited(first_row, first_math, model, parents, a,
                           require_citation=type(first) is TodaPrimaryGroupZeroStatement)
            or lines[positions[-1]] != old_last
            or not _replayed(model, a, ex, b)):
        return None
    if len(keys) == 3:
        sequence = _typed_exactness_math(w, scoped=False)
        prefix = _source_prefix(model, ex)
        if sequence is None or prefix is None or lines[positions[1]] != prefix + f"${sequence}$ は完全.":
            return None
        lead = first_row[:-1] + "であり, " + lines[positions[1]][:-1] + "であるから, "
    else:
        # For a formula followed by a full stop supply the grammatical predicate.
        lead = first_row[:-1] + (" であるから, " if first_row.endswith("$.") else "であるから, ")
    return ConsequenceNarrativeEdit(family, positions, keys,
                                   lead + ("" if len(keys) == 3 else "完全性より, ") + f"${identity}$ となり, " + last_math)


def _latex(statement):
    from web_group_proof_common import _group_proof_statement_latex
    value, fallback = _group_proof_statement_latex(statement, scoped=True)
    return value if fallback is None else None


def _expr(value):
    from web_group_proof_common import _expression_latex
    return _expression_latex(value)


def _zero_relation(statement):
    return (type(statement) is Relation and statement.relation_type is RelationType.ZERO
            and type(statement.rhs) is Zero)


def _equal_relation(statement):
    return type(statement) is Relation and statement.relation_type is RelationType.EQUALITY


def _relation_in_binding(statement, binding):
    if binding is None:
        return statement if type(statement) is Relation else None
    if type(statement) is UniversalGroupClaim and statement.binding == binding:
        return statement.relation
    return None


def _zero_chain(model, parents, index, binding, seen=frozenset()):
    """Recover the exact equality-to-zero chain, not a string-parsed witness."""
    if index in seen or not _replayed(model, index):
        return None
    rel = _relation_in_binding(model.steps[index].conclusion, binding)
    if not _zero_relation(rel):
        return None
    ps = parents[index]
    if len(ps) != 2:
        return (rel.lhs, rel.rhs)
    for x, y in (ps, ps[::-1]):
        equal = _relation_in_binding(model.steps[x].conclusion, binding)
        zero = _relation_in_binding(model.steps[y].conclusion, binding)
        if (_equal_relation(equal) and _zero_relation(zero) and equal.lhs == rel.lhs
                and equal.rhs == zero.lhs and _replayed(model, x)):
            rest = _zero_chain(model, parents, y, binding, seen | {index})
            if rest:
                return (rel.lhs, *rest)
    return (rel.lhs, rel.rhs)


def _injective_zero_element(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (1, 1),
                         model, scope, protected)
    if keys is None:
        return None
    a, b = keys
    first, last = model.steps[a].conclusion, model.steps[b].conclusion
    binding = first.binding if type(first) is UniversalGroupClaim else None
    image, zero = (_relation_in_binding(s, binding) for s in (first, last))
    if (not _zero_relation(image) or not _zero_relation(zero) or type(image.lhs) is not Suspension
            or image.lhs.expression != zero.lhs):
        return None
    prior = tuple(p for p in parents[b] if p != a)
    if len(prior) != 1 or len(parents[b]) != 2 or a not in parents[b]:
        return None
    i = prior[0]
    injective = model.steps[i].conclusion
    if (type(injective) not in _INJECTIVE or type(injective.map) is not TodaSuspensionMap
            or i not in owners or owners[i][0] >= positions[0] or not _replayed(model, i, a, b)):
        return None
    chain = _zero_chain(model, parents, a, binding)
    if chain is None or len(chain) < 3:
        return None
    binding_math = _latex(binding) if binding is not None else None
    if binding is not None and binding_math is None:
        return None
    prefix = "" if binding is None else r"\forall\," + binding_math + r":\quad "
    math = prefix + " = ".join(_expr(value) for value in chain)
    result = _latex(last)
    if result is None or lines[positions[1]] != f"単射性より, ${result}$.":
        return None
    reason = (r"((?:\[R\d+\], )*\[R\d+\])の定義と既に示した零等式より, " if binding is None
              else r"((?:\[R\d+\], )*\[R\d+\])および既に示した零等式より, ")
    hit = re.fullmatch(reason + re.escape(f"${math}$."), lines[positions[0]])
    if hit is None or not _citation_labels(hit[1]) <= _ancestral_citations(model, parents, a):
        return None
    return ConsequenceNarrativeEdit("injectivity_zero_element", positions, keys,
                                    lines[positions[0]][:-1] + " であるから, " + lines[positions[1]])


def _negative_identity(annihilated, equality):
    return (_zero_relation(annihilated) and type(annihilated.lhs) is Multiple
            and annihilated.lhs.coefficient == 2 and _equal_relation(equality)
            and equality.lhs == Multiple(-1, annihilated.lhs.expression)
            and equality.rhs == annihilated.lhs.expression)


def _hopf_sign(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (1, 1, 1, 1),
                         model, scope, protected)
    if keys is None:
        return None
    a, b, c, d = keys
    signed, zero, negative, result = (model.steps[i].conclusion for i in keys)
    if (type(signed) is not HopfValueUpToSign or not _negative_identity(zero, negative)
            or zero.lhs.expression != signed.positive_value or not _equal_relation(result)
            or result.lhs != MapApplication(EHP_H_MAP, signed.element) or result.rhs != signed.positive_value
            or parents[c] != (b,) or len(parents[d]) != 2 or set(parents[d]) != {a, c}
            or len(parents[b]) != 1 or model.steps[parents[b][0]].rule is not ProofRule.HYPOTHESIS
            or parents[b][0] not in model.hypothesis_indices or not _replayed(model, *keys)):
        return None
    source = _source_prefix(model, a)
    maths = tuple(_latex(x) for x in (signed, zero, negative, result))
    if not source or not all(maths):
        return None
    tags = source.removesuffix("より, ") + "を用いて, "
    old = (tags + f"${maths[0]}$.", f"仮定より, ${maths[1]}$.",
           f"2倍が零なので, ${maths[2]}$.", f"符号を解消して, ${maths[3]}$.")
    if tuple(lines[p] for p in positions) != old:
        return None
    text = (old[0][:-1] + " であり, " + old[1][:-1] + " であるから, "
            + f"${maths[2]}$ となり, " + old[3])
    return ConsequenceNarrativeEdit("signed_value_resolution", positions, keys, text)


def _case_citations(model, parents, zero_index, zero):
    branches = parents[zero_index]
    if len(branches) != 2:
        return None
    claims = tuple(model.steps[i].conclusion for i in branches)
    if (not all(type(c) is CaseClaim and c.statement == zero for c in claims)
            or claims[0].index != claims[1].index
            or {c.case for c in claims} != {IndexCase.POSITIVE_STEM, IndexCase.LOW_DIMENSION}
            or not _replayed(model, *branches)):
        return None
    numbers = set()
    for branch, claim in zip(branches, claims):
        prior_case = False
        for i in parents[branch]:
            step = model.steps[i]
            if step.rule is ProofRule.GIVEN:
                ns = model.step_citation_numbers[i]
                if not ns or any(len([c for c in model.citations if c.number == n
                                     and i in c.step_indices and c.statement_bodies]) != 1 for n in ns):
                    return None
                numbers.update(ns)
            elif (step.rule is ProofRule.INFERENCE and type(step.conclusion) is CaseClaim
                  and step.conclusion.case is claim.case and step.conclusion.index == claim.index):
                prior_case = True
            else:
                return None
        if not prior_case:
            return None
    return ", ".join(f"[R{n}]" for n in sorted(numbers)) if numbers else None


def _composite_sign(lines, model, owners, groups, positions, scope, parents, protected):
    keys = _checked_rows(lines, groups, owners, positions, (1, 1, 1, 2),
                         model, scope, protected)
    if keys is None:
        return None
    a, b, c, d, e = keys
    first, zero, negative, substitution, result = (model.steps[i].conclusion for i in keys)
    if (not _negative_identity(zero, negative) or not all(_equal_relation(x) for x in (first, substitution, result))
            or type(first.rhs) is not Composition or first.rhs.right != negative.lhs
            or substitution.lhs != first.rhs
            or substitution.rhs != Composition(first.rhs.left, negative.rhs)
            or result.lhs != first.lhs or result.rhs != substitution.rhs
            or parents[c] != (b,) or parents[d] != (c,) or len(parents[e]) != 2
            or set(parents[e]) != {a, d} or not _replayed(model, *keys)):
        return None
    tags = _case_citations(model, parents, b, zero)
    maths = tuple(_latex(x) for x in (first, zero, negative, substitution, result))
    if tags is None or not all(maths):
        return None
    chain = " = ".join(_expr(x) for x in (first.lhs, first.rhs, result.rhs))
    old = (f"${maths[0]}$.", tags + f"および既に示した各場合の結果より, いずれの場合も ${maths[1]}$.",
           f"2倍が零なので, ${maths[2]}$.", f"符号を解消して, ${chain}$.")
    if tuple(lines[p] for p in positions) != old:
        return None
    # The terminal chain already contains the first equation; retain both owners.
    text = old[1][:-1] + " であるから, " + f"${maths[2]}$ となり, " + old[3]
    return ConsequenceNarrativeEdit("composite_sign_resolution", positions, keys, text)


def project_owned_direct_consequence_narrative(lines, model, owners):
    """Do not alter proof, sources, root ordering, or a single unrelated occurrence."""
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
            options = ((_group_consequence, 3), (_group_consequence, 2)) if model.root_index is not None else (
                (_hopf_sign, 4), (_composite_sign, 4), (_injective_zero_element, 2))
            for selector, length in options:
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
