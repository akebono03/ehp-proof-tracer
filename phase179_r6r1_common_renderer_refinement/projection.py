"""Display-only compression of verified right-zero chains and zero-domain reasoning."""
from expression import Composition, Zero
from homotopy_groups import TodaSuspensionMap
from phase165_r14_r6_generic_iso import GeneratorImage
from phase168_r3_27_typed_statement_projection import group_tex, typed_sentence
from phase175_r3r9_lemma57_explicit_public import rule as lemma_rule, source as lemma_source
from phase176_r3r10_right_zero_transport_isolated.rule import RULE_NAME as TRANSPORT, right_zero_transport_inputs
from phase176_r3r56_cited_source_display_isolated.projection import source_citation
from phase177_r17r4r1_prop25_suspension_elision.projection import replayed
from phase178_r12r2_zero_composition_elision.projection import remove_owned_paragraphs
from phase178_r17r3_common_renderer.projection import graph_context, unique_body_line
from phase179_r5_zero_domain_image_isolated.rule import RULE_NAME as ZERO_DOMAIN, zero_domain_inputs
from proof import ProofRule
from toda_human_readable_renderer import render_toda_public_group_generator_latex


def zero_generator_sentence(step):
    """Use the same normalized notation as the existing R12R1 projector."""
    value = step.conclusion
    if (type(value) is not GeneratorImage or type(value.map) is not TodaSuspensionMap
            or type(value.target_generator) is not Zero
            or type(value.source_generator) is not Composition):
        return None
    try:
        latex = render_toda_public_group_generator_latex(value.source_generator)
    except (TypeError, ValueError):
        return None
    if not latex or '\n' in latex or '\r' in latex:
        return None
    return '$E(' + latex + ')=0$.'


