"""Source-bound presentation of adjacent eta equations and sentence boundaries.

This module never infers new mathematics. It combines only existing rendered
sentences whose exact content is backed by INFERENCE ProofSteps in the final
root ancestry and a cited general eta definition. Partial proofs are unchanged.
"""
from __future__ import annotations

from phase165_r12_r20_eta_definition import TodaEtaFamilyGeneralDefinition
from phase165_r14_r14_diagonal_and_prop42 import GeneratorSuspension
from phase165_r14_r6_generic_iso import GeneratorImage
from phase168_r3_27_typed_statement_projection import element_tex, typed_sentence
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from homotopy_groups import TodaSuspensionMap
from proof import ProofRule


def verified_eta_step_sentences(model):
    """Select the existing cited suspension equations by recorded step identity."""
    from phase168_r3_3_proof_narrative_model import narrative_graph_context
    from phase179_r33_common_equality_chain_renderer.projection import source_number

    context = narrative_graph_context(model)
    if context is None or type(model.root_index) is not int:
        return {}
    scope, parents, _, _ = context
    allowed = {}
    for index in sorted(scope):
        step = model.steps[index]
        statement = step.conclusion
        if (step.rule is not ProofRule.INFERENCE
                or not isinstance(statement, (GeneratorSuspension, GeneratorImage))
                or not isinstance(statement.map, TodaSuspensionMap)):
            continue
        source = element_tex(statement.source_generator)
        target = element_tex(statement.target_generator)
        if not (source and target and source.startswith(r"\eta_{") and target.startswith(r"\eta_{")):
            continue
        sentence = typed_sentence(statement, step)
        if sentence is None or not sentence.startswith("$E(") or not sentence.endswith("$."):
            continue
        # Match the legacy traversal order, but never identify equal-valued
        # copies of a source as the actual recorded GIVEN.
        cited, visited, pending = [], set(), [index]
        while pending:
            ancestor_index = pending.pop()
            if ancestor_index in visited:
                continue
            visited.add(ancestor_index)
            ancestor = model.steps[ancestor_index]
            if (ancestor.rule is ProofRule.GIVEN
                    and isinstance(ancestor.conclusion, TodaEtaFamilyGeneralDefinition)):
                number = source_number(model, ancestor)
                if type(number) is int and number > 0 and number not in cited:
                    cited.append(number)
            pending.extend(parents[ancestor_index])
        if not cited:
            continue
        tag = ", ".join(f"[R{number}]" for number in cited) + "より, "
        allowed[index] = (tag, sentence[1:-2])
    return allowed


def verified_eta_display_sentences(model) -> dict[str, tuple[str, str]]:
    """Compatibility view; the same typed selection is owned by step index."""
    return {tag + "$" + math + "$.": (tag, math)
            for tag, math in verified_eta_step_sentences(model).values()}


def combine_adjacent_verified_eta_sentences(lines: list[str], model) -> list[str]:
    """Historical text-keyed entry, sharing the generic paragraph grouping."""
    from phase179_r33_common_equality_chain_renderer.projection import group_cited_equation_rows

    allowed = verified_eta_display_sentences(model)
    return group_cited_equation_rows(lines, {i: allowed[text]
                                           for i, text in enumerate(lines) if text in allowed})


def project_owned_cited_equations(lines, model, owners, protected=()):
    """Group only still-owned rows of replayable, cited, retained equations."""
    from phase176_r3r56_cited_source_display_isolated.projection import _citation_body_position
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase179_r33_common_equality_chain_renderer.projection import group_cited_equation_rows

    if not isinstance(owners, dict) or lines.count("証明") != 1 or lines.count("□") != 1:
        return lines
    begin, end = lines.index("証明"), lines.index("□")
    if begin >= end:
        return lines
    entries = verified_eta_step_sentences(model)
    if not entries:
        return lines
    excluded = set(protected) | set(model.root_indices) | set(model.hypothesis_indices)
    rows = {}
    for i, (tag, math) in entries.items():
        if i in excluded or i == model.root_index:
            continue
        step = model.steps[i]
        if not replayable_inference(step.conclusion, step):
            continue
        text = tag + "$" + math + "$."
        pos = _citation_body_position(lines, i, {text}, begin, end, owners)
        if pos is None:
            continue
        # A row with two recorded owners is not a uniquely owned equation.
        if sum(isinstance(value, tuple) and len(value) == 2 and value[0] == pos
               for value in owners.values()) != 1:
            continue
        rows[pos] = (tag, math)
    return group_cited_equation_rows(lines, rows)


