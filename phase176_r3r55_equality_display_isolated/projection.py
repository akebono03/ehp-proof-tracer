"""Presentation-only suppression based on actual certified premise edges."""
from __future__ import annotations

from expression import Composition, Suspension
from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup, TodaSuspensionMap
from phase165_r12_r2_quotient_rules import CyclicStructureStatement
from phase165_r14_r14_diagonal_and_prop42 import GeneratorSuspension
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_27_typed_statement_projection import typed_sentence
from phase168_r3_3_proof_narrative_model import narrative_graph_context, root_ancestor_step_indices
from phase172_r2_suspension_relation_display.projection import same_typed_generator
from phase174_r3_r6_r3_common_narrative.projection import project_verified_cyclic_extension_reason
from phase176_r3r50_strict_nu_prime_connection.notation import alias_hopf_input
from proof import ProofRule, Relation, RelationType
from web_group_proof_common import _group_proof_statement_latex


def equality(value):
    return type(value) is Relation and value.relation_type is RelationType.EQUALITY


def is_transitivity(result, first, second):
    return (all(equality(x) for x in (result, first, second))
            and first.rhs == second.lhs and result.lhs == first.lhs
            and result.rhs == second.rhs)


def is_symmetry(result, parent):
    return (equality(result) and equality(parent)
            and result.lhs == parent.rhs and result.rhs == parent.lhs)


def is_composition_transport(result, parent):
    if not (equality(result) and equality(parent)
            and type(result.lhs) is Composition and type(result.rhs) is Composition):
        return False
    a, b = result.lhs, result.rhs
    return ((a.left == b.left and a.right == parent.lhs and b.right == parent.rhs)
            or (a.right == b.right and a.left == parent.lhs and b.left == parent.rhs))


def is_finite_cyclic_conversion(structure, relation):
    return (type(structure) is CyclicStructureStatement and equality(relation)
            and type(structure.group) is TodaPrimaryGroup
            and type(structure.order) is int and structure.order >= 2
            and type(relation.rhs) is FiniteCyclicGroup
            and relation.lhs == structure.group
            and relation.rhs.order == structure.order
            and relation.rhs.generator == structure.generator)


def rendered_math(statement):
    latex, fallback = _group_proof_statement_latex(statement)
    return latex if latex is not None and fallback is None else None


def looks_identical(statement):
    """A final display guard, never a proof of typed equality."""
    latex = rendered_math(statement)
    if not latex or latex.count('=') != 1:
        return False
    left, right = (part.strip() for part in latex.split('='))
    return bool(left) and left == right


