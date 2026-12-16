"""Presentation-only suppression based on actual certified premise edges."""
from __future__ import annotations

from typing import NamedTuple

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


class EqualitySuppression(NamedTuple):
    """One presentation-only omission, with exact graph provenance.

    Witnesses are retained at this planning stage; later presentation passes
    may transfer or suppress their rows. They are not new proof premises.
    """
    reason: str
    premise_indices: tuple[int, ...]
    witness_indices: tuple[int, ...]


def bound_suppression_protection(model, order, body_by_step, representatives, reserved=()):
    """Protect bound rows with existing presentation or section obligations.

    A missing body binding is not a retained display witness. Shared display
    representatives, reserved projections and their ancestry are not available
    for this omission pass. Keep direct hypothesis, source and earlier-section
    dependencies visible; this does not infer any new proof fact.
    """
    order = tuple(order)
    context = narrative_graph_context(model)
    if context is None:
        return frozenset(order)
    scope, parents, _, _ = context
    roots = tuple(model.root_indices)
    steps = model.steps
    if (not roots or any(type(i) is not int or i not in scope for i in roots)
            or len(representatives) != len(steps)
            or any(type(r) is not int or not 0 <= r <= i or representatives[r] != r
                   for i, r in enumerate(representatives))
            or any(type(i) is not int or i not in scope for i in order)):
        return frozenset(order)
    hypotheses = set(model.hypothesis_indices)
    if any(type(i) is not int or i not in scope for i in hypotheses):
        return frozenset(order)
    blocked = set(roots) | hypotheses | (set(order) - set(body_by_step))
    blocked.update(r for i, r in enumerate(representatives) if i != r)
    blocked.update(i for i, r in enumerate(representatives) if i != r)
    reserved = set(reserved)
    if any(type(i) is not int or i not in scope for i in reserved):
        return frozenset(order)
    first = {}
    for number, root in enumerate(roots):
        for i in root_ancestor_step_indices(steps, root, allow_equal=False):
            first.setdefault(i, number)
    for i in reserved:
        blocked.update(root_ancestor_step_indices(steps, i, allow_equal=False))
    for root in roots:
        blocked.update(parents[root])
    for i in order:
        if any(p in hypotheses or p in roots or model.step_citation_numbers[p]
               or steps[p].rule is ProofRule.GIVEN or first.get(p) != first.get(i)
               for p in parents[i]):
            blocked.add(i)
    return frozenset(blocked | {representatives[i] for i in blocked})