def _split_outside_math_at_period(line: str) -> list[str]:
    """Split ASCII '. ' prose boundaries, not decimals or math expressions."""
    pieces: list[str] = []
    begin = 0
    math_mode = False
    index = 0
    while index < len(line):
        char = line[index]
        if char == "$" and (index == 0 or line[index - 1] != "\\"):
            math_mode = not math_mode
        if (not math_mode and char == "."
                and index + 1 < len(line) and line[index + 1] == " "
                and index > 0):
            # Dot is part of the sentence. Subsequent prose starts a new line.
            pieces.append(line[begin:index + 1].strip())
            begin = index + 2
        index += 1
    pieces.append(line[begin:].strip())
    return [piece for piece in pieces if piece]


def split_completed_proof_sentences(lines: list[str]) -> list[str]:
    """Use real Markdown paragraph breaks at periods only in the proof body.

    Do not touch citation locators (e.g. Proposition 5.6.), reference bodies,
    math notation, or an incomplete proof's diagnostic section.
    """
    result: list[str] = []
    in_body = False
    for line in lines:
        if line == "証明":
            in_body = True
            result.append(line)
            continue
        if not in_body or not line or line == "□":
            result.append(line)
            continue
        sentences = _split_outside_math_at_period(line)
        if len(sentences) < 2:
            result.append(line)
            continue
        for i, sentence in enumerate(sentences):
            if i:
                result.append("")
            result.append(sentence)
    return result


def project_cited_double_image(lines: list[str], model) -> list[str]:
    """Compress a cited equality and its independently proved eta suspension.

    The source, final substitution and every removed displayed premise must
    belong to the actual completed root graph. Shared source definitions may
    stay in Reference, but a displayed premise needed by another branch stays
    visible. No proof step, source or citation is manufactured.
    """
    from phase171_r2j_r4_r3_double_image_bridge.source import typed_double_image_conclusion
    from phase178_r17r3_common_renderer.projection import graph_context
    from phase179_r18_common_finite_order_renderer.projection import replayable_inference
    from phase179_r33_common_equality_chain_renderer.projection import equation, source_number

    if type(getattr(model, 'root_index', None)) is not int:
        return lines
    context = graph_context(lines, model)
    if context is None or not isinstance(getattr(model, 'citations', None), tuple) or lines.count('□') != 1:
        return lines
    scope, parents, begin = context
    steps, root = model.steps, model.root_index
    users = {i: {j for j in scope if i in parents[j]} for i in scope}

    def ancestors(i):
        visited, pending = set(), [i]
        while pending:
            j = pending.pop()
            if j not in visited:
                visited.add(j)
                pending.extend(parents[j])
        return visited

    def exclusive(indices, branch, retained):
        visited, pending = set(), list(indices)
        while pending:
            j = pending.pop()
            if j == retained or j in visited:
                continue
            if j not in branch or not users[j] or not users[j] <= branch:
                return False
            visited.add(j)
            pending.extend(users[j])
        return True

    end = lines.index('□')
    if begin >= end:
        return lines
    for i in sorted(scope):
        step = steps[i]
        if (i == root or step.rule is not ProofRule.INFERENCE
                or getattr(step.inference_rule, 'name', None)
                != 'substitute independently proved typed suspension image into cited equality'
                or len(parents[i]) != 2):
            continue
        literal_index, image_index = parents[i]
        literal, image = steps[literal_index], steps[image_index]
        if (literal.rule is not ProofRule.GIVEN or literal.premises
                or image.rule is not ProofRule.INFERENCE
                or typed_double_image_conclusion(literal.conclusion, image.conclusion) != step.conclusion
                or not replayable_inference(step.conclusion, step)
                or not replayable_inference(image.conclusion, image)):
            continue
        image_scope = ancestors(image_index)
        given = [j for j in image_scope if steps[j].rule is ProofRule.GIVEN]
        if (not given or any(type(steps[j].conclusion) is not TodaEtaFamilyGeneralDefinition
                             or parents[j] for j in given)):
            continue
        literal_number = source_number(model, literal)
        eta_numbers = {source_number(model, steps[j]) for j in given}
        if literal_number is None or None in eta_numbers or len(eta_numbers) != 1:
            continue
        eta_number, = eta_numbers
        if eta_number == literal_number:
            continue
        numbers = {eta_number, literal_number}
        branch = image_scope | {literal_index, i}
        if any(not set(model.step_citation_numbers[j]) <= numbers for j in branch):
            continue
        literal_math, final_math = equation(literal), equation(step)
        if not literal_math or not final_math:
            continue
        literal_line = f'[R{literal_number}]より, ${literal_math}$.'
        final_line = f'${final_math}$.'
        image_sentence = typed_sentence(image.conclusion, image)
        if image_sentence is None:
            continue
        image_line = f'[R{eta_number}]より, {image_sentence}'
        anchors = [[p for p in range(begin + 1, end) if lines[p] == text]
                   for text in (literal_line, image_line, final_line)]
        if any(len(p) != 1 for p in anchors):
            continue
        start, image_pos, stop = (p[0] for p in anchors)
        if not start < image_pos < stop:
            continue
        # The pre-merge eta sentences are matched to their exact typed steps.
        # A displayed equality cannot be removed merely because its TeX agrees.
        by_line = {}
        for j in scope:
            candidate = steps[j]
            value = candidate.conclusion
            if (candidate.rule is not ProofRule.INFERENCE
                    or not isinstance(value, (GeneratorSuspension, GeneratorImage))
                    or not isinstance(value.map, TodaSuspensionMap)):
                continue
            sentence = typed_sentence(value, candidate)
            if sentence is None:
                continue
            leaves = [p for p in ancestors(j) if steps[p].rule is ProofRule.GIVEN]
            if (not leaves or any(type(steps[p].conclusion) is not TodaEtaFamilyGeneralDefinition
                                  or source_number(model, steps[p]) != eta_number for p in leaves)):
                continue
            key = f'[R{eta_number}]より, {sentence}'
            by_line.setdefault(key, set()).add(j)
        displayed = [s for s in lines[start + 1:stop] if s.strip()]
        if (not displayed or len(displayed) != len(set(displayed))
                or any(s not in by_line or not by_line[s] <= image_scope for s in displayed)):
            continue
        # Refuse ambiguous duplicates and any independent consumer of omitted
        # displayed facts. Shared cited eta definition leaves are not removed.
        if any(lines[begin + 1:end].count(s) != 1 for s in displayed):
            continue
        removed = {literal_index} | set().union(*(by_line[s] for s in displayed))
        if not exclusive(removed, branch, i):
            continue
        tags = ', '.join(f'[R{n}]' for n in sorted(numbers))
        return lines[:start] + [f'{tags}より, ${final_math}$.'] + lines[stop + 1:]
    return lines