def project_redundant_equalities(model, display_order, already_hidden=frozenset(),
                                 protected=frozenset()):
    """Return indices/reasons; do not mutate model, rules, order or citations.

    A notation identity must have an actual same-witness derivation, or be
    composed solely of already established notation transports. A repeated
    equation must consume a retained earlier equation. Direct citations,
    GIVENs, the root and explicitly protected projections are not suppressed.
    """
    context = narrative_graph_context(model)
    root = getattr(model, 'root_index', None)
    if context is None or type(root) is not int:
        return {}
    scope, parents, consumers, _ = context
    steps, numbers = model.steps, model.step_citation_numbers
    order = tuple(display_order)
    if len(order) != len(set(order)) or any(type(i) is not int or i not in scope for i in order):
        return {}
    known = set(order).difference(already_hidden)
    eligible = known.difference(protected, {root})
    hidden = {}
    aliases = set()
    retained = set()

    def cited_witness(w):
        if (w not in retained or w in protected or steps[w].rule is not ProofRule.INFERENCE
                or type(steps[w].conclusion) is not GeneratorSuspension
                or type(steps[w].conclusion.map) is not TodaSuspensionMap
                or typed_sentence(steps[w].conclusion, steps[w]) is None):
            return False
        ancestry = root_ancestor_step_indices(steps, w)
        return any(steps[j].rule is ProofRule.GIVEN and numbers[j] for j in ancestry)

    def base_alias(i, a, b):
        rel = steps[i].conclusion
        first, second = steps[a].conclusion, steps[b].conclusion
        if (not is_transitivity(rel, first, second)
                or not same_typed_generator(rel.lhs, rel.rhs)
                or type(first.rhs) is not Suspension
                or len(parents[a]) != 1 or len(parents[b]) != 1):
            return False
        p = parents[a][0]
        if len(parents[p]) != 1 or parents[p] != parents[b]:
            return False
        w = parents[p][0]
        if not cited_witness(w) or not is_symmetry(first, steps[p].conclusion):
            return False
        witness = steps[w].conclusion
        return (all(steps[j].rule is ProofRule.INFERENCE and not numbers[j]
                    and j in already_hidden for j in (a, b, p))
                and same_typed_generator(first.rhs.expression, witness.source_generator)
                and same_typed_generator(rel.lhs, witness.target_generator)
                and same_typed_generator(rel.rhs, witness.target_generator))

    def same_math(a, b):
        x, y = rendered_math(a), rendered_math(b)
        return x is not None and x == y

    for i in order:
        if i not in known:
            continue
        step, ps = steps[i], parents[i]
        rel = step.conclusion
        if (i not in eligible or step.rule is not ProofRule.INFERENCE
                or numbers[i] or step.inference_rule is None):
            retained.add(i)
            continue
        reason = None
        if equality(rel) and looks_identical(rel):
            if len(ps) == 2 and base_alias(i, *ps):
                reason = 'same_cited_suspension_witness'
            elif len(ps) == 1 and ps[0] in aliases and is_composition_transport(rel, steps[ps[0]].conclusion):
                reason = 'composition_of_notation_identity'
            elif (len(ps) == 2 and all(p in aliases for p in ps)
                  and is_transitivity(rel, *(steps[p].conclusion for p in ps))):
                reason = 'transitivity_of_notation_identities'
            if reason:
                aliases.add(i)
        elif equality(rel) and len(ps) == 1 and ps[0] in retained and ps[0] not in protected:
            previous = steps[ps[0]].conclusion
            if is_symmetry(rel, previous) and rendered_math(previous) is not None and rendered_math(rel) is not None:
                reason = 'symmetry_of_retained_equality'
            elif alias_hopf_input(rel, previous) is not None and same_math(rel, previous):
                reason = 'strict_notation_transport_of_retained_equality'
        elif equality(rel) and len(ps) == 2:
            a, b = ps
            if (a in retained and a not in protected and b in aliases
                    and is_transitivity(rel, steps[a].conclusion, steps[b].conclusion)
                    and same_math(rel, steps[a].conclusion)):
                reason = 'retained_equality_followed_by_notation_identity'
        elif (type(rel) is CyclicStructureStatement and root in known and root not in protected
              and steps[root].rule is ProofRule.INFERENCE and not numbers[root]
              and parents[root] == (i,) and is_finite_cyclic_conversion(rel, steps[root].conclusion)
              and consumers[i] == {root}
              and typed_sentence(rel, step) is None
              and project_verified_cyclic_extension_reason(rel, step) is None
              and same_math(rel, steps[root].conclusion)):
            reason = 'finite_cyclic_structure_repeated_by_root'
        if reason:
            hidden[i] = reason
        else:
            retained.add(i)
    return hidden