def plan_equality_suppression(model, display_order, already_hidden=frozenset(),
                              protected=frozenset()):
    """Plan checked omissions from exact recorded edges, for any root set.

    The existing typed notation and finite cyclic conversion policies are
    unchanged. Display math is only an additional guard. Witness indices
    refer to retained steps at this stage, not inferred or reconstructed facts.
    """
    context = narrative_graph_context(model)
    if context is None:
        return {}
    scope, parents, consumers, _ = context
    root = getattr(model, 'root_index', None)
    roots = (root,) if root is not None else tuple(getattr(model, 'root_indices', ()))
    if (not roots or len(set(roots)) != len(roots)
            or any(type(i) is not int or i not in scope for i in roots)):
        return {}
    steps, numbers = model.steps, model.step_citation_numbers
    order = tuple(display_order)
    if len(order) != len(set(order)) or any(type(i) is not int or i not in scope for i in order):
        return {}
    protected = frozenset(protected) | frozenset(getattr(model, 'hypothesis_indices', ()))
    known = set(order).difference(already_hidden)
    eligible = known.difference(protected, roots)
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
            return None
        p = parents[a][0]
        if len(parents[p]) != 1 or parents[p] != parents[b]:
            return None
        w = parents[p][0]
        if not cited_witness(w) or not is_symmetry(first, steps[p].conclusion):
            return None
        witness = steps[w].conclusion
        if (all(steps[j].rule is ProofRule.INFERENCE and not numbers[j]
                and j in already_hidden for j in (a, b, p))
                and same_typed_generator(first.rhs.expression, witness.source_generator)
                and same_typed_generator(rel.lhs, witness.target_generator)
                and same_typed_generator(rel.rhs, witness.target_generator)):
            return w
        return None

    def same_math(a, b):
        x, y = rendered_math(a), rendered_math(b)
        return x is not None and x == y

    def inherited_witnesses(*indices):
        return tuple(dict.fromkeys(w for j in indices for w in hidden[j].witness_indices))

    for i in order:
        if i not in known:
            continue
        step, ps = steps[i], parents[i]
        rel = step.conclusion
        if (i not in eligible or step.rule is not ProofRule.INFERENCE
                or numbers[i] or step.inference_rule is None):
            retained.add(i)
            continue
        reason, witnesses = None, ()
        if equality(rel) and looks_identical(rel):
            witness = base_alias(i, *ps) if len(ps) == 2 else None
            if witness is not None:
                reason = 'same_cited_suspension_witness'
                witnesses = (witness,)
            elif len(ps) == 1 and ps[0] in aliases and is_composition_transport(rel, steps[ps[0]].conclusion):
                reason = 'composition_of_notation_identity'
                witnesses = inherited_witnesses(*ps)
            elif (len(ps) == 2 and all(p in aliases for p in ps)
                  and is_transitivity(rel, *(steps[p].conclusion for p in ps))):
                reason = 'transitivity_of_notation_identities'
                witnesses = inherited_witnesses(*ps)
            if reason:
                aliases.add(i)
        elif equality(rel) and len(ps) == 1 and ps[0] in retained and ps[0] not in protected:
            previous = steps[ps[0]].conclusion
            if is_symmetry(rel, previous) and rendered_math(previous) is not None and rendered_math(rel) is not None:
                reason = 'symmetry_of_retained_equality'
                witnesses = ps
            elif alias_hopf_input(rel, previous) is not None and same_math(rel, previous):
                reason = 'strict_notation_transport_of_retained_equality'
                witnesses = ps
        elif equality(rel) and len(ps) == 2:
            a, b = ps
            if (a in retained and a not in protected and b in aliases
                    and is_transitivity(rel, steps[a].conclusion, steps[b].conclusion)
                    and same_math(rel, steps[a].conclusion)):
                reason = 'retained_equality_followed_by_notation_identity'
                witnesses = tuple(dict.fromkeys((a,) + inherited_witnesses(b)))
        elif type(rel) is CyclicStructureStatement:
            # A root is never suppressed; it can own the repeated conclusion
            # only if it is the sole actual consumer of this exact step.
            candidates = tuple(r for r in roots if r in known and r not in protected
                and steps[r].rule is ProofRule.INFERENCE and not numbers[r]
                and parents[r] == (i,) and is_finite_cyclic_conversion(rel, steps[r].conclusion)
                and consumers[i] == {r}
                and typed_sentence(rel, step) is None
                and project_verified_cyclic_extension_reason(rel, step) is None
                and same_math(rel, steps[r].conclusion))
            if len(candidates) == 1:
                reason = 'finite_cyclic_structure_repeated_by_root'
                witnesses = candidates
        if reason:
            hidden[i] = EqualitySuppression(reason, ps, witnesses)
        else:
            retained.add(i)
    return hidden


def project_redundant_equalities(model, display_order, already_hidden=frozenset(),
                                 protected=frozenset()):
    """Historical single-root API; delegate all policy to the common plan."""
    if type(getattr(model, 'root_index', None)) is not int:
        return {}
    return {i: entry.reason for i, entry in plan_equality_suppression(
        model, display_order, already_hidden, protected,
    ).items()}

def match_zero_transfer(step, *, quantified=False):
    """Return the exact equality and zero premises of a replayed transfer."""
    from expression import Expression
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase169_r3k_narrative_projection import is_zero_relation
    from phase182_lemma52_double import UniversalGroupClaim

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
            return eq, zero
    return None

