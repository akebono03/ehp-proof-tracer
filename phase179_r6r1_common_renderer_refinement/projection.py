"""Checked zero-inference display plans; never remove a proof node or citation."""
from phase168_r3_27_typed_statement_projection import group_tex, typed_sentence, zero_generator_sentence
from phase175_r3r9_lemma57_explicit_public import rule as lemma_rule, source as lemma_source
from phase176_r3r10_right_zero_transport_isolated.rule import RULE_NAME as TRANSPORT, right_zero_transport_inputs
from phase176_r3r56_cited_source_display_isolated.projection import source_citation
from phase177_r17r4r1_prop25_suspension_elision.projection import replayed
from phase178_r12r2_zero_composition_elision.projection import remove_owned_paragraphs, _reference_block
from phase178_r17r3_common_renderer.projection import graph_context, unique_body_line
from phase179_r5_zero_domain_image_isolated.rule import RULE_NAME as ZERO_DOMAIN, zero_domain_inputs
from proof import ProofRule


def _eligible(model, scope, blocked, index):
    step = model.steps[index]
    return (index in scope and index not in blocked and not model.step_citation_numbers[index]
            and step.rule is ProofRule.INFERENCE and step.inference_rule is not None
            and step.inference_rule.literature_reference is None)


def _bare_forms(step):
    return {value for value in (typed_sentence(step.conclusion, step), zero_generator_sentence(step))
            if isinstance(value, str) and value}


def _composite_zero_candidates(model, context, blocked):
    """Shared exact composite-zero witnesses, before any paragraph ownership check."""
    from phase175_r4r14r4_general_zero_transport.rule import RULE_NAME, composite_value_zero_inputs
    from phase174_r3_r7_r12_toda59_annihilator_source.rule import (
        RULE_NAME as ANNIHILATOR, annihilator_specialization_inputs,
    )
    from phase177_r17r6r1_suspension_composition_display.projection import match_composition_branch

    scope, parents, _, users, citations, _ = context
    steps, numbers = model.steps, model.step_citation_numbers
    for final in sorted(scope):
        step = steps[final]
        if (not _eligible(model, scope, blocked, final) or step.inference_rule.name != RULE_NAME
                or len(parents[final]) != 2 or not users[final]
                or not users[final] <= scope or not replayed(step)):
            continue
        image, relation = parents[final]
        if (not _eligible(model, scope, blocked, image) or not _eligible(model, scope, blocked, relation)
                or users[image] != {final} or users[relation] != {final}
                or composite_value_zero_inputs(step.conclusion, steps[image].conclusion)
                    != (steps[image].conclusion, steps[relation].conclusion)):
            continue
        match = match_composition_branch(model, image, allow_definition_only=True)
        if match is None:
            continue
        branch, leaves, factor_lines = match
        factors = parents[image]
        if (leaves or len(factors) != 2 or branch != {image, *factors}
                or not branch <= scope or branch & blocked
                or any(not _eligible(model, scope, blocked, i) or users[i] != {image} for i in factors)
                or any(parents[i] for i in factors)):
            continue
        zero = steps[relation]
        if (zero.inference_rule.name != ANNIHILATOR or len(parents[relation]) != 1
                or not replayed(zero)):
            continue
        leaf, = parents[relation]
        source = steps[leaf]
        ns = numbers[leaf]
        if (leaf not in scope or source.rule is not ProofRule.GIVEN or source.premises
                or len(ns) != 1 or type(ns[0]) is not int or ns[0] <= 0
                or leaf not in citations[ns[0]].step_indices
                or annihilator_specialization_inputs(zero.conclusion, (source.conclusion,))
                    != (source.conclusion,)):
            continue
        yield factors, image, leaf, relation, final, ns[0], factor_lines


def _right_zero_chains(model, context, blocked):
    """Shared maximal verified, exclusive right-zero chains in dependency order."""
    scope, parents, _, users, _, refs = context
    steps = model.steps

    def eligible(i):
        return _eligible(model, scope, blocked, i) and len(parents[i]) == 1

    def transport(i):
        step = steps[i]
        return (eligible(i) and step.inference_rule.name == TRANSPORT
                and right_zero_transport_inputs(step.conclusion, steps[parents[i][0]].conclusion)
                    == (steps[parents[i][0]].conclusion,) and replayed(step))

    for final in sorted(scope):
        if not transport(final) or not users[final] or any(transport(j) for j in users[final]):
            continue
        chain = [final]
        while transport(chain[-1]):
            child = chain[-1]
            parent, = parents[child]
            if (not eligible(parent) or users[parent] != {child}
                    or refs[parent] != refs[final]):
                break
            chain.append(parent)
        if (len(chain) < 3 or transport(chain[-1])
                or not all(transport(i) for i in chain[:-1])):
            continue
        yield tuple(reversed(chain))


