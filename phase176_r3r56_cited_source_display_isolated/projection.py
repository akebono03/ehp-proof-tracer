"""Display only source clauses and source tags already backed by a verified tree."""
from __future__ import annotations

import re

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import ProofNarrativeModel, root_ancestor_step_indices
from phase171_r2h_prop22_cited_hopf.source import (
    ASSERTION_ID as PROP_ASSERTION, REFERENCE_ID as PROP_REFERENCE, TodaProp22RightFormula,
)
from phase175_r3r9_lemma57_explicit_public.source import (
    ASSERTION_ID as ZERO_ASSERTION, REFERENCE_ID as ZERO_REFERENCE,
    PARTICULAR_CLAUSE, TodaLemma57ExplicitNuPrimeZero,
)
from phase169_r10d2_general_family_definition.family_citation import (
    CitedStableFamilyDefinition, StableFamilyMemberDefinition,
)
from phase176_r3r27r1_toda55_quadruple_isolated.source import (
    ASSERTION_ID as QUAD_ASSERTION, REFERENCE_ID as QUAD_REFERENCE,
    Toda55UniversalQuadrupleStatement, quadruple_inputs,
)
from phase176_r3r36_composite_right_hopf_isolated.source import composite_right_formula_parts
from proof import ProofRule
from web_group_proof_common import _group_proof_statement_latex


def matches_registered_id(value: str, expected: str) -> bool:
    """Accept exact original ID or the shared bridge's numbered namespace."""
    return value == expected or re.fullmatch(r'shared:[0-9]+:' + re.escape(expected), value) is not None


def source_citation(model, scope, index, statement, assertion_id, reference_id, locator):
    """Require an exact typed leaf and the common checked registry ID pair."""
    if index not in scope:
        return None
    step = model.steps[index]
    if (step.rule is not ProofRule.GIVEN or step.premises
            or type(step.conclusion) is not type(statement) or step.conclusion != statement):
        return None
    from phase175_r3r11_cited_hopf_narrative.projection import _source_citation

    found = _source_citation(
        model, scope, statement_type=type(statement), assertion_id=assertion_id,
        reference_id=reference_id, locator=locator,
        allow_provenance_fallback=False,
    )
    if found is None or found[1] != index:
        return None
    return found[0]


def insert_reference_clause(lines, citation, clause):
    """Append a missing clause within its own reference block, not the proof."""
    boundary = lines.index('証明')
    header = f'**[R{citation.number}] {citation.reference.locator}.**'
    matches = [i for i, line in enumerate(lines[:boundary]) if line == header]
    if len(matches) != 1:
        return
    start = matches[0]
    end = next((i for i in range(start + 1, boundary)
                if re.match(r'^\*\*\[R\d+\]', lines[i])), boundary)
    if clause in lines[start + 1:end]:
        return
    lines[end:end] = [clause, '']


def tag_exact_sentence(lines, old, new):
    """Edit one already emitted sentence only; refuse ambiguous or absent anchors."""
    boundary = lines.index('証明')
    matches = [i for i in range(boundary + 1, len(lines)) if lines[i] == old]
    if len(matches) == 1:
        lines[matches[0]] = new


def unique_rendered_relation(model, scope, index):
    """A source tag must not be assigned through an ambiguous rendered relation."""
    latex, fallback = _group_proof_statement_latex(model.steps[index].conclusion)
    if latex is None or fallback is not None:
        return None
    matches = [j for j in scope
               if _group_proof_statement_latex(model.steps[j].conclusion) == (latex, None)]
    return latex if matches == [index] else None