class OwnedEqualityProjectionContext(NamedTuple):
    """Validated, read-only inputs shared by all owned equality projections."""
    roots: tuple
    steps: tuple
    positions: dict
    representatives: tuple
    scope: frozenset
    parents: tuple
    consumers: dict
    locate: object
    groups: dict
    plan: tuple
    root_reps: frozenset
    hypotheses: frozenset
    blocked: frozenset
    preamble_positions: frozenset
    scoped: bool

    def section(self, pos):
        return max((n for start, n in self.plan if start <= pos), default=1)

    def math_parts(self, node):
        latex, fallback = _group_proof_statement_latex(node.conclusion, scoped=self.scoped)
        if fallback is not None or not isinstance(latex, str) or latex.count('=') != 1:
            return None
        lhs, rhs = (part.strip() for part in latex.split('='))
        return (latex, lhs, rhs) if lhs and rhs else None


def _verified_group_preamble_positions(lines, model, scope, locate, groups, start, end):
    """Recognize only the exact typed leading group preamble; never edit it.

    Reconstruct the existing renderer's preamble independently as a display
    guard. Exactness chains keep their own typed proof indices and citations.
    Unknown interior rows cannot be authorized by this check.
    """
    if model.root_index is None:
        return frozenset()
    from map_facts import EHP_E_MAP, EHP_H_MAP, EHP_DELTA_MAP
    from phase165_r12_r11_prop42_unified import TodaProp42GeneralExactnessStatement
    from phase168_r3_26_exactness_projection import project_exactness_chains
    from phase168_r3_27_typed_statement_projection import group_tex
    from phase169_r3k_narrative_projection import direct_premise_citation_numbers

    target = group_tex(model.target)
    if target is None:
        return frozenset()
    chains = tuple(c for c in project_exactness_chains(model)
                   if all(i in scope for i in c.step_indices))
    prefix = ['']
    if not chains:
        prefix.extend((f'${target}$の群構造を決定する.', ''))
    else:
        names = {EHP_E_MAP: 'E', EHP_H_MAP: 'H', EHP_DELTA_MAP: r'\Delta'}
        for index, chain in enumerate(chains):
            sequence = group_tex(chain.arrows[0][0])
            if sequence is None:
                return frozenset()
            for _, symbol, destination in chain.arrows:
                destination_tex = group_tex(destination)
                if destination_tex is None or symbol not in names:
                    return frozenset()
                sequence += rf' \xrightarrow{{{names[symbol]}}} {destination_tex}'
            numbers = tuple(dict.fromkeys(n for i in chain.step_indices for n in
                (model.step_citation_numbers[i] + direct_premise_citation_numbers(
                    model, model.steps[i], locate_step=locate,
                    given_type=TodaProp42GeneralExactnessStatement))))
            head = f'${target}$の群構造を決定するために, ' if index == 0 else 'さらに, '
            tags = ', '.join(f'[R{n}]' for n in numbers)
            intro = head + (tags + 'を用いて次の完全列を考える.' if numbers else '次の完全列を考える.')
            prefix.extend((intro, '', f'${sequence}$.', ''))
    stop = start + 1 + len(prefix)
    if (stop > end or list(lines[start+1:stop]) != prefix
            or any(p < stop for p in groups)):
        return frozenset()
    return frozenset(p for p in range(start+1, stop) if lines[p].strip())


