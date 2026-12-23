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
    return group_cited_equation_rows(lines, rows, owners=owners)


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


def _proof_sentence_blocks(lines):
    """Yield each source position and its complete output block."""
    in_body = False
    for pos, line in enumerate(lines):
        if line == "証明":
            in_body = True
        elif in_body and line and line != "□":
            sentences = _split_outside_math_at_period(line)
            if len(sentences) > 1:
                block = [sentences[0]]
                for sentence in sentences[1:]:
                    block.extend(("", sentence))
                yield pos, block
                continue
        yield pos, [line]


def split_completed_proof_sentences(lines: list[str]) -> list[str]:
    """Keep the existing text-only API and paragraph boundaries."""
    return [row for _, block in _proof_sentence_blocks(lines) for row in block]


def split_owned_proof_sentences(lines: list[str], owners: dict, *, partitions=None) -> tuple[list[str], dict]:
    """Split checked rows; an explicit merged partition must cover its owners.

    The caller certifies the mathematical association of each sentence with
    its members. This function checks the exact source occurrence, complete
    ordered membership and the output positions. Neither input is mutated.
    """
    from phase178_r17r3_common_renderer.projection import (
        MergedEmissionOwner, ProjectionRows, group_emission_owners,
    )

    groups = group_emission_owners(owners, lines)
    output = ProjectionRows(lines)
    changes = [(pos, block) for pos, block in _proof_sentence_blocks(lines)
               if len(block) > 1]
    by_pos = dict(changes)
    partitions = {} if partitions is None else partitions
    if not isinstance(partitions, dict):
        raise ValueError("Expected checked partition dictionary")
    updated = owners.copy()
    for pos, partition in partitions.items():
        block = by_pos.get(pos)
        group = groups.get(pos)
        if (type(pos) is not int or block is None or group is None
                or type(partition) is not tuple or len(partition) != len(block[::2])
                or any(type(part) is not tuple or not part
                       or any(type(i) is not int for i in part) for part in partition)):
            raise ValueError("Invalid merged sentence partition")
        members = tuple(i for part in partition for i in part)
        if (group != (lines[pos], members) or len(set(members)) != len(members)
                or len(members) < 2 or any(not isinstance(owners.get(i), MergedEmissionOwner)
                                           for i in members)):
            raise ValueError("Partition requires the complete ordered merged owner")
        for i in members:
            del updated[i]
    for pos, block in reversed(changes):
        if pos in groups and pos not in partitions:
            output.expand_owned_row(pos, block)
        else:
            output.replace(pos, pos + 1, block, [None] * len(block))
    rows = output.synchronize(lines, updated)
    if partitions:
        occupied = group_emission_owners(updated, rows)
        shift = 0
        for pos, block in changes:
            if pos in partitions:
                for j, part in enumerate(partitions[pos]):
                    at = pos + shift + 2 * j
                    if at in occupied or rows[at] != block[2 * j] or any(i in updated for i in part):
                        raise ValueError("Partition conflicts with retained ownership")
                    value = ((at, rows[at]) if len(part) == 1
                             else MergedEmissionOwner(at, rows[at], part))
                    updated.update((i, value) for i in part)
                    occupied[at] = (rows[at], part)
            shift += len(block) - 1
        if set(updated) != set(owners):
            raise ValueError("Partition lost an emission owner")
    group_emission_owners(updated, rows)
    return rows, updated


def project_cited_double_image(lines: list[str], model) -> list[str]:
    """Historical API for callers without emission ownership."""
    from phase179_r33_common_equality_chain_renderer.projection import project_cited_substitution

    return project_cited_substitution(lines, model, None, legacy=True)