def _cited_base_evidence(model, context, blocked, index):
    """Return the checked explicit clause, not a source guessed from its locator."""
    scope, parents, _, _, _, refs = context
    steps, numbers = model.steps, model.step_citation_numbers
    if (not _eligible(model, scope, blocked, index) or len(parents[index]) != 1
            or not replayed(steps[index])):
        return None
    step = steps[index]
    if (step.inference_rule.name != lemma_rule.RULE_NAME
            or not lemma_rule.exact_lemma57_zero_image_goal(step.conclusion)):
        return None
    leaf, = parents[index]
    cite = source_citation(model, scope, leaf, lemma_source.TodaLemma57ExplicitNuPrimeZero(),
                           lemma_source.ASSERTION_ID, lemma_source.REFERENCE_ID, 'Lemma 5.7')
    if cite is None or refs[index] != (cite.number,) or numbers[leaf] != (cite.number,):
        return None
    return cite, '$' + lemma_source.PARTICULAR_CLAUSE + '$.'


def project_typed_zero_inference_elision_indices(lines, model, order, *, suppressed,
                                                protected, specialization_evidence, body_by_step):
    """Omit typed witnesses before emission; reuse the verified graph and citation policies.

    The checked candidate is an existing composite-zero branch or a maximal
    exclusive transport chain. Unknown display paths and ambiguous owners
    fail closed. No trial narrative, postprocessor, or coordinate is consulted.
    """
    from phase168_r3_27_typed_statement_projection import (
        project_toda45_specialization_citation_numbers, project_stable_eta_notation_transition,
    )
    from phase169_r3k_narrative_projection import (
        project_compact_reason_citation_numbers, project_generator_order_reason,
    )
    from phase176_r3r55_equality_display_isolated.projection import project_zero_reason, project_equality_reason
    from phase178_r12r1_suspension_composition_display.projection import _verified_zero_suspension_sentence
    from phase176_r3r27r1_toda55_quadruple_isolated import source as quad

    context = graph_context(lines, model, with_dependencies=True)
    if context is None or '□' in lines:
        return frozenset()
    scope, _, boundary, users, _, refs = context
    steps = model.steps
    order = tuple(order)
    if (any(type(i) is not int for i in order) or len(order) != len(set(order))
            or not set(order) <= scope):
        return frozenset()
    blocked = set(protected) | set(model.hypothesis_indices) | {model.root_index}
    occupied = blocked | set(suppressed)
    visible = set(order) - occupied
    try:
        composites = tuple(_composite_zero_candidates(model, context, occupied))
        chains = tuple(_right_zero_chains(model, context, occupied))
        if not composites and not chains:
            return frozenset()
        forms = tuple(_bare_forms(step) for step in steps)

        def ordinary(i, sentence, expected_refs, *, zero=False, explicit=False):
            if i not in visible or not sentence or sentence not in forms[i]:
                return False
            if any(j != i and forms[i].intersection(other) for j, other in enumerate(forms)):
                return False
            step = steps[i]
            old = typed_sentence(step.conclusion, step)
            if (not old or '\n' in old or '\r' in old
                    or project_toda45_specialization_citation_numbers(model, i)
                    or project_stable_eta_notation_transition(model, i)
                    or project_zero_reason(step) or project_equality_reason(step)
                    or project_generator_order_reason(step)):
                return False
            if (tuple(specialization_evidence[i][0] or project_compact_reason_citation_numbers(model, step))
                    != expected_refs or refs[i] != expected_refs):
                return False
            if zero:
                # Same mathematical zero-equation policy as the ordinary emitter.
                # The explicit cited clause is normalized by the existing source layout.
                return (_verified_zero_suspension_sentence(step, old) == sentence
                        or (explicit and zero_generator_sentence(step) == sentence))
            return old == sentence

        def adjacent(indices, silent=(), pending=frozenset()):
            if not set(indices) <= visible - pending or not set(silent) <= set(order) - occupied - pending:
                return False
            start, end = order.index(indices[0]), order.index(indices[-1])
            interval = order[start:end+1]
            # Permit only known non-emitting nodes and already certified omissions.
            return (not set(interval) & blocked and tuple(i for i in interval
                    if i not in suppressed and i not in silent) == tuple(indices))

        composite_plans = []
        for factors, image, leaf, relation, final, number, factor_lines in composites:
            indices = (*factors, relation, final)
            block = _reference_block(lines, boundary, number)
            if (block is None or not any(line.strip() for line in lines[block[0]+1:block[1]])
                    or not adjacent(indices, (image, leaf))
                    or any(forms[i] or i in body_by_step for i in (image, leaf))):
                continue
            if (not all(ordinary(i, text, ()) for i, text in zip(factors, factor_lines))
                    or not ordinary(relation, typed_sentence(steps[relation].conclusion, steps[relation]), (number,))
                    or not ordinary(final, zero_generator_sentence(steps[final]), (number,), zero=True)):
                continue
            composite_plans.append((set(indices[:-1]), set(indices) | {image, leaf}))
        # Preserve the historical single unambiguous composite plan contract.
        hidden, reserved = set(), set()
        if len(composite_plans) == 1:
            hidden, reserved = composite_plans[0]
        # A coupled citation/quadruple layout has a distinct ownership policy.
        # Its migration is outside this phase; do not compete for its premises.
        if any(getattr(steps[i].inference_rule, 'name', None) == quad.RULE_NAME for i in scope):
            return frozenset(hidden)
        for chain in chains:
            if set(chain) & reserved or not adjacent(chain, pending=hidden) or not users[chain[-1]] <= scope:
                continue
            ns = refs[chain[-1]]
            if len(ns) != 1:
                continue
            block = _reference_block(lines, boundary, ns[0])
            if block is None:
                continue
            evidence = _cited_base_evidence(model, context, occupied, chain[0])
            if not all(ordinary(i, zero_generator_sentence(steps[i]), ns, zero=True,
                                explicit=i == chain[0] and evidence is not None) for i in chain):
                continue
            omit = chain[1:-1]
            if evidence is not None:
                cite, clause = evidence
                start, end = block
                if (cite.number == ns[0] and (clause in lines[start+1:end]
                        or zero_generator_sentence(steps[chain[0]]) in lines[start+1:end]
                        or lines[start] == f'**[R{cite.number}] {cite.reference.locator}.**')):
                    # The existing registered source projection inserts this exact clause.
                    omit = chain[:-1]
            hidden.update(omit)
            reserved.update(chain)
        return frozenset(hidden)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        return frozenset()