def build_owned_equality_projection_context(lines, model, owners, *, protected=()):
    """Fail closed on ambiguous graph, ownership, roots or body coverage.

    A verified leading single-root group preamble is allowed but retained
    verbatim. All other nonblank proof rows must have exact emission owners.
    No production caller, inference, or legacy suppression policy changes.
    """
    from phase168_r3_29_order_projection import project_step_representatives
    from phase178_r17r3_common_renderer.projection import group_emission_owners
    from phase183_r3b_proof_sections import plan_owned_proof_sections

    if (getattr(model, 'status', None) is not ProofSearchStatus.COMPLETE
            or getattr(model, 'open_goals', ()) or not isinstance(owners, dict)):
        return None
    roots = tuple(model.root_indices) if model.root_index is None else (model.root_index,)
    if not roots:
        return None
    steps = model.steps
    positions = {id(step): i for i, step in enumerate(steps)}
    if len(positions) != len(steps):
        return None
    try:
        reps = project_step_representatives(model, preserve_recorded_indices=model.root_index is not None)
        context = narrative_graph_context(model, representatives=reps)
        groups = group_emission_owners(owners, lines)
    except (TypeError, ValueError):
        return None
    if context is None:
        return None
    scope, parents, consumers, locate = context
    if (any(p != positions.get(id(parent)) or p >= i for i, ps in enumerate(parents)
            for p, parent in zip(ps, steps[i].premises))
            or any(i not in scope or reps[i] != i for _, members in groups.values() for i in members)):
        return None
    root_reps = frozenset(reps[i] for i in roots)
    if not root_reps <= owners.keys():
        return None
    starts = [p for p, text in enumerate(lines) if text in ('証明', '## 証明')]
    ends = [p for p, text in enumerate(lines) if text == '□']
    if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        return None
    start, end = starts[0], ends[0]
    body = {p for p in range(start+1, end) if lines[p].strip()}
    if not set(groups) <= body or any(text.strip() for text in lines[end+1:]):
        return None
    unowned = body - set(groups)
    preamble = frozenset()
    if unowned:
        try:
            preamble = _verified_group_preamble_positions(lines, model, scope, locate, groups, start, end)
        except (TypeError, ValueError, AttributeError, IndexError, KeyError):
            return None
        if unowned != preamble:
            return None
    plan = plan_owned_proof_sections(lines, roots, parents, reps, owners) if len(roots) > 1 else ()
    if len(roots) > 1 and not plan:
        return None
    hypotheses = frozenset(model.hypothesis_indices)
    if hypotheses != {i for i, step in enumerate(steps) if step.rule is ProofRule.HYPOTHESIS}:
        return None
    blocked = root_reps | hypotheses | frozenset(reps[i] for i in protected if type(i) is int and 0 <= i < len(steps))
    return OwnedEqualityProjectionContext(roots, steps, positions, reps, scope, parents,
        consumers, locate, groups, tuple(plan), root_reps, hypotheses, blocked, preamble,
        model.root_index is None)