def project_zero_reason_lines(lines, model, protected=frozenset()):
    """Hide only exclusive, replayed transport premises and explain zero domains.

    This operates after the existing duplicate-composition projector. A complete
    model, unique typed ownership, unchanged citation ancestry and visible
    retained conclusions are mandatory. It never changes ProofSteps or sources.
    """
    context = graph_context(lines, model)
    if context is None:
        return lines
    scope, parents, boundary = context
    steps, numbers = model.steps, model.step_citation_numbers
    citations = {c.number: c for c in model.citations}
    if len(citations) != len(model.citations) or any(n not in citations for ns in numbers for n in ns):
        return lines
    if not any(steps[i].inference_rule is not None
               and steps[i].inference_rule.name in (TRANSPORT, ZERO_DOMAIN) for i in scope):
        return lines
    blocked = set(protected) | {model.root_index}
    ancestors, users = [], [set() for _ in steps]
    for i, ps in enumerate(parents):
        nodes = {i}
        for p in ps:
            nodes.update(ancestors[p])
            users[p].add(i)
        ancestors.append(nodes)

    def refs(i):
        return tuple(sorted({n for j in ancestors[i] if steps[j].rule is ProofRule.GIVEN for n in numbers[j]}))

    def eligible(i):
        s = steps[i]
        return (i in scope and i not in blocked and not numbers[i]
                and s.rule is ProofRule.INFERENCE and s.inference_rule is not None
                and s.inference_rule.literature_reference is None and len(parents[i]) == 1)

    def transport(i):
        s = steps[i]
        return (eligible(i) and s.inference_rule.name == TRANSPORT
                and right_zero_transport_inputs(s.conclusion, steps[parents[i][0]].conclusion)
                    == (steps[parents[i][0]].conclusion,) and replayed(s))

    def sentences(i):
        s = steps[i]
        old = typed_sentence(s.conclusion, s)
        # A typed zero-group GIVEN uses the fallback formatter, not typed_sentence.
        from homotopy_groups import TodaPrimaryGroupZeroStatement
        if type(s.conclusion) is TodaPrimaryGroupZeroStatement:
            group = group_tex(s.conclusion.group)
            if group:
                old = '$' + group + ' = 0$.'
        canonical = zero_generator_sentence(s)
        bare = {x for x in (old, canonical) if x}
        ns = refs(i)
        if len(ns) == 1:
            bare |= {f'[R{ns[0]}]より, ' + x for x in tuple(bare)}
        return bare

    forms = [sentences(i) for i in range(len(steps))]
    def owned(i, sentence):
        if not sentence or sentence not in forms[i]:
            return None
        if any(j != i and sentence in other for j, other in enumerate(forms)):
            return None
        return unique_body_line(lines, boundary, sentence)

    def tagged(i):
        ns = refs(i)
        formula = zero_generator_sentence(steps[i])
        if len(ns) != 1 or formula is None:
            return None
        return f'[R{ns[0]}]より, ' + formula

    def cited_base_visible(i):
        """Reuse the existing typed explicit-clause recognition, not locator guessing."""
        if not eligible(i) or not replayed(steps[i]):
            return False
        s = steps[i]
        if (s.inference_rule.name != lemma_rule.RULE_NAME
                or not lemma_rule.exact_lemma57_zero_image_goal(s.conclusion)):
            return False
        leaf, = parents[i]
        cite = source_citation(model, scope, leaf, lemma_source.TodaLemma57ExplicitNuPrimeZero(),
                               lemma_source.ASSERTION_ID, lemma_source.REFERENCE_ID, 'Lemma 5.7')
        if cite is None or refs(i) != (cite.number,) or numbers[leaf] != (cite.number,):
            return False
        starts = [j for j in range(boundary) if lines[j].startswith(f'**[R{cite.number}] ')]
        if len(starts) != 1:
            return False
        start, = starts
        end = next((j for j in range(start + 1, boundary) if lines[j].startswith('**[R')), boundary)
        clauses = {zero_generator_sentence(s), '$' + lemma_source.PARTICULAR_CLAUSE.replace(r'\circ', '') + '$.'}
        return any(lines[j] in clauses for j in range(start + 1, end))

    remove, replacements = set(), {}
    for final in sorted(scope):
        if not transport(final) or not users[final] or any(transport(j) for j in users[final]):
            continue
        # Follow the verified chain backwards; never hide a shared or cited step.
        chain = [final]
        while transport(chain[-1]):
            child = chain[-1]
            parent, = parents[child]
            if (not eligible(parent) or users[parent] != {child}
                    or refs(parent) != refs(final)):
                break
            chain.append(parent)
        if (len(chain) < 3 or transport(chain[-1])
                or not all(transport(i) for i in chain[:-1])):
            continue
        chain.reverse()
        positions = [owned(i, tagged(i)) for i in chain]
        if any(p is None for p in positions) or positions != sorted(set(positions)):
            continue
        if any(line.strip() and j not in positions
               for j, line in enumerate(lines[positions[0]:positions[-1] + 1], positions[0])):
            continue
        # Intermediate transports are absorbed by the retained final equality.
        # The base may disappear only when its own cited clause is already shown.
        hidden = positions[1:-1]
        if cited_base_visible(chain[0]):
            hidden = positions[:-1]
        if any(p in remove or p + 1 >= len(lines) or lines[p + 1] != '' for p in hidden):
            continue
        remove.update(hidden)

    for i in sorted(scope):
        if not eligible(i) or steps[i].inference_rule.name != ZERO_DOMAIN:
            continue
        parent, = parents[i]
        premise, step = steps[parent], steps[i]
        ns = refs(i)
        if (parent in blocked or premise.rule is not ProofRule.GIVEN or premise.premises
                or len(ns) != 1 or numbers[parent] != ns or parent not in citations[ns[0]].step_indices
                or zero_domain_inputs(step.conclusion) != (premise.conclusion,) or not replayed(step)):
            continue
        group = group_tex(premise.conclusion.group)
        sentence = typed_sentence(step.conclusion, step)
        if not group or not sentence:
            continue
        tag = f'[R{ns[0]}]より, '
        previous = owned(parent, tag + '$' + group + ' = 0$.')
        pos = owned(i, tag + sentence)
        if (previous is None or pos is None or previous >= pos
                or any(line.strip() for line in lines[previous + 1:pos])):
            continue
        replacements[pos] = 'よって, ' + sentence
    output = list(lines)
    for pos, value in replacements.items():
        output[pos] = value
    return remove_owned_paragraphs(output, boundary, sorted(remove))
