"""Elide duplicate verified zero-transport displays, never proof steps."""
from __future__ import annotations


def remove_owned_paragraphs(lines, boundary, positions):
    """Remove only certified body paragraphs and their single blank separator."""
    positions = tuple(positions)
    if (len(set(positions)) != len(positions)
            or any(type(p) is not int or not boundary < p < len(lines) - 1
                   or not lines[p].strip() or lines[p + 1] != '' for p in positions)):
        return lines
    output = list(lines)
    for p in sorted(positions, reverse=True):
        del output[p:p + 2]
    return output


def typed_zero_duplicate_candidates(model, context, protected):
    """Shared typed selection; no sentence ownership or rendering here."""
    from phase174_r3_r7_r9_composition_associativity.rule import typed_composition_factors
    from phase176_r3r10_right_zero_transport_isolated.rule import RULE_NAME, right_zero_transport_inputs
    from phase177_r17r4r1_prop25_suspension_elision.projection import replayed
    from proof import ProofRule

    scope, parents, _, users, _, refs = context
    steps, numbers = model.steps, model.step_citation_numbers
    blocked = set(protected) | {model.root_index}

    def transport(i):
        s = steps[i]
        if (i not in scope or i in blocked or numbers[i]
                or s.rule is not ProofRule.INFERENCE
                or s.inference_rule is None or s.inference_rule.name != RULE_NAME
                or len(parents[i]) != 1):
            return False
        base = steps[parents[i][0]].conclusion
        return right_zero_transport_inputs(s.conclusion, base) == (base,) and replayed(s)

    transports = {i for i in scope if transport(i)}
    candidates = []
    for later in sorted(transports):
        if len(refs[later]) != 1 or len(users[later]) != 1:
            continue
        base, = parents[later]
        child, = users[later]
        if child not in transports or parents[child] != (later,) or refs[child] != refs[later]:
            continue
        later_value = steps[later].conclusion
        for earlier in sorted(users[base] & transports):
            if (earlier >= later or parents[earlier] != (base,) or not users[earlier]
                    or not users[earlier] <= scope or refs[earlier] != refs[later]
                    or steps[earlier].inference_rule.literature_reference != steps[later].inference_rule.literature_reference):
                continue
            value = steps[earlier].conclusion
            if (value.map == later_value.map and value.target_generator == later_value.target_generator
                    and value.source_generator != later_value.source_generator
                    and typed_composition_factors(value.source_generator) == typed_composition_factors(later_value.source_generator)):
                candidates.append((earlier, later, child, base))
    return tuple(candidates)


def _base_reference_evidence(model, context, candidate, protected):
    """Find the actual exclusive, replayed base and its cited clause spellings."""
    from phase168_r3_27_typed_statement_projection import zero_generator_sentence
    from phase175_r3r9_lemma57_explicit_public import rule as lemma_rule, source as lemma_source
    from phase176_r3r56_cited_source_display_isolated.projection import source_citation
    from phase177_r17r4r1_prop25_suspension_elision.projection import replayed
    from proof import ProofRule

    scope, parents, _, users, citations, refs = context
    steps, numbers = model.steps, model.step_citation_numbers
    earlier, later, _, base = candidate
    if (base not in scope or base in protected or base == model.root_index
            or numbers[base] or users[base] != {earlier, later}
            or len(parents[base]) != 1):
        return None
    leaf, = parents[base]
    n, = refs[later]
    cite = citations[n]
    source, base_step = steps[leaf], steps[base]
    if (source.rule is not ProofRule.GIVEN or source.premises or numbers[leaf] != (n,)
            or leaf not in cite.step_indices or base_step.rule is not ProofRule.INFERENCE
            or not replayed(base_step) or refs[base] != (n,)):
        return None
    formula = zero_generator_sentence(base_step, require_typed_factors=True)
    if not formula:
        return None
    explicit_clause = None
    if (base_step.inference_rule is not None
            and base_step.inference_rule.name == lemma_rule.RULE_NAME
            and lemma_rule.exact_lemma57_zero_image_goal(base_step.conclusion)
            and source_citation(model, scope, leaf, lemma_source.TodaLemma57ExplicitNuPrimeZero(),
                                lemma_source.ASSERTION_ID, lemma_source.REFERENCE_ID, 'Lemma 5.7') == cite):
        explicit_clause = '$' + lemma_source.PARTICULAR_CLAUSE + '$.'
    return cite, formula, explicit_clause