def project_owned_zero_transfer_chains(lines, model, owners, *, protected=()):
    """Combine a cited equality and its adjacent zero consequence.

    The common typed zero-transfer matcher supplies mathematical evidence.
    Preserve every original emission owner; a prior zero is either a declared
    hypothesis or an earlier retained single equation. No root is absorbed.
    Only fully owned proof bodies and exactly accounted citation reasons qualify.
    """
    from phase169_r3k_narrative_projection import direct_premise_citation_numbers
    from phase178_r17r3_common_renderer.projection import ProjectionRows
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase183_r3b_proof_sections import plan_owned_proof_sections

    ctx = build_owned_equality_projection_context(lines, model, owners, protected=protected)
    if ctx is None:
        return lines, owners
    roots, steps, reps = ctx.roots, ctx.steps, ctx.representatives
    parents, consumers, groups = ctx.parents, ctx.consumers, ctx.groups
    hypotheses, blocked = ctx.hypotheses, ctx.blocked
    section = ctx.section
    positions = ctx.positions
    math_parts = ctx.math_parts

    planned = []
    for pos, (text, indices) in sorted(groups.items()):
        if len(indices) != 1:
            continue
        j, = indices
        if j in blocked or model.step_citation_numbers[j]:
            continue
        transfer = match_zero_transfer(steps[j])
        if transfer is None:
            continue
        eq, zero = transfer
        a, b = reps[positions[id(eq)]], reps[positions[id(zero)]]
        if (a in blocked or a not in owners or steps[a].rule is not ProofRule.INFERENCE
                or model.step_citation_numbers[a] or consumers[a] != {j}
                or not replayable_inference(eq.conclusion, eq)):
            continue
        eq_owner = owners[a]
        if len(eq_owner) != 2:
            continue
        first, eq_text = eq_owner
        if (first + 2 != pos or lines[first+1] != '' or section(first) != section(pos)
                or groups[first][1] != (a,)):
            continue
        terms = tuple(math_parts(node) for node in (eq, zero, steps[j]))
        if any(term is None for term in terms):
            continue
        (eq_latex, left, middle), (zero_latex, zleft, zright), (result_latex, rleft, rright) = terms
        if (middle != zleft or left != rleft or zright != '0' or rright != '0'
                or len({left, middle, '0'}) != 3 or text != '$' + result_latex + '$.'):
            continue
        numbers = direct_premise_citation_numbers(model, eq, locate_step=lambda node: positions.get(id(node)))
        if not numbers or any(not any(c.number == n and c.statement_bodies and
                    positions[id(p)] in c.step_indices for c in model.citations
                    for p in eq.premises if p.rule is ProofRule.GIVEN) for n in numbers):
            continue
        tags = ', '.join(f'[R{n}]' for n in numbers)
        if eq_text not in (tags + 'より, $' + eq_latex + '$.', tags + 'を用いて, $' + eq_latex + '$.'):
            continue
        if zero.rule is ProofRule.HYPOTHESIS:
            if positions[id(zero)] not in hypotheses:
                continue
            reason = tags + 'より, '
        elif zero.rule is ProofRule.INFERENCE and b in owners and b not in blocked:
            witness = owners[b]
            if (len(witness) != 2 or witness[0] >= first
                    or not witness[1].endswith('$' + zero_latex + '$.')):
                continue
            reason = tags + 'および既に示した零等式より, '
        else:
            continue
        planned.append((first, pos, a, j, b, reason + '$' + ' = '.join((left, middle, '0')) + '$.'))
    # Edits proceed from the end to preserve the earlier input occurrences.
    # A previous merge cannot consume the witness of another edit.
    result, updated = lines, owners
    seen, witnesses = set(), set()
    for first, pos, a, j, b, text in reversed(planned):
        if (seen | witnesses).intersection((a, j)) or b in seen:
            continue
        try:
            candidate, mapped = ProjectionRows.merge_owned_interval(result, updated, first, pos+1, text)
        except ValueError:
            continue
        if len(roots) > 1 and not plan_owned_proof_sections(candidate, roots, parents, reps, mapped):
            continue
        result, updated = candidate, mapped
        seen.update((a, j))
        witnesses.add(b)
    return result, updated

