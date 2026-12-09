"""Normalize verified zero suspension composition notation without elision."""
from __future__ import annotations


def unique_body_anchor(lines, boundary, sentence, numbers):
    if not sentence:
        return None
    candidates = {sentence}
    if len(numbers) == 1:
        candidates.add(f'[R{numbers[0]}]より, ' + sentence)
    matches = [i for i in range(boundary + 1, len(lines)) if lines[i] in candidates]
    return matches[0] if len(matches) == 1 else None


def project_owned_lines(lines, boundary, rows):
    """Replace only a uniquely owned body line, preserving its exact source tag."""
    output = list(lines)
    owners = {}
    for index, pos, old, new, numbers in rows:
        if pos is not None:
            owners.setdefault(pos, []).append(index)
    for index, pos, old, new, numbers in rows:
        if (pos is None or not boundary < pos < len(lines)
                or len(owners[pos]) != 1 or not old or not new or old == new):
            continue
        if lines[pos] == old:
            output[pos] = new
        elif len(numbers) == 1 and lines[pos] == f'[R{numbers[0]}]より, ' + old:
            output[pos] = f'[R{numbers[0]}]より, ' + new
    return output


def _verified_zero_suspension_sentence(step, old):
    """Shared mathematical guards for a verified composite zero suspension."""
    from expression import Composition, Zero
    from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
    from phase165_r14_r6_generic_iso import GeneratorImage
    from phase168_r3_27_typed_statement_projection import zero_generator_sentence
    from phase174_r3_r7_r7_composite_zero_audit.rule import expression_endpoints
    from phase174_r3_r7_r9_composition_associativity.rule import typed_composition_factors
    from phase177_r17r4r1_prop25_suspension_elision.projection import replayed
    from proof import ProofRule

    value = step.conclusion
    if (step.rule is not ProofRule.INFERENCE or type(value) is not GeneratorImage
            or type(value.map) is not TodaSuspensionMap or type(value.target_generator) is not Zero
            or type(value.source_generator) is not Composition
            or not old or not old.startswith('$E(') or not old.endswith(')=0$.')):
        return None
    domain, target = value.map.source_group, value.map.target_group
    factors = typed_composition_factors(value.source_generator)
    if (type(domain) is not TodaPrimaryGroup or type(target) is not TodaPrimaryGroup
            or type(domain.group_dimension) is not int or type(domain.sphere_dimension) is not int
            or factors is None or len(factors) < 2
            or expression_endpoints(value.source_generator) != (domain.group_dimension, domain.sphere_dimension)
            or target != TodaPrimaryGroup(domain.group_dimension + 1, domain.sphere_dimension + 1)
            or not replayed(step)):
        return None
    return zero_generator_sentence(step, require_typed_factors=True)


def project_zero_equation_sentence(model, index, sentence, prefix, reason, context,
                                   *, protected=frozenset(), suppressed=frozenset(), lines=()):
    """Project an emitted typed zero equation without changing its citation or reason.

    Keep the original form for the earlier cited-clause and coupled citation
    premise/quadruple projector until that historical contract is migrated.
    """
    from phase168_r3_27_typed_statement_projection import typed_sentence
    from phase175_r3r9_lemma57_explicit_public.rule import RULE_NAME as CLAUSE, exact_lemma57_zero_image_goal
    from phase176_r3r10_right_zero_transport_isolated.rule import RULE_NAME as TRANSPORT, right_zero_transport_inputs
    from phase176_r3r27r1_toda55_quadruple_isolated import source as quad
    from phase177_r17r4r1_prop25_suspension_elision.projection import replayed
    from proof import ProofRule

    if (context is None or reason or index in protected or index in suppressed
            or index == model.root_index or model.step_citation_numbers[index]):
        return None
    scope, parents, boundary, _, _, refs = context
    if index not in scope:
        return None
    steps = model.steps
    step = steps[index]
    new = _verified_zero_suspension_sentence(step, sentence)
    if not new or new == sentence or typed_sentence(step.conclusion, step) != sentence:
        return None
    if prefix and (len(refs[index]) != 1 or prefix != f'[R{refs[index][0]}]より, '):
        return None
    emitted = prefix + sentence
    if emitted in lines[boundary + 1:]:
        return None
    for j, other in enumerate(steps):
        if j == index:
            continue
        old = typed_sentence(other.conclusion, other)
        if old and (old == emitted or len(refs[j]) == 1 and f'[R{refs[j][0]}]より, ' + old == emitted):
            return None

    def explicit_clause(s):
        return (s.rule is ProofRule.INFERENCE and s.inference_rule is not None
                and s.inference_rule.name == CLAUSE and exact_lemma57_zero_image_goal(s.conclusion)
                and replayed(s))

    # The cited-clause formatter already owns this equation.
    if explicit_clause(step):
        return None
    # The coupled historical citation elision requires the unnormalized direct
    # transport line as well as a proved quadruple specialization. Reserve
    # this typed candidate conservatively, even when later layout prevents
    # that elision. No group coordinates or output-derived step IDs are used.
    if step.inference_rule.name == TRANSPORT and len(parents[index]) == 1:
        base, = parents[index]
        if (base not in suppressed and explicit_clause(steps[base])
                and right_zero_transport_inputs(step.conclusion, steps[base].conclusion) == (steps[base].conclusion,)
                and any(steps[j].rule is ProofRule.INFERENCE
                        and steps[j].inference_rule is not None
                        and steps[j].inference_rule.name == quad.RULE_NAME
                        and quad.quadruple_inputs(steps[j].conclusion) == tuple(p.conclusion for p in steps[j].premises)
                        and replayed(steps[j]) for j in scope)):
            return None
    return new


def project_zero_suspension_composition(lines, model, protected=frozenset()):
    """Use typed proof ancestry; do not remove any sentence, step or reference."""
    from phase168_r3_27_typed_statement_projection import typed_sentence
    from phase178_r17r3_common_renderer.projection import graph_context

    context = graph_context(lines, model, with_dependencies=True)
    if context is None:
        return lines
    scope, _, boundary, _, _, given_refs = context
    steps, numbers = model.steps, model.step_citation_numbers
    rows = []
    for i, step in enumerate(steps):
        value = step.conclusion
        refs = given_refs[i]
        old = typed_sentence(value, step)
        pos = unique_body_anchor(lines, boundary, old, refs)
        new = None
        if (pos is not None and i in scope and i != model.root_index and i not in protected
                and not numbers[i]):
            new = _verified_zero_suspension_sentence(step, old)
        rows.append((i, pos, old, new, refs))
    return project_owned_lines(lines, boundary, rows)