def _source_citation_edits(model, *, allow_equal):
    """Plan existing typed source clauses and body tags without inspecting prose."""
    if (not isinstance(model, ProofNarrativeModel) or model.status is not ProofSearchStatus.COMPLETE
            or model.open_goals or model.root_index is None
            or len(model.steps) != len(model.step_citation_numbers)):
        return (), {}
    try:
        scope = root_ancestor_step_indices(model.steps, model.root_index, allow_equal=allow_equal)
    except ValueError:
        return (), {}
    indices = {id(s): i for i, s in enumerate(model.steps)}
    if len(indices) != len(model.steps):
        return (), {}
    references, body = [], {}
    for i in sorted(scope):
        step = model.steps[i]
        zero = source_citation(model, scope, i, TodaLemma57ExplicitNuPrimeZero(),
                               ZERO_ASSERTION, ZERO_REFERENCE, 'Lemma 5.7')
        if zero is not None:
            references.append((zero, '$' + PARTICULAR_CLAUSE + '$.'))
        quad = source_citation(model, scope, i, Toda55UniversalQuadrupleStatement(),
                               QUAD_ASSERTION, QUAD_REFERENCE, '(5.5)')
        if quad is not None:
            references.append((quad, r'$n\ge 5$ に対し, $4\nu_n=\eta_n^3$.'))
        if step.rule is not ProofRule.INFERENCE or step.inference_rule is None:
            continue
        parents = step.premises
        if len(parents) == 1 and composite_right_formula_parts(step.conclusion) is not None:
            prop = source_citation(model, scope, indices.get(id(parents[0])), TodaProp22RightFormula(),
                                   PROP_ASSERTION, PROP_REFERENCE, 'Proposition 2.2')
            if prop is not None:
                latex = unique_rendered_relation(model, scope, i)
                if latex is not None:
                    sentence = f'${latex}$.'
                    body[i] = (sentence, f'[R{prop.number}]より, ' + sentence)
        if len(parents) != 3:
            continue
        inputs = quadruple_inputs(step.conclusion)
        if inputs is None or tuple(p.conclusion for p in parents) != inputs:
            continue
        member, given, eta = parents
        if (member.rule is not ProofRule.INFERENCE or len(member.premises) != 1
                or type(member.conclusion) is not StableFamilyMemberDefinition
                or eta.rule is not ProofRule.GIVEN):
            continue
        family = member.conclusion.source
        if type(family) is not CitedStableFamilyDefinition:
            continue
        definition = source_citation(model, scope, indices.get(id(member.premises[0])), family,
            f'adopted:assertion:toda5:stable_family:{family.family_id}',
            f'adopted:reference:toda5:stable_family:{family.family_id}',
            'Chapter V, ν-family definition (after Lemma 5.5)')
        quad = source_citation(model, scope, indices.get(id(given)), Toda55UniversalQuadrupleStatement(),
                               QUAD_ASSERTION, QUAD_REFERENCE, '(5.5)')
        if definition is None or quad is None or quad.number not in model.step_citation_numbers[i]:
            continue
        latex = unique_rendered_relation(model, scope, i)
        if latex is not None:
            sentence = f'${latex}$.'
            body[i] = (f'[R{quad.number}]を用いて, ' + sentence,
                       f'[R{definition.number}], [R{quad.number}]を用いて, ' + sentence)
    return tuple(references), body


def plan_source_citation_emissions(model):
    """Return source clauses and exact sentence replacements owned by recorded steps."""
    if (not isinstance(model, ProofNarrativeModel)
            or any(type(c.number) is not int or c.number < 1 for c in model.citations)
            or len({c.number for c in model.citations}) != len(model.citations)):
        return (), {}
    return _source_citation_edits(model, allow_equal=False)


def source_reference_clauses(citation, locator, existing_lines, edits):
    """Return only absent clauses belonging to this actual citation object."""
    if not edits or locator != citation.reference.locator:
        return ()
    visible = set('\n'.join(existing_lines).splitlines())
    additions = []
    for owner, clause in edits:
        if owner is citation and clause not in visible:
            additions.append(clause)
            visible.add(clause)
    return tuple(additions)


def project_source_bound_sentence(index, sentence, edits):
    """Apply only a planned replacement to the actual emitting ProofStep."""
    pair = edits.get(index)
    return pair[1] if pair is not None and sentence == pair[0] else sentence


def project_cited_sources(markdown: str, model: ProofNarrativeModel) -> str:
    """Historical exact-line API; use the same typed source plan as emission."""
    lines = markdown.splitlines()
    if lines.count('証明') != 1:
        return markdown
    references, body = _source_citation_edits(model, allow_equal=True)
    for citation, clause in references:
        insert_reference_clause(lines, citation, clause)
    for old, new in body.values():
        tag_exact_sentence(lines, old, new)
    if lines == markdown.splitlines():
        return markdown
    return '\n'.join(lines) + ('\n' if markdown.endswith('\n') else '')