def extend_owned_zero_transfer_chains(lines, model, owners, *, protected=()):
    """Extend checked owned zero chains using the existing ordinary projector.

    An already emitted legacy chain may be folded into a new owned chain only
    when independently reproduced by the same typed legacy projector. Its
    protected display is transferred, not dropped. Roots and hypotheses stay
    outside merges. Preserve all visible owners and the original seed reason.
    """
    from types import SimpleNamespace
    from phase168_r3_29_order_projection import project_narrative_order
    from phase178_r17r3_common_renderer.projection import ProjectionRows
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase183_r3b_proof_sections import plan_owned_proof_sections

    ctx = build_owned_equality_projection_context(lines, model, owners, protected=protected)
    if ctx is None:
        return lines, owners
    roots, steps, reps = ctx.roots, ctx.steps, ctx.representatives
    parents, consumers, groups = ctx.parents, ctx.consumers, ctx.groups
    hypotheses, blocked = ctx.hypotheses, ctx.blocked
    section = ctx.section
    scope, locate, root_reps = ctx.scope, ctx.locate, ctx.root_reps

    # Rebuild the canonical body bindings used by the ordinary legacy engine.
    # Only its explicitly certified hidden equalities and replacement rows
    # can be transferred even when protected by the earlier projection.
    if not any(len(members) == 2 and not set(members) & blocked for _, members in groups.values()):
        return lines, owners
    body = {}
    try:
        for i in scope:
            latex, fallback = _group_proof_statement_latex(steps[i].conclusion, scoped=model.root_index is None)
            if isinstance(latex, str) and fallback is None:
                body[i] = SimpleNamespace(statement_latex=latex)
        order = tuple(dict.fromkeys(reps[entry.step_index]
                                    for entry in project_narrative_order(model, allow_equal=False)
                                    if entry.step_index in scope))
        hidden, sentences = project_zero_transfer_chains(model, order, body)
    except (TypeError, ValueError, AttributeError):
        return lines, owners

    def parts(node):
        value = ctx.math_parts(node)
        return value[1:] if value is not None else None

    edits = []
    for first, (text, members) in sorted(groups.items()):
        if len(members) != 2 or set(members) & blocked:
            continue
        a, j = members
        transfer = match_zero_transfer(steps[j])
        if transfer is None:
            continue
        eq, witness = transfer
        if reps[locate(eq)] != a or not replayable_inference(eq.conclusion, eq):
            continue
        e, z, r = map(parts, (eq, witness, steps[j]))
        if None in (e, z, r) or e[1] != z[0] or z[1] != '0' or r != (e[0], '0'):
            continue
        terms = [e[0], e[1], '0']
        prefix, delimiter, formula = text.partition('$')
        if not delimiter or formula != ' = '.join(terms) + '$.' or len(set(terms)) != len(terms):
            continue
        last, terminal = first, j
        included = set(members)
        # Direct references of the seed stay attached to the merged row.
        seed_parents = {reps[p] for i in members for p in parents[i]}
        while last + 2 in groups and lines[last+1] == '':
            nxt = last + 2
            next_text, next_members = groups[nxt]
            if len(next_members) != 1 or section(first) != section(nxt):
                break
            k, = next_members
            if (k in root_reps or k in hypotheses or model.step_citation_numbers[k]
                    or consumers[terminal] != {k} or sentences.get(k) != next_text):
                break
            more = match_zero_transfer(steps[k])
            if more is None:
                break
            equality_node, zero_node = more
            h, p = reps[locate(equality_node)], reps[locate(zero_node)]
            if (p != terminal or h not in hidden or h in owners or h in root_reps or h in hypotheses
                    or h in included or consumers[h] != {k} or model.step_citation_numbers[h]
                    or not replayable_inference(equality_node.conclusion, equality_node)):
                break
            # No new unreported citation, hypothesis or prior conclusion may
            # enter through the hidden equality. Other direct predecessors must
            # remain visibly established before the seed row.
            external = {reps[q] for q in parents[h]}
            if any(steps[q].rule is ProofRule.GIVEN for q in external):
                break
            if any(q not in seed_parents for q in external & (root_reps | hypotheses)):
                break
            if any(q not in owners or owners[q][0] >= first for q in external - hypotheses):
                break
            u, v, w = map(parts, (equality_node, zero_node, steps[k]))
            if (None in (u, v, w) or u[1] != terms[0] or v != (terms[0], '0')
                    or w != (u[0], '0') or u[0] in terms
                    or next_text != '$' + ' = '.join((u[0], u[1], '0')) + '$.'):
                break
            terms.insert(0, u[0]); included.add(k)
            last, terminal = nxt, k
        if last != first:
            edits.append((first, last, prefix + '$' + ' = '.join(terms) + '$.'))
    result, mapped = lines, owners
    for first, last, text in reversed(edits):
        try:
            candidate, updated = ProjectionRows.merge_owned_interval(result, mapped, first, last+1, text)
        except ValueError:
            continue
        if len(roots) > 1 and not plan_owned_proof_sections(candidate, roots, parents, reps, updated):
            continue
        result, mapped = candidate, updated
    return result, mapped