def project_cited_composite_zero(lines, model, protected=frozenset()):
    """Historical paragraph API; reuse the exact typed composite candidates."""
    if lines.count('□') != 1:
        return lines
    context = graph_context(lines, model, with_dependencies=True)
    if context is None:
        return lines
    _, _, boundary, _, _, _ = context
    end = lines.index('□')
    if boundary >= end:
        return lines
    steps = model.steps
    blocked = set(protected) | {model.root_index}
    typed_candidates = tuple(_composite_zero_candidates(model, context, blocked))
    if not typed_candidates:
        return lines
    forms = tuple(_bare_forms(step) for step in steps)

    def owned(i, sentence, bare):
        if bare not in forms[i] or any(j != i and bare in values for j, values in enumerate(forms)):
            return None
        pos = unique_body_line(lines, boundary, sentence)
        return pos if pos is not None and pos < end else None

    candidates = []
    for factors, _, _, relation, final, number, factor_lines in typed_candidates:
        if _reference_block(lines, boundary, number) is None:
            continue
        tag = f'[R{number}]より, '
        relation_text = typed_sentence(steps[relation].conclusion, steps[relation])
        final_text = zero_generator_sentence(steps[final])
        if not relation_text or not final_text:
            continue
        positions = [owned(i, text, text) for i, text in zip(factors, factor_lines)]
        positions += [owned(relation, tag + relation_text, relation_text),
                      owned(final, tag + final_text, final_text)]
        if any(p is None for p in positions) or positions != sorted(set(positions)):
            continue
        if any(lines[p].strip() for p in range(positions[0], positions[-1]) if p not in positions):
            continue
        if any(p + 1 >= end or lines[p + 1] != '' for p in positions[:-1]):
            continue
        candidates.append(tuple(positions[:-1]))
    if len(candidates) != 1:
        return lines
    return remove_owned_paragraphs(lines, boundary, candidates[0])


def _zero_reason_forms(model, context, index):
    """Exact ordinary and canonical spellings, including the zero-group GIVEN."""
    from homotopy_groups import TodaPrimaryGroupZeroStatement

    step = model.steps[index]
    bare = _bare_forms(step)
    if type(step.conclusion) is TodaPrimaryGroupZeroStatement:
        group = group_tex(step.conclusion.group)
        if group:
            bare = {x for x in (zero_generator_sentence(step), '$' + group + ' = 0$.') if x}
    refs = context[5][index]
    if len(refs) == 1:
        bare |= {f'[R{refs[0]}]より, ' + x for x in tuple(bare)}
    return bare


def _zero_domain_evidence(model, context, blocked, index):
    """Shared typed rule, actual cited premise and exact display evidence."""
    scope, parents, _, _, citations, refs = context
    steps, numbers = model.steps, model.step_citation_numbers
    if (not _eligible(model, scope, blocked, index) or len(parents[index]) != 1
            or steps[index].inference_rule.name != ZERO_DOMAIN):
        return None
    parent, = parents[index]
    premise, step = steps[parent], steps[index]
    ns = refs[index]
    if (parent in blocked or premise.rule is not ProofRule.GIVEN or premise.premises
            or len(ns) != 1 or numbers[parent] != ns or parent not in citations[ns[0]].step_indices
            or zero_domain_inputs(step.conclusion) != (premise.conclusion,) or not replayed(step)):
        return None
    group = group_tex(premise.conclusion.group)
    sentence = typed_sentence(step.conclusion, step)
    if not group or not sentence:
        return None
    tag = f'[R{ns[0]}]より, '
    return parent, ns[0], tag, tag + '$' + group + ' = 0$.', sentence