def _citation_body_position(lines, index, anchors, boundary, end, owners):
    """Resolve a unique compatible body row; production requires its recorded owner."""
    if owners is None:
        hits = [p for p in range(boundary + 1, end) if lines[p] in anchors]
        return hits[0] if len(hits) == 1 else None
    owner = owners.get(index)
    if not isinstance(owner, tuple) or len(owner) != 2:
        return None
    pos, text = owner
    if (type(pos) is not int or not boundary < pos < end
            or lines[pos] != text or text not in anchors
            or sum(row in anchors for row in lines[boundary+1:end]) != 1):
        return None
    return pos


def _exact_citation_replay(step, rule):
    from proof import apply_inference_match, find_inference_matches_for_rule

    return (step.inference_rule.name == rule.name and any(
        len(match.premises) == len(step.premises)
        and all(a is b for a, b in zip(match.premises, step.premises))
        and apply_inference_match(match).conclusion == step.conclusion
        for match in find_inference_matches_for_rule(rule, step.premises)))


def _project_index_two_locator(lines: list[str], model, owners=None) -> list[str]:
    """Replace a direct (4.8) label only with its verified GIVEN's citation."""
    from phase174_r3_r5_finite_cyclic_extension.rule import (
        Toda48IndexTwoDoubleSuspensionStatement, Toda48UniversalConditionalStatement,
        toda48_index_two_inference_rule,
    )
    from phase174_r3_r6_r3_common_narrative.projection import project_verified_index_two_statement
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference

    if (not isinstance(model, ProofNarrativeModel)
            or model.status is not ProofSearchStatus.COMPLETE or model.open_goals
            or model.root_index is None or lines.count('証明') != 1
            or len(model.steps) != len(model.step_citation_numbers)):
        return lines
    try:
        scope = root_ancestor_step_indices(model.steps, model.root_index, allow_equal=owners is None)
    except ValueError:
        return lines
    indices = {id(step): i for i, step in enumerate(model.steps)}
    if len(indices) != len(model.steps):
        return lines
    boundary = lines.index('証明')
    output = list(lines)
    for i in sorted(scope):
        step = model.steps[i]
        if type(step.conclusion) is not Toda48IndexTwoDoubleSuspensionStatement:
            continue
        old = project_verified_index_two_statement(step.conclusion, step)
        if (old is None or not old.startswith('Toda (4.8) と ')
                or not replayable_inference(step.conclusion, step)):
            continue
        delta, source = step.premises
        j = indices.get(id(source))
        if j is None or indices.get(id(delta)) not in scope:
            continue
        canonical = toda48_index_two_inference_rule(step.conclusion)
        if not _exact_citation_replay(step, canonical):
            continue
        citation = source_citation(
            model, scope, j, Toda48UniversalConditionalStatement(),
            'toda:174:r3r6:universal:(4.8)', 'toda:(4.8)', '(4.8)',
        )
        if citation is None:
            # Older source-linked models can lack registry IDs. Reuse the
            # existing source-byte and publication-order verifier, not a label.
            from phase174_r3_r6_r4_common_reference.projection import (
                project_verified_cited_toda_given_reference_body,
            )
            candidates = [c for c in model.citations
                          if c.reference.locator == '(4.8)' and j in c.step_indices
                          and c.number in model.step_citation_numbers[j]
                          and not c.assertion_ids and not c.reference_ids
                          and project_verified_cited_toda_given_reference_body(
                              c.reference, (source,))]
            if len(candidates) != 1:
                continue
            citation = candidates[0]
        if (type(citation.number) is not int or citation.number < 1
                or sum(c.number == citation.number for c in model.citations) != 1):
            continue
        # The full sentence must identify one typed step, not just share a locator.
        same = [k for k in scope if project_verified_index_two_statement(
            model.steps[k].conclusion, model.steps[k]) == old]
        if same != [i]:
            continue
        tag = f'[R{citation.number}]'
        anchors = (old, tag + 'より, ' + old, tag + 'を用いて, ' + old)
        pos = _citation_body_position(output, i, anchors, boundary, len(output), owners)
        if pos is None:
            continue
        output[pos] = tag + old[len('Toda (4.8)'):]
    return output