def _project_zero_chains(model, order, body_by_step, *, quantified):
    """Project checked zero transfers; rendered text is only a display guard."""
    from expression import Expression
    from phase168_r3_29_order_projection import project_scoped_step_representatives
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase169_r3k_narrative_projection import direct_premise_citation_numbers, is_zero_relation
    from phase182_lemma52_double import UniversalGroupClaim

    if (model.status is not ProofSearchStatus.COMPLETE or model.open_goals
            or model.root_index is not None or not model.root_indices):
        return frozenset(), {}
    try:
        reps = project_scoped_step_representatives(model)
    except ValueError:
        return frozenset(), {}
    context = narrative_graph_context(model, representatives=reps)
    if context is None:
        return frozenset(), {}
    _, parents, consumers, locate = context
    order = tuple(order)
    positions = {j: p for p, j in enumerate(order)}
    if len(positions) != len(order) or any(type(j) is not int or j not in reps for j in order):
        return frozenset(), {}
    protected = {reps[j] for j in model.root_indices + model.hypothesis_indices}
    hidden, sentences = set(), {}

    def cited(j, step):
        return (model.step_citation_numbers[j]
                or direct_premise_citation_numbers(model, step, locate_step=locate))

    def exclusive(j, step, consumer):
        return (j not in protected and j not in hidden and j not in sentences
                and not cited(j, step) and consumers[j] == {consumer})

    def transfer(step):
        claim = step.conclusion
        if (step.rule is not ProofRule.INFERENCE or step.inference_rule is None
                or len(step.premises) != 2 or (type(claim) is UniversalGroupClaim) != quantified):
            return None
        if not quantified and step.inference_rule.name != 'zero equality implies zero':
            return None
        rel = claim.relation if quantified else claim
        if not is_zero_relation(rel, lhs_type=Expression):
            return None
        pairs = (step.premises, tuple(reversed(step.premises))) if quantified else (tuple(reversed(step.premises)),)
        for eq, zero in pairs:
            a, b = eq.conclusion, zero.conclusion
            if quantified:
                if not (type(a) is UniversalGroupClaim and type(b) is UniversalGroupClaim
                        and a.binding == claim.binding == b.binding):
                    continue
                a, b = a.relation, b.relation
            if (equality(a) and is_zero_relation(b, lhs_type=Expression)
                    and a.lhs == rel.lhs and a.rhs == b.lhs
                    and replayable_inference(claim, step)):
                return reps[locate(eq)], reps[locate(zero)], eq, zero
        return None

    def parts(j):
        line = body_by_step.get(j)
        latex = getattr(line, 'statement_latex', None)
        if not isinstance(latex, str):
            return None
        prefix = ''
        if quantified:
            delimiter = r':\quad '
            if not latex.startswith(r'\forall\,') or latex.count(delimiter) != 1:
                return None
            binding, latex = latex.split(delimiter)
            prefix = binding + delimiter
        if latex.count('=') != 1:
            return None
        left, right = (s.strip() for s in latex.split('='))
        return (prefix, left, right) if left and right else None

    def consolidation_prefix(indices, edges):
        """Hide an entire exclusive interval only with accounted-for evidence."""
        start = min(positions[k] for k in indices)
        end = positions[indices[-1]]
        if set(order[start:end + 1]) != set(indices):
            return None
        # Every suppressed inference must replay and have only its chain consumer.
        # Own citation bindings are not transferable; direct GIVEN sources are.
        citations = set()
        prior_zero = False
        for k, consumer in edges:
            node = model.steps[k]
            if (k in protected or k in hidden or k in sentences
                    or consumers[k] != {consumer} or node.rule is not ProofRule.INFERENCE
                    or model.step_citation_numbers[k]
                    or not replayable_inference(node.conclusion, node)):
                return None
            for parent_index in parents[k]:
                parent = model.steps[parent_index]
                rep = reps[parent_index]
                if rep in indices:
                    continue
                if rep not in positions or positions[rep] >= start or rep in hidden:
                    return None
                if parent.rule is ProofRule.GIVEN:
                    numbers = model.step_citation_numbers[parent_index]
                    if not numbers or not all(
                            len([c for c in model.citations if c.number == n
                                 and parent_index in c.step_indices and c.statement_bodies]) == 1
                            for n in numbers):
                        return None
                    citations.update(numbers)
                elif parent.rule is ProofRule.INFERENCE:
                    # Do not suppress an additional cited inference or a separate
                    # displayed argument. Typed, non-renderable prerequisites
                    # remain in the detailed trace, as before.
                    if is_zero_relation(parent.conclusion, lhs_type=Expression):
                        line = body_by_step.get(rep)
                        if not getattr(line, 'statement_latex', None):
                            return None
                        prior_zero = True
                    elif rep in body_by_step:
                        return None
                else:
                    return None
        if not citations or not prior_zero:
            return None
        tags = ', '.join(f'[R{number}]' for number in sorted(citations))
        return tags + 'および既に示した零等式より, '

    for j in order:
        step = model.steps[j]
        if j in protected or j in hidden or cited(j, step):
            continue
        first = transfer(step)
        if first is None:
            continue
        a, middle, eq, zero = first
        if quantified:
            second = transfer(zero)
            if second is None:
                continue
            b, last, _, _ = second
            indices = (a, b, last, middle, j)
            edges = ((a, j), (b, middle), (last, middle), (middle, j))
            omit, omitted_step, retained = middle, zero, (a, b, last)
        else:
            if eq.rule is not ProofRule.INFERENCE:
                continue
            indices = (a, middle, j)
            edges = ((a, j), (middle, j))
            omit, omitted_step, retained = a, eq, (middle,)
        if (len(set(indices)) != len(indices) or any(k not in positions for k in indices)
                or any(positions[p] >= positions[q] for p, q in edges)
                or not exclusive(omit, omitted_step, j)
                or any(k in hidden or model.steps[k].rule is ProofRule.HYPOTHESIS for k in retained)):
            continue
        values = tuple(parts(k) for k in indices)
        if any(v is None for v in values) or len({v[0] for v in values}) != 1:
            continue
        prefix, left, next_term = values[0]
        if quantified:
            _, q, z, m, result = values
            terms = (left, next_term, q[2], '0')
            if (next_term != q[1] or q[1] != m[1] or q[2] != z[1]
                    or z[2] != m[2] or m[2] != result[2] or len(set(terms)) != 4):
                continue
        else:
            _, z, result = values
            terms = (left, next_term, '0')
            if next_term != z[1] or z[2] != '0' or left == next_term or next_term == '0':
                continue
        if result[1:] != (left, '0'):
            continue
        reason = consolidation_prefix(indices, edges) if quantified else None
        hidden.add(omit)
        if reason is not None:
            hidden.update(retained)
        sentences[j] = (reason or '') + '$' + prefix + ' = '.join(terms) + '$.'
    return frozenset(hidden), sentences


def project_zero_transfer_chains(model, order, body_by_step):
    """Retain the ordinary zero-transfer projection API."""
    return _project_zero_chains(model, order, body_by_step, quantified=False)