def _checked_order_summary_partition(lines, owners, blocked, model):
    """Authorize only the existing verified order-four summary's own members."""
    from phase171_r20r12_verified_cyclic_narrative.projection import (
        verified_order_four_summary_partition,
    )
    from phase178_r17r3_common_renderer.projection import (
        MergedEmissionOwner, group_emission_owners,
    )

    if (model is None or len(blocked) != 1 or lines.count("証明") != 1
            or lines.count("□") != 1):
        return None
    pos, block = blocked[0]
    if not lines.index("証明") < pos < lines.index("□"):
        return None
    try:
        groups = group_emission_owners(owners, lines)
        certificate = verified_order_four_summary_partition(model)
        if certificate is None:
            return None
        sentences = [text for text, _ in certificate]
        partition = tuple(indices for _, indices in certificate)
        members = tuple(i for indices in partition for i in indices)
        summary = " ".join(sentences)
        if (lines[pos] != summary or lines.count(summary) != 1
                or block[::2] != sentences
                or groups.get(pos) != (lines[pos], members)
                or any(not isinstance(owners.get(i), MergedEmissionOwner)
                       for i in members)):
            return None
        return {pos: partition}
    except (TypeError, ValueError, IndexError, KeyError):
        return None


def _split_tracked_or_legacy_with_owners(lines, owners, grouped_rows, combined_rows, *, model=None):
    """Return verified split rows and their checked map, or legacy rows and None."""
    if not owners or any(
        len(stage) != len(grouped_rows)
        or any(left is not right for left, right in zip(grouped_rows, stage))
        for stage in (combined_rows, lines)
    ):
        return split_completed_proof_sentences(lines), None
    from phase178_r17r3_common_renderer.projection import (
        ExpandedEmissionOwner, MergedEmissionOwner,
    )

    indivisible = set()
    for entry in owners.values():
        if isinstance(entry, MergedEmissionOwner):
            indivisible.add(entry.position)
        elif isinstance(entry, ExpandedEmissionOwner):
            indivisible.update(pos for pos, _ in entry.rows)
    blocked = [(pos, block) for pos, block in _proof_sentence_blocks(lines)
               if pos in indivisible and len(block) > 1]
    if blocked:
        partitions = _checked_order_summary_partition(lines, owners, blocked, model)
        if partitions is None:
            return split_completed_proof_sentences(lines), None
        try:
            return split_owned_proof_sentences(lines, owners, partitions=partitions)
        except (TypeError, ValueError, IndexError, KeyError):
            return split_completed_proof_sentences(lines), None
    return split_owned_proof_sentences(lines, owners)

def _split_tracked_or_legacy(lines, owners, grouped_rows, combined_rows, *, model=None):
    """Historical rows-only API; multi-root and standalone callers remain unchanged."""
    rows, _ = _split_tracked_or_legacy_with_owners(
        lines, owners, grouped_rows, combined_rows, model=model,
    )
    return rows


