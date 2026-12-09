"""Elide duplicate verified zero-transport prose, never proof steps."""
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


def project_zero_composition_elision(before, lines, model, protected=frozenset()):
    """Select verified typed candidates, then check original unique line ownership.

    Only the same cited premise, same zero-transport rule, same typed map and
    ordered factors qualify. The later duplicate must feed a visibly retained
    verified right transport. Absorb the common base only if its exact formula
    is already in its own cited reference block and all its uses are covered.
    """
    from phase168_r3_27_typed_statement_projection import typed_sentence, zero_generator_sentence
    from phase178_r17r3_common_renderer.projection import graph_context
    from phase174_r3_r7_r9_composition_associativity.rule import typed_composition_factors
    from phase176_r3r10_right_zero_transport_isolated.rule import RULE_NAME, right_zero_transport_inputs
    from phase175_r3r9_lemma57_explicit_public import rule as lemma_rule, source as lemma_source
    from phase176_r3r56_cited_source_display_isolated.projection import source_citation
    from phase177_r17r4r1_prop25_suspension_elision.projection import replayed
    from phase178_r12r1_suspension_composition_display.projection import unique_body_anchor
    from proof import ProofRule

    if len(before) != len(lines):
        return lines, {}
    context = graph_context(before, model, with_dependencies=True)
    if context is None:
        return lines, {}
    scope, parents, boundary, users, citations, refs = context
    if before[:boundary + 1] != lines[:boundary + 1]:
        return lines, {}
    steps, numbers = model.steps, model.step_citation_numbers
    blocked = set(protected) | {model.root_index}
    def eligible(i):
        return i in scope and i not in blocked and not numbers[i]
    def transport(i):
        s = steps[i]
        if (not eligible(i) or s.rule is not ProofRule.INFERENCE
                or s.inference_rule is None or s.inference_rule.name != RULE_NAME
                or len(parents[i]) != 1):
            return False
        base = steps[parents[i][0]].conclusion
        return right_zero_transport_inputs(s.conclusion, base) == (base,) and replayed(s)
    # Select typed candidates before looking for any sentence ownership.
    transports = {i for i in scope if transport(i)}
    typed_candidates = []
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
                typed_candidates.append((earlier, later, child, base))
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
    # The base can be represented by the actual reference clause instead of
    # repeating it in the body. This is not inferred from citation text alone.
    if eligible(base) and users[base] == {earlier, later} and len(parents[base]) == 1:
        leaf, = parents[base]
        n, = refs[later]
        cite = citations[n]
        source = steps[leaf]
        base_step = steps[base]
        if (source.rule is ProofRule.GIVEN and not source.premises and numbers[leaf] == (n,)
                and leaf in cite.step_indices and base_step.rule is ProofRule.INFERENCE
                and replayed(base_step) and refs[base] == (n,)):
            formula = canonical(base)
            starts = [j for j, line in enumerate(lines[:boundary]) if line.startswith(f'**[R{n}] ')]
            if formula and len(starts) == 1:
                start, = starts
                end = next((j for j in range(start + 1, boundary) if lines[j].startswith('**[R')), boundary)
                hits = [j for j in range(boundary + 1, ep) if before[j] == tag + formula and lines[j] == tag + formula]
                # Older layout code already normalizes this particular base
                # sentence; permit its canonical anchor, but never a shared one.
                ref_formulas = {formula}
                # The existing source projector quotes the original unbraced
                # eta index. Accept that spelling only via its typed source
                # and registered assertion/reference pair, not text matching.
                if (base_step.inference_rule is not None
                        and base_step.inference_rule.name == lemma_rule.RULE_NAME
                        and lemma_rule.exact_lemma57_zero_image_goal(base_step.conclusion)
                        and source_citation(model, scope, leaf, lemma_source.TodaLemma57ExplicitNuPrimeZero(),
                                            lemma_source.ASSERTION_ID, lemma_source.REFERENCE_ID, 'Lemma 5.7') == cite):
                    ref_formulas.add('$' + lemma_source.PARTICULAR_CLAUSE + '$.')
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