def project_zero_domain_reason(model, index, sentence, prefix, reason, context,
                               *, protected=frozenset(), suppressed=frozenset(), lines=()):
    """Select the ordinary reason before emission, never edit emitted prose.

    The given must already be the last emitted paragraph and both typed
    owners must be unique. The historical paragraph API shares the same
    mathematical evidence but is not invoked here.
    """
    if (context is None or reason or index not in context[0]
            or getattr(model.steps[index].inference_rule, 'name', None) != ZERO_DOMAIN):
        return None
    blocked = set(protected) | set(suppressed) | set(model.hypothesis_indices) | {model.root_index}
    try:
        evidence = _zero_domain_evidence(model, context, blocked, index)
        if evidence is None:
            return None
        parent, number, tag, previous, expected = evidence
        boundary = context[2]
        if (prefix != tag or sentence != expected or '\n' in sentence or '\r' in sentence
                or len(lines) <= boundary + 2 or list(lines[-2:]) != [previous, '']
                or _reference_block(lines, boundary, number) is None
                or unique_body_line(lines, boundary, previous) != len(lines) - 2
                or tag + sentence in lines[boundary + 1:]
                or 'よって, ' + sentence in lines[boundary + 1:]):
            return None
        forms = tuple(_zero_reason_forms(model, context, j) for j in range(len(model.steps)))
        for owner, text in ((parent, previous), (index, tag + sentence)):
            if text not in forms[owner] or any(j != owner and text in other for j, other in enumerate(forms)):
                return None
        return 'よって, '
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        return None


def project_zero_reason_lines(lines, model, protected=frozenset(), *, elide=True):
    """Explain zero domains; historical callers may still request paragraph elision."""
    if elide:
        lines = project_cited_composite_zero(lines, model, protected)
    context = graph_context(lines, model, with_dependencies=True)
    if context is None:
        return lines
    scope, parents, boundary, _, citations, refs = context
    steps, numbers = model.steps, model.step_citation_numbers
    names = (TRANSPORT, ZERO_DOMAIN) if elide else (ZERO_DOMAIN,)
    if not any(steps[i].inference_rule is not None and steps[i].inference_rule.name in names for i in scope):
        return lines
    blocked = set(protected) | {model.root_index}

    forms = [_zero_reason_forms(model, context, i) for i in range(len(steps))]

    def owned(i, sentence):
        if not sentence or sentence not in forms[i]:
            return None
        if any(j != i and sentence in other for j, other in enumerate(forms)):
            return None
        return unique_body_line(lines, boundary, sentence)

    def tagged(i):
        ns = refs[i]
        formula = zero_generator_sentence(steps[i])
        return f'[R{ns[0]}]より, ' + formula if len(ns) == 1 and formula is not None else None

    remove, replacements = set(), {}
    if elide:
        for chain in _right_zero_chains(model, context, blocked):
            positions = [owned(i, tagged(i)) for i in chain]
            if any(p is None for p in positions) or positions != sorted(set(positions)):
                continue
            if any(line.strip() and j not in positions
                   for j, line in enumerate(lines[positions[0]:positions[-1] + 1], positions[0])):
                continue
            hidden = positions[1:-1]
            evidence = _cited_base_evidence(model, context, blocked, chain[0])
            if evidence is not None:
                cite, clause = evidence
                block = _reference_block(lines, boundary, cite.number)
                if block is not None and any(line in {zero_generator_sentence(steps[chain[0]]), clause}
                                            for line in lines[block[0]+1:block[1]]):
                    hidden = positions[:-1]
            if any(p in remove or p + 1 >= len(lines) or lines[p + 1] != '' for p in hidden):
                continue
            remove.update(hidden)

    for i in sorted(scope):
        evidence = _zero_domain_evidence(model, context, blocked, i)
        if evidence is None:
            continue
        parent, _, tag, previous_text, sentence = evidence
        previous = owned(parent, previous_text)
        pos = owned(i, tag + sentence)
        if (previous is None or pos is None or previous >= pos
                or any(line.strip() for line in lines[previous + 1:pos])):
            continue
        replacements[pos] = 'よって, ' + sentence
    output = list(lines)
    for pos, value in replacements.items():
        output[pos] = value
    return remove_owned_paragraphs(output, boundary, sorted(remove)) if elide else output