def _format_single_root_proof_sentences_with_owners(lines, model, *, index_two_projected, cited_bindings_projected, source_citations_emitted, equation_owners, equation_protected):
    """Retain historical rows and their verified final ownership, if available."""
    from phase174_r3_r7_r70_verified_narrative_projection.projection import (
        project_owned_general_narrative, project_verified_general_narrative,
    )
    from phase175_r3r11_cited_hopf_narrative.projection import (
        project_owned_source_and_hopf_summary, project_verified_source_and_hopf_summary,
    )
    from phase179_r33_common_equality_chain_renderer.projection import project_cited_substitution

    owners = None
    split_owners = None
    if equation_owners is None:
        grouped = combine_adjacent_verified_eta_sentences(project_cited_double_image(lines, model), model)
    else:
        owners = dict(equation_owners) if isinstance(equation_owners, dict) else {}
        double = project_cited_substitution(lines, model, owners)
        grouped = project_owned_cited_equations(double, model, owners, equation_protected)
    if owners:
        combined, combined_owners = project_owned_general_narrative(grouped, model, owners)
    else:
        combined = project_verified_general_narrative(grouped, model)
        combined_owners = None
    if combined_owners:
        cited, updated = project_owned_source_and_hopf_summary(
            combined, model, combined_owners, reference_bodies_emitted=source_citations_emitted,
        )
        # Both owned stages have checked maps for their exact output rows.
        cited_rows = tuple(cited)
        formatted, split_owners = _split_tracked_or_legacy_with_owners(
            cited, updated, cited_rows, cited_rows, model=model,
        )
    else:
        cited = project_verified_source_and_hopf_summary(
            combined, model, reference_bodies_emitted=source_citations_emitted,
        )
        formatted = split_completed_proof_sentences(cited)
    from phase176_r3r56_cited_source_display_isolated.projection import (
        project_cited_sources,
    )
    markdown = "\n".join(formatted)
    projected = markdown if source_citations_emitted else project_cited_sources(markdown, model)
    from phase183_r5b4d5_owned_markdown import project_markdown_with_owners

    result, markdown_owners, _ = project_markdown_with_owners(
        formatted, model, split_owners, projected,
    )
    owned_result = None
    if markdown_owners is not None:
        from phase183_r5b4d5_post_split_suppression import project_owned_post_split_suppressions

        owned_result = project_owned_post_split_suppressions(result, model, markdown_owners)
    if owned_result is None:
        from phase179_r18_common_finite_order_renderer.projection import (
            project_redundant_group_order_lines,
        )
        result = project_redundant_group_order_lines(result, model)
        from phase171_r20r12_verified_cyclic_narrative.projection import (
            project_redundant_cyclic_conclusion,
        )
        result = project_redundant_cyclic_conclusion(result, model)
    else:
        # Ownership is complete for these two row-only stages. The remaining
        # compatibility citation APIs are outside this phase's contract.
        result, final_owners, _ = owned_result
    if cited_bindings_projected:
        return result, final_owners if owned_result is not None else None
    from phase176_r3r56_cited_source_display_isolated.projection import (
        project_cited_index_two_locator, project_cited_premise_bindings,
    )
    if not index_two_projected:
        result = project_cited_index_two_locator(result, model)
    return project_cited_premise_bindings(result, model), None


def _format_single_root_proof_sentences(lines, model, *, index_two_projected, cited_bindings_projected, source_citations_emitted, equation_owners, equation_protected):
    """Historical rows-only entry; do not grant owners to text-only callers."""
    rows, _ = _format_single_root_proof_sentences_with_owners(
        lines, model, index_two_projected=index_two_projected,
        cited_bindings_projected=cited_bindings_projected,
        source_citations_emitted=source_citations_emitted,
        equation_owners=equation_owners, equation_protected=equation_protected,
    )
    return rows


def _project_final_owned_exactness(lines, model, owners, *, coset_layouts=None):
    """The final owner-aware boundary, after all old compatibility checks."""
    if owners is None:
        return lines
    from phase183_r6b1_exactness_narrative import project_owned_exactness_narrative

    from phase183_r6b2_direct_consequence_narrative import project_owned_direct_consequence_narrative

    from phase183_r6b3_case_representative_narrative import project_owned_case_representative_narrative

    from phase183_r6b4_indeterminacy_narrative import project_owned_indeterminacy_narrative

    from phase183_r6b5_primary_membership_narrative import project_owned_primary_membership_narrative

    from phase183_r6b6_hopf_narrative import project_owned_hopf_narrative

    from phase183_r6b7_bracket_narrative import project_owned_bracket_narrative

    from phase183_r6b10a_bracket_alias import project_owned_bracket_alias

    from phase183_r6b10b_representative_alias import project_owned_representative_alias

    from phase183_r6b11a_representative_conclusion_reason import project_owned_representative_conclusion_reason

    from phase183_r6b11b_hopf_conclusion_reason import project_owned_hopf_conclusion_reason

    from phase183_r6b11c_projected_coset_reason import project_owned_projected_coset_reason

    from phase183_r6b11d_exactness_conclusion_narrative import project_owned_exactness_conclusion_narrative
    from phase183_r6b12a_low_dimensional_case_narrative import project_owned_low_dimensional_case_narrative

    rows, updated, _ = project_owned_exactness_narrative(lines, model, owners)
    rows, updated, _ = project_owned_direct_consequence_narrative(rows, model, updated)
    rows, updated, _ = project_owned_case_representative_narrative(rows, model, updated)
    rows, updated, _ = project_owned_indeterminacy_narrative(rows, model, updated)
    rows, updated, _ = project_owned_primary_membership_narrative(rows, model, updated)
    rows, updated, _ = project_owned_hopf_narrative(rows, model, updated)
    rows, updated, _ = project_owned_bracket_narrative(rows, model, updated)
    rows, updated, _ = project_owned_bracket_alias(rows, model, updated)
    rows, updated, alias_edits = project_owned_representative_alias(rows, model, updated)
    rows, updated, _ = project_owned_representative_conclusion_reason(rows, model, updated, alias_edits)
    rows, updated, _ = project_owned_hopf_conclusion_reason(rows, model, updated)
    rows, updated, coset_edits = project_owned_projected_coset_reason(rows, model, updated)
    rows, updated, _ = project_owned_exactness_conclusion_narrative(rows, model, updated)
    rows, updated, _ = project_owned_low_dimensional_case_narrative(rows, model, updated)
    if coset_layouts is not None:
        from phase183_r6b13a_projected_coset_equation_layout import bind_projected_coset_equation_layout
        coset_layouts.extend(bind_projected_coset_equation_layout(rows, model, updated, coset_edits))
    return rows