def project_owned_root_equality_chains(lines, model, owners, *, protected=()):
    """Display verified terminal chains, retaining roots and earlier witnesses.

    Only adjacent, exclusively used, uncited intermediate equations may be
    merged into a root. The other premise stays visibly established. The
    common checked reason, typed endpoints, replay and ownership are required.
    """
    from phase178_r17r3_common_renderer.projection import ProjectionRows
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase183_r3b_proof_sections import plan_owned_proof_sections

    ctx = build_owned_equality_projection_context(lines, model, owners, protected=protected)
    if ctx is None:
        return lines, owners
    roots, steps, reps = ctx.roots, ctx.steps, ctx.representatives
    parents, consumers, groups = ctx.parents, ctx.consumers, ctx.groups
    hypotheses, blocked = ctx.hypotheses, ctx.blocked
    section = ctx.section
    locate, root_reps = ctx.locate, ctx.root_reps
    parts = ctx.math_parts

    edits = []
    for root in roots:
        j = reps[root]
        if j != root or j not in owners or len(owners[j]) != 2:
            continue
        step = steps[j]
        if step.rule is not ProofRule.INFERENCE or len(step.premises) != 2:
            continue
        reason = project_equality_reason(step)
        if not reason or not replayable_inference(step.conclusion, step):
            continue
        first, second = step.premises
        if is_transitivity(step.conclusion, first.conclusion, second.conclusion):
            # The left equation has already been proved. Merge the right
            # equation and the terminal transitivity inference.
            witness, absorbed = first, second
            chain = (first, second, step)
        else:
            transfer = match_zero_transfer(step)
            if transfer is None:
                continue
            absorbed, witness = transfer
            chain = (absorbed, witness, step)
        a, b = reps[locate(absorbed)], reps[locate(witness)]
        if (a in blocked or b in root_reps or a == b or a not in owners or b not in owners
                or len(owners[a]) != 2 or len(owners[b]) != 2
                or consumers[a] != {j}
                or steps[a].rule is not ProofRule.INFERENCE or steps[b].rule is not ProofRule.INFERENCE
                or not replayable_inference(absorbed.conclusion, absorbed)
                or not replayable_inference(witness.conclusion, witness)):
            continue
        # A root or absorbed row with source obligations is outside this
        # phase. Direct hypothesis and prior-root references remain computed
        # from all merged owners by the existing R4 projection.
        if any(model.step_citation_numbers[i] or any(p.rule is ProofRule.GIVEN for p in steps[i].premises)
               for i in (a, j)):
            continue
        pos, root_text = owners[j]
        at, absorbed_text = owners[a]
        before, witness_text = owners[b]
        if (at+2 != pos or lines[at+1] != '' or not before < at
                or section(before) != section(at) or section(at) != section(pos)
                or groups[at][1] != (a,) or groups[before][1] != (b,)
                or groups[pos][1] != (j,)):
            continue
        values = tuple(parts(node) for node in chain)
        if any(value is None for value in values):
            continue
        (left_math, left, middle), (right_math, middle2, right), (root_math, root_left, root_right) = values
        if (middle != middle2 or (left, right) != (root_left, root_right)
                or len({left, middle, right}) != 3 or root_text != reason + '$' + root_math + '$.'):
            continue
        absorbed_math, witness_math = (right_math, left_math) if witness is first and absorbed is second and equality(step.conclusion) else (left_math, right_math)
        if absorbed_text != '$' + absorbed_math + '$.' or not witness_text.endswith('$' + witness_math + '$.'):
            continue
        edits.append((at, pos, reason + '$' + ' = '.join((left, middle, right)) + '$.'))
    result, mapped = lines, owners
    for at, pos, text in sorted(edits, reverse=True):
        try:
            candidate, updated = ProjectionRows.merge_owned_interval(result, mapped, at, pos+1, text)
        except ValueError:
            continue
        if len(roots) > 1 and not plan_owned_proof_sections(candidate, roots, parents, reps, updated):
            continue
        result, mapped = candidate, updated
    return result, mapped


def project_owned_equality_chains(lines, model, owners, *, protected=()):
    """Run the same owned equality passes for every complete proof shape.

    Each pass validates the current graph, boundaries and ownership. No pass
    is selected by theorem name, group kind or number of conclusions.
    """
    for project in (project_owned_zero_transfer_chains,
                    extend_owned_zero_transfer_chains,
                    project_owned_root_equality_chains):
        lines, owners = project(lines, model, owners, protected=protected)
    return lines, owners


def _project_zero_chains(model, order, body_by_step, *, quantified):
    """Project checked zero transfers; rendered text is only a display guard."""
    from expression import Expression
    from phase168_r3_29_order_projection import project_scoped_step_representatives
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase169_r3k_narrative_projection import direct_premise_citation_numbers, is_zero_relation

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
        pair = match_zero_transfer(step, quantified=quantified)
        if pair is None:
            return None
        eq, zero = pair
        return reps[locate(eq)], reps[locate(zero)], eq, zero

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