def format_complete_proof_sentences(lines: list[str], model, *, index_two_projected=False, cited_bindings_projected=False, source_citations_emitted=False, equation_owners=None, equation_protected=()) -> list[str]:
    """Format completed prose; single-root graph transformations retain their contracts."""
    from phase165_r52_partial_proof import ProofSearchStatus

    if (getattr(model, 'status', None) is not ProofSearchStatus.COMPLETE
            or getattr(model, 'open_goals', ())):
        return lines
    if model.root_index is None:
        return split_completed_proof_sentences(lines)
    from phase174_r3_r7_r70_verified_narrative_projection.projection import (
        project_verified_general_narrative,
    )
    from phase175_r3r11_cited_hopf_narrative.projection import (
        project_verified_source_and_hopf_summary,
    )
    double = project_cited_double_image(lines, model)
    grouped = (combine_adjacent_verified_eta_sentences(double, model) if equation_owners is None
               else project_owned_cited_equations(double, model, equation_owners, equation_protected))
    combined = project_verified_general_narrative(grouped, model)
    cited = project_verified_source_and_hopf_summary(
        combined, model, reference_bodies_emitted=source_citations_emitted,
    )
    formatted = split_completed_proof_sentences(cited)
    from phase176_r3r56_cited_source_display_isolated.projection import (
        project_cited_sources,
    )
    markdown = "\n".join(formatted)
    projected = markdown if source_citations_emitted else project_cited_sources(markdown, model)
    from phase176_r3r57_composite_hopf_display_isolated.projection import (
        project_composite_hopf_chain,
    )
    compressed, _ = project_composite_hopf_chain(projected, model)
    from phase176_r3r58_finite_cyclic_lift_display_isolated.projection import (
        project_finite_cyclic_lift,
    )
    explained, _ = project_finite_cyclic_lift(compressed, model)
    from phase176_r3r59r3_definitional_suspension_elision_isolated.projection import (
        project_definitional_suspension_elision,
    )
    elided, _ = project_definitional_suspension_elision(explained, model)
    from phase176_r3r60r1_citation_premise_elision_isolated.projection import (
        project_citation_premise_elision,
    )
    simplified, _ = project_citation_premise_elision(elided, model)
    result = formatted if simplified == markdown else simplified.split("\n")
    from phase179_r18_common_finite_order_renderer.projection import (
        project_redundant_group_order_lines,
    )
    result = project_redundant_group_order_lines(result, model)
    from phase171_r20r12_verified_cyclic_narrative.projection import (
        project_redundant_cyclic_conclusion,
    )
    result = project_redundant_cyclic_conclusion(result, model)
    if cited_bindings_projected:
        return result
    from phase176_r3r56_cited_source_display_isolated.projection import (
        project_cited_index_two_locator, project_cited_premise_bindings,
    )
    if not index_two_projected:
        result = project_cited_index_two_locator(result, model)
    return project_cited_premise_bindings(result, model)