def format_complete_proof_sentences(lines: list[str], model, *, index_two_projected=False, cited_bindings_projected=False, source_citations_emitted=False, equation_owners=None, equation_protected=(), coset_layouts=None) -> list[str]:
    """Use the common owned equality pipeline before proof-shape presentation."""
    from phase165_r52_partial_proof import ProofSearchStatus

    if (getattr(model, 'status', None) is not ProofSearchStatus.COMPLETE
            or getattr(model, 'open_goals', ())):
        return lines
    from phase176_r3r55_equality_display_isolated.projection import project_owned_equality_chains

    compressed, owners = project_owned_equality_chains(
        lines, model, equation_owners, protected=equation_protected,
    )
    if model.root_index is None:
        from phase183_r3b_proof_sections import project_owned_proof_sections_with_owners

        sectioned, section_owners = project_owned_proof_sections_with_owners(
            compressed, model, owners,
        )
        section_rows = tuple(sectioned)
        result, final_owners = _split_tracked_or_legacy_with_owners(
            sectioned, section_owners, section_rows, section_rows, model=model,
        )
        return _project_final_owned_exactness(result, model, final_owners, coset_layouts=coset_layouts)
    kwargs = dict(index_two_projected=index_two_projected,
                  cited_bindings_projected=cited_bindings_projected,
                  source_citations_emitted=source_citations_emitted,
                  equation_protected=equation_protected)
    result, final_owners = _format_single_root_proof_sentences_with_owners(
        compressed, model, equation_owners=owners, **kwargs,
    )
    if compressed is not lines:
        # Old text-only passes cannot transfer a merged row's ownership.
        # Use exact rows only as a veto, never to grant mathematical evidence.
        from phase178_r17r3_common_renderer.projection import group_emission_owners

        merged = [text for _, (text, members) in sorted(group_emission_owners(owners, compressed).items())
                  if len(members) > 1]
        if merged:
            begin = [i for i, text in enumerate(result) if text == '証明']
            end = [i for i, text in enumerate(result) if text == '□']
            if (len(begin) != 1 or len(end) != 1 or begin[0] >= end[0]
                    or any(compressed.count(text) != 1 or result.count(text) != 1 for text in merged)
                    or any(not begin[0] < result.index(text) < end[0] for text in merged)
                    or [result.index(text) for text in merged] != sorted(result.index(text) for text in merged)):
                result, final_owners = _format_single_root_proof_sentences_with_owners(
                    lines, model, equation_owners=equation_owners, **kwargs,
                )
    return _project_final_owned_exactness(result, model, final_owners, coset_layouts=coset_layouts)