def project_cited_index_two_locator(lines: list[str], model) -> list[str]:
    """Historical exact-line API, retaining the original checked contract."""
    return _project_index_two_locator(lines, model)


def project_owned_cited_index_two_locator(lines: list[str], model, owners) -> list[str]:
    """Use the actual retained body owner; never locate the replacement by text."""
    if owners is None:
        return lines
    return _project_index_two_locator(lines, model, owners=owners)


def _project_premise_bindings(lines: list[str], model, owners=None) -> list[str]:
    """Bind only two verified premise schemas to their actual cited GIVENs.

    The canonical trust gate precedes this display pass. Recheck local rule
    contracts and source ownership; never search for new premises or citations.
    """
    from expression import Multiple
    from homotopy_groups import FreeCyclicGroup
    from phase165_r57_r20_general_specialization import specialize_typed_statement
    from phase168_r3_27_typed_statement_projection import typed_sentence
    from phase169_r10d2_general_family_definition.family_citation import (
        SOURCE_RECORDS, canonical_member,
    )
    from phase174_r3_r6_source_extension.source import (
        Toda55UniversalDoubleStatement, cited_toda55_double_inference_rule,
    )
    from phase178_r17r3_common_renderer.projection import graph_context
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from proof import Relation, RelationType
    from toda_rules import (
        TodaDeltaInjectiveStatement, TodaDeltaImageUpToSignStatement, TodaProp51FiniteDimensionalStatement,
        toda_53_n3_prop51_delta_injective_inference_rule,
    )

    if not isinstance(model, ProofNarrativeModel):
        return lines
    context = graph_context(lines, model)
    if context is None or lines.count('□') != 1:
        return lines
    scope, parents, boundary = context
    end = lines.index('□')
    if end <= boundary:
        return lines
    steps = model.steps
    if (any(type(c.number) is not int or c.number < 1 for c in model.citations)
            or len({c.number for c in model.citations}) != len(model.citations)):
        return lines
    output = list(lines)

    def owned_number(index, locator):
        if index not in scope:
            return None
        leaf = steps[index]
        if leaf.rule is not ProofRule.GIVEN or leaf.premises:
            return None
        # Trust-checked model owns the source link. Both directions must agree;
        # an attached source reference, when present, must agree as well.
        reference = getattr(leaf.inference_rule, 'literature_reference', None)
        if reference is not None and (reference.locator or reference.label) != locator:
            return None
        candidates = [c for c in model.citations
                      if (c.reference.locator or c.reference.label) == locator
                      and index in c.step_indices
                      and c.number in model.step_citation_numbers[index]]
        if len(candidates) != 1:
            return None
        return candidates[0].number

    def sentence_for(step):
        try:
            sentence = typed_sentence(step.conclusion, step)
            if sentence is not None:
                return sentence
            latex, fallback = _group_proof_statement_latex(step.conclusion)
        except (TypeError, ValueError, AttributeError, KeyError, IndexError):
            return None
        return f'${latex}$.' if latex and fallback is None else None

    for i in sorted(scope):
        step = steps[i]
        if (step.rule is not ProofRule.INFERENCE or step.inference_rule is None
                or len(parents[i]) != 2):
            continue
        name = step.inference_rule.name
        first, second = parents[i]
        first_step, second_step = steps[first], steps[second]
        numbers = None
        if type(step.conclusion) is TodaDeltaInjectiveStatement:
            original = toda_53_n3_prop51_delta_injective_inference_rule()
            if (name != 'cited prior sources and derived diagonal: ' + original.name
                    or first_step.rule is not ProofRule.GIVEN
                    or type(first_step.conclusion) is not TodaProp51FiniteDimensionalStatement
                    or len(parents[second]) != 1
                    or not replayable_inference(second_step.conclusion, second_step)):
                continue
            source = first_step.conclusion
            delta = source.delta_iota5_relation
            codomain = source.pi3_2_group_relation
            if (type(delta) is not TodaDeltaImageUpToSignStatement
                    or delta.map != step.conclusion.map
                    or type(delta.positive_value) is not Multiple
                    or type(delta.positive_value.coefficient) is not int
                    or delta.positive_value.coefficient == 0
                    or type(codomain) is not Relation
                    or codomain.relation_type is not RelationType.EQUALITY
                    or codomain.lhs != delta.map.target_group
                    or type(codomain.rhs) is not FreeCyclicGroup
                    or codomain.rhs.generator != delta.positive_value.expression):
                continue
            domain = Relation(delta.map.source_group, FreeCyclicGroup(delta.element), RelationType.EQUALITY)
            diagonal_leaf, = parents[second]
            if (second_step.conclusion != domain
                    or specialize_typed_statement(steps[diagonal_leaf].conclusion, domain) is None
                    or not original.match_guard((first_step,), {})
                    or original.conclusion_builder((first_step,)) != step.conclusion
                    or not replayable_inference(step.conclusion, step)):
                continue
            numbers = (owned_number(first, 'Proposition 5.1'), owned_number(diagonal_leaf, '(5.1)'))
            connective = 'より, '
        elif name == 'specialize cited Toda (5.5) doubled nu-family identity':
            if (type(first_step.conclusion) is not StableFamilyMemberDefinition
                    or len(parents[first]) != 1
                    or first_step.inference_rule is None
                    or first_step.inference_rule.name != 'specialize cited stable-family definition'
                    or not replayable_inference(first_step.conclusion, first_step)
                    or second_step.conclusion != Toda55UniversalDoubleStatement()
                    or type(second_step.conclusion) is not Toda55UniversalDoubleStatement
                    or not replayable_inference(step.conclusion, step)):
                continue
            member = first_step.conclusion
            family = member.source
            family_leaf, = parents[first]
            if type(family) is not CitedStableFamilyDefinition:
                continue
            records = [record for record in SOURCE_RECORDS if record.family_id == family.family_id]
            if (len(records) != 1
                    or type(steps[family_leaf].conclusion) is not CitedStableFamilyDefinition
                    or steps[family_leaf].conclusion != family
                    or canonical_member(family, member.index) != member):
                continue
            try:
                canonical = cited_toda55_double_inference_rule(step.conclusion)
            except ValueError:
                continue
            if not _exact_citation_replay(step, canonical):
                continue
            numbers = (owned_number(family_leaf, records[0].locator), owned_number(second, '(5.5)'))
            connective = 'を用いて, '
        if numbers is None or None in numbers or len(set(numbers)) != 2:
            continue
        # Repair unused source links only. No blanket citation expansion.
        used = {int(n) for row in output[boundary+1:end] for n in re.findall(r'\[R([0-9]+)\]', row)}
        if set(numbers) <= used:
            continue
        sentence = sentence_for(step)
        if sentence is None or not sentence or '\n' in sentence:
            continue
        if [j for j in sorted(scope) if sentence_for(steps[j]) == sentence] != [i]:
            continue
        tags = ', '.join(f'[R{n}]' for n in sorted(numbers))
        # The only admissible old prefixes are a subset of the verified pair.
        anchors = {sentence}
        for number in numbers:
            anchors.add(f'[R{number}]より, ' + sentence)
            anchors.add(f'[R{number}]を用いて, ' + sentence)
        new = tags + connective + sentence
        pos = _citation_body_position(output, i, anchors | {new}, boundary, end, owners)
        if pos is not None and output[pos] != new:
            output[pos] = new
    return output


def project_cited_premise_bindings(lines: list[str], model) -> list[str]:
    """Historical exact-line API; preserve its checked contract."""
    return _project_premise_bindings(lines, model)


def project_owned_cited_bindings(lines: list[str], model, owners) -> list[str]:
    """Common entry for source-bound citation projection on actual body owners."""
    if owners is None:
        return lines
    located = _project_index_two_locator(lines, model, owners=owners)
    return _project_premise_bindings(located, model, owners=owners)