def _reference_block(lines, boundary, number):
    starts = [j for j, line in enumerate(lines[:boundary]) if line.startswith(f'**[R{number}] ')]
    if len(starts) != 1:
        return None
    start, = starts
    end = next((j for j in range(start + 1, boundary) if lines[j].startswith('**[R')), boundary)
    return start, end


def project_typed_zero_elision_indices(lines, model, order, *, suppressed, protected, specialization_evidence):
    """Plan omission before body emission, using only checked typed display evidence.

    This deliberately supports the existing single-root zero-transport display
    contract, not arbitrary equal LaTeX. The old paragraph projector is not
    called, and no complete candidate narrative is produced here.
    """
    from phase168_r3_27_typed_statement_projection import (
        typed_sentence, zero_generator_sentence, project_toda45_specialization_citation_numbers,
    )
    from phase169_r3k_narrative_projection import project_compact_reason_citation_numbers
    from phase178_r17r3_common_renderer.projection import graph_context
    from phase177_r17r4r1_prop25_suspension_elision.projection import replayed
    from phase165_r14_r6_generic_iso import GeneratorImage
    from expression import Composition, Zero
    from homotopy_groups import TodaSuspensionMap
    from proof import ProofRule

    context = graph_context(lines, model, with_dependencies=True)
    if context is None:
        return frozenset()
    scope, parents, boundary, users, citations, refs = context
    steps, numbers = model.steps, model.step_citation_numbers
    blocked = set(protected) | set(model.hypothesis_indices) | {model.root_index}
    order = tuple(order)
    visible = set(order) - set(suppressed) - blocked
    if len(set(order)) != len(order):
        return frozenset()
    try:
        # Check ambiguity before considering any existing presentation veto.
        candidates = typed_zero_duplicate_candidates(model, context, frozenset())
        if len(candidates) != 1:
            return frozenset()
        candidate, = candidates
        earlier, later, child, base = candidate
        indices = (base, earlier, later, child)
        if (not set(indices) <= visible or not set(indices) <= scope
                or [order.index(i) for i in indices] != sorted(order.index(i) for i in indices)
                or any(not users[i] or not users[i] <= scope for i in (earlier, later, child))
                or any(steps[i].rule is not ProofRule.INFERENCE or numbers[i]
                       or refs[i] != refs[later] for i in indices)
                or not replayed(steps[base])):
            return frozenset()
        n, = refs[later]
        cite = citations[n]
        # A concrete citation must be visible and must own all of the actual
        # GIVEN ancestors. This is independent of the rendered source tag.
        block = _reference_block(lines, boundary, n)
        if block is None:
            return frozenset()
        # All four are ordinary one-premise GeneratorImage statements in the
        # existing emission path (no exactness/summary/chain substitutions).
        if any(type(steps[i].conclusion) is not GeneratorImage
               or type(steps[i].conclusion.map) is not TodaSuspensionMap
               or type(steps[i].conclusion.source_generator) is not Composition
               or type(steps[i].conclusion.target_generator) is not Zero
               or len(parents[i]) != 1 for i in indices):
            return frozenset()
        for i in indices:
            # These are the exact existing citation policies, not a unique
            # ancestor fallback. In particular the retained steps must carry
            # the same actual citation when they reach ordinary emission.
            if project_toda45_specialization_citation_numbers(model, i):
                return frozenset()
            specialization = specialization_evidence[i][0]
            evidence = specialization or project_compact_reason_citation_numbers(model, steps[i])
            if tuple(evidence) != (n,):
                return frozenset()
        old = tuple(typed_sentence(s.conclusion, s) for s in steps)
        canonical = tuple(zero_generator_sentence(s, require_typed_factors=True) for s in steps)
        if (any(not old[i] or not old[i].startswith('$E(') or not old[i].endswith(')=0$.')
                or not canonical[i] or old.count(old[i]) != 1 for i in indices)
                or old[earlier] == old[later]
                or old[earlier] == canonical[earlier] or old[later] == canonical[later]
                or canonical[earlier] != canonical[later]
                or canonical.count(canonical[later]) != 2
                or canonical.count(canonical[child]) != 1
                or any(j not in indices and old[j] in (canonical[earlier], canonical[child])
                       for j in range(len(steps)))):
            return frozenset()
        # The duplicate has exactly one consuming transport and an independent
        # retained sibling. It need not be emitted merely to be deleted.
        hidden = {later}
        evidence = _base_reference_evidence(model, context, candidate, blocked)
        if (evidence is not None and canonical.count(canonical[base]) == 1
                and all(j == base or old[j] != canonical[base] for j in range(len(steps)))):
            reference, formula, explicit_clause = evidence
            start, end = block
            clauses = {formula, explicit_clause} - {None}
            # The explicit registered clause is an existing reference plan:
            # project_cited_sources inserts it into this exact header even
            # when the body contains no base sentence. Never infer a clause
            # from the locator alone. The audit checks the final actual block.
            existing_clause = bool(clauses.intersection(lines[start + 1:end]))
            guaranteed_clause = (explicit_clause is not None
                                 and lines[start] == f'**[R{reference.number}] {reference.reference.locator}.**')
            if existing_clause or guaranteed_clause:
                hidden.add(base)
        return frozenset(hidden)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError):
        # A display-only optimization must not claim a partially checked plan.
        return frozenset()