def project_quantified_zero_chains(model, order, body_by_step):
    """Retain the same-binding pointwise zero-transfer projection API."""
    return _project_zero_chains(model, order, body_by_step, quantified=True)




def project_zero_reason(step):
    """Name checked zero reasons for ordinary and quantified relations."""
    from expression import MapApplication
    from homotopy_groups import TodaPrimaryGroupMembershipStatement
    from map_facts import EHP_H_MAP, EHP_DELTA_MAP
    from phase165_r14_r6_generic_iso import MapInjective
    from phase169_r3k_narrative_projection import is_zero_relation
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase182_lemma52_double import UniversalGroupClaim
    from toda_rules import TodaProp42ExactnessStatement

    if step.rule is not ProofRule.INFERENCE or step.inference_rule is None:
        return None
    claim = step.conclusion
    quantified = type(claim) is UniversalGroupClaim
    rel = claim.relation if quantified else claim
    if not is_zero_relation(rel):
        return None
    name = step.inference_rule.name
    ps = tuple(p.conclusion for p in step.premises)
    reason = None
    if len(ps) == 2 and (quantified or name == 'zero image under injective suspension'):
        injection, image = ps
        if quantified:
            if type(image) is not UniversalGroupClaim or image.binding != claim.binding:
                return None
            image = image.relation
        if (isinstance(injection, MapInjective) and isinstance(injection.map, TodaSuspensionMap)
                and is_zero_relation(image) and image.lhs == Suspension(rel.lhs)):
            reason = '単射性より, '
    elif not quantified and name == 'exactness kills the Hopf image' and len(ps) == 3:
        exact, source, image = ps
        if (isinstance(exact, TodaProp42ExactnessStatement)
                and isinstance(source, TodaPrimaryGroupMembershipStatement)
                and isinstance(image, TodaPrimaryGroupMembershipStatement)):
            w = exact.window
            hopf = MapApplication(EHP_H_MAP, source.element)
            if ((w.first_map, w.second_map) == (EHP_H_MAP, EHP_DELTA_MAP)
                    and source.group == w.source_term and image.group == w.middle_term
                    and image.element == hopf and rel.lhs == MapApplication(EHP_DELTA_MAP, hopf)):
                reason = '完全性より, '
    return reason if reason and replayable_inference(claim, step) else None



def project_equality_reason(step):
    """Verbalize checked sign, quantified injection, or substitution."""
    from expression import MapApplication, Multiple
    from phase182_lemma52_double import UniversalGroupClaim
    from phase182_lemma52_hopf import HopfValueUpToSign
    from phase169_r3k_narrative_projection import is_zero_relation
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from map_facts import EHP_H_MAP

    def negative_identity(rel):
        return equality(rel) and rel.lhs == Multiple(-1, rel.rhs)

    claim = step.conclusion
    if step.rule is not ProofRule.INFERENCE or step.inference_rule is None:
        return None
    if type(claim) is UniversalGroupClaim:
        return project_zero_reason(step)
    ps = tuple(p.conclusion for p in step.premises)
    reason = None
    if (negative_identity(claim) and len(ps) == 1 and is_zero_relation(ps[0])
            and ps[0].lhs == Multiple(2, claim.rhs)):
        reason = '2倍が零なので, '
    elif (equality(claim) and len(ps) == 2 and type(ps[0]) is HopfValueUpToSign
            and negative_identity(ps[1]) and ps[1].rhs == ps[0].positive_value
            and claim.lhs == MapApplication(EHP_H_MAP, ps[0].element)
            and claim.rhs == ps[0].positive_value):
        reason = '符号を解消して, '
    elif (equality(claim) and len(ps) == 2 and is_transitivity(claim, *ps)
            and len(step.premises[1].premises) == 1):
        sign = step.premises[1].premises[0].conclusion
        if (negative_identity(sign) and is_composition_transport(ps[1], sign)
                and replayable_inference(ps[1], step.premises[1])):
            reason = '符号を解消して, '
    elif (is_zero_relation(claim) and len(ps) == 2 and is_zero_relation(ps[0]) and equality(ps[1])
            and ps[1].lhs == claim.lhs and ps[1].rhs == ps[0].lhs
            and type(ps[1].lhs) is MapApplication and type(ps[1].rhs) is MapApplication
            and ps[1].lhs.map == ps[1].rhs.map):
        eq_step = step.premises[1]
        if (any(equality(p.conclusion)
                and ((p.conclusion.lhs, p.conclusion.rhs) == (ps[1].rhs.expression, ps[1].lhs.expression)
                     or (p.conclusion.lhs, p.conclusion.rhs) == (ps[1].lhs.expression, ps[1].rhs.expression))
                for p in eq_step.premises) and replayable_inference(ps[1], eq_step)):
            reason = '既に示した等式を代入して, '
    return reason if reason and replayable_inference(claim, step) else None