def project_zero_composition_elision(before, lines, model, protected=frozenset()):
    """Historical API: typed candidates followed by unique line ownership.

    The production renderer now uses project_typed_zero_elision_indices.
    This compatibility function retains the original post-normalization
    ownership contract for historical tests and audits.
    """
    from phase168_r3_27_typed_statement_projection import typed_sentence, zero_generator_sentence
    from phase178_r17r3_common_renderer.projection import graph_context
    from phase178_r12r1_suspension_composition_display.projection import unique_body_anchor

    if len(before) != len(lines):
        return lines, {}
    context = graph_context(before, model, with_dependencies=True)
    if context is None:
        return lines, {}
    scope, _, boundary, _, _, refs = context
    if before[:boundary + 1] != lines[:boundary + 1]:
        return lines, {}
    steps = model.steps
    typed_candidates = typed_zero_duplicate_candidates(model, context, protected)
    if not typed_candidates:
        return lines, {}

    def canonical(i):
        return zero_generator_sentence(steps[i], require_typed_factors=True)
    positions = [unique_body_anchor(before, boundary, typed_sentence(s.conclusion, s), refs[i])
                 for i, s in enumerate(steps)]
    def owned(i):
        pos = positions[i]
        return pos if pos is not None and positions.count(pos) == 1 else None
    candidates = []
    for earlier, later, child, base in typed_candidates:
        ep, lp, cp = (owned(i) for i in (earlier, later, child))
        if None in (ep, lp, cp) or not ep < lp < cp:
            continue
        tag = f'[R{refs[later][0]}]より, '
        formula, child_formula = canonical(later), canonical(child)
        if (not formula or not child_formula or before[ep] == lines[ep]
                or before[lp] == lines[lp] or before[ep] == before[lp]
                or lines[ep] != tag + formula or lines[lp] != tag + formula
                or lines[cp] != tag + child_formula or canonical(earlier) != formula):
            continue
        if [p for p in range(boundary + 1, len(lines)) if lines[p] == tag + formula] == [ep, lp]:
            candidates.append((earlier, later, child, base, ep, lp, tag))
    if len(candidates) != 1:
        return lines, {}
    earlier, later, child, base, ep, lp, tag = candidates[0]
    remove = [lp]
    base_removed = False
    evidence = _base_reference_evidence(model, context, (earlier, later, child, base), protected)
    if evidence is not None:
        cite, formula, explicit_clause = evidence
        block = _reference_block(lines, boundary, cite.number)
        if block is not None:
            start, end = block
            hits = [j for j in range(boundary + 1, ep) if before[j] == tag + formula and lines[j] == tag + formula]
            ref_formulas = {formula, explicit_clause} - {None}
            if len(hits) == 1 and ref_formulas.intersection(lines[start + 1:end]):
                bp, = hits
                if (positions.count(bp) == int(positions[base] == bp) and owned(base) in (None, bp)
                        and all(j == base or canonical(j) != formula for j in scope)):
                    remove.append(bp)
                    base_removed = True
    output = remove_owned_paragraphs(lines, boundary, remove)
    if output == lines:
        return lines, {}
    return output, {'retained_index': earlier, 'duplicate_index': later,
                    'consumer_index': child, 'base_index': base,
                    'base_display_absorbed': base_removed,
                    'removed_positions': sorted(remove),
                    'removed_sentences': [lines[p] for p in sorted(remove)]}
