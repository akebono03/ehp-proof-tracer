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


def split_owned_proof_sentences(lines: list[str], owners: dict) -> tuple[list[str], dict]:
    """Return new rows and synchronized owners without mutating either input."""
    from phase178_r17r3_common_renderer.projection import (
        ProjectionRows, group_emission_owners,
    )

    groups = group_emission_owners(owners, lines)
    output = ProjectionRows(lines)
    changes = [(pos, block) for pos, block in _proof_sentence_blocks(lines)
               if len(block) > 1]
    for pos, block in reversed(changes):
        if pos in groups:
            output.expand_owned_row(pos, block)
        else:
            output.replace(pos, pos + 1, block, [None] * len(block))
    updated = owners.copy()
    rows = output.synchronize(lines, updated)
    group_emission_owners(updated, rows)
    return rows, updated


def project_cited_double_image(lines: list[str], model) -> list[str]:
    """Historical API for callers without emission ownership."""
    from phase179_r33_common_equality_chain_renderer.projection import project_cited_substitution

    return project_cited_substitution(lines, model, None, legacy=True)


def _split_tracked_or_legacy(lines, owners, grouped_rows, combined_rows):
    """Carry checked row identities only across unchanged text-only passes."""
    if not owners or any(
        len(stage) != len(grouped_rows)
        or any(left is not right for left, right in zip(grouped_rows, stage))
        for stage in (combined_rows, lines)
    ):
        return split_completed_proof_sentences(lines)
    from phase178_r17r3_common_renderer.projection import (
        ExpandedEmissionOwner, MergedEmissionOwner,
    )

    indivisible = set()
    for entry in owners.values():
        if isinstance(entry, MergedEmissionOwner):
            indivisible.add(entry.position)
        elif isinstance(entry, ExpandedEmissionOwner):
            indivisible.update(pos for pos, _ in entry.rows)
    if indivisible and any(pos in indivisible and len(block) > 1
                           for pos, block in _proof_sentence_blocks(lines)):
        return split_completed_proof_sentences(lines)
    # The checked map applies to this boundary only. Subsequent text-only
    # elisions have no ownership contract and must not reuse these offsets.
    rows, _ = split_owned_proof_sentences(lines, owners)
    return rows


def _format_single_root_proof_sentences(lines, model, *, index_two_projected, cited_bindings_projected, source_citations_emitted, equation_owners, equation_protected):
    """Retain the historical single-root formatting passes, without new inference."""
    from phase174_r3_r7_r70_verified_narrative_projection.projection import (
        project_verified_general_narrative,
    )
    from phase175_r3r11_cited_hopf_narrative.projection import (
        project_owned_source_and_hopf_summary, project_verified_source_and_hopf_summary,
    )
    from phase179_r33_common_equality_chain_renderer.projection import project_cited_substitution

    owners = None
    if equation_owners is None:
        grouped = combine_adjacent_verified_eta_sentences(project_cited_double_image(lines, model), model)
    else:
        owners = dict(equation_owners) if isinstance(equation_owners, dict) else {}
        double = project_cited_substitution(lines, model, owners)
        grouped = project_owned_cited_equations(double, model, owners, equation_protected)
    grouped_rows = tuple(grouped)
    combined = project_verified_general_narrative(grouped, model)
    combined_rows = tuple(combined)
    if (owners and len(grouped_rows) == len(combined_rows)
            and all(a is b for a, b in zip(grouped_rows, combined_rows))):
        cited, updated = project_owned_source_and_hopf_summary(
            combined, model, owners, reference_bodies_emitted=source_citations_emitted,
        )
        # The owned summary returns a validated map for these exact new rows;
        # any other occurrence-changing text pass explicitly declines it.
        cited_rows = tuple(cited)
        formatted = _split_tracked_or_legacy(cited, updated, cited_rows, cited_rows)
    else:
        cited = project_verified_source_and_hopf_summary(
            combined, model, reference_bodies_emitted=source_citations_emitted,
        )
        formatted = _split_tracked_or_legacy(cited, owners, grouped_rows, combined_rows)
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


def format_complete_proof_sentences(lines: list[str], model, *, index_two_projected=False, cited_bindings_projected=False, source_citations_emitted=False, equation_owners=None, equation_protected=()) -> list[str]:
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
        from phase183_r3b_proof_sections import project_owned_proof_sections

        sectioned = project_owned_proof_sections(compressed, model, owners)
        return split_completed_proof_sentences(sectioned)
    kwargs = dict(index_two_projected=index_two_projected,
                  cited_bindings_projected=cited_bindings_projected,
                  source_citations_emitted=source_citations_emitted,
                  equation_protected=equation_protected)
    result = _format_single_root_proof_sentences(compressed, model, equation_owners=owners, **kwargs)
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
                return _format_single_root_proof_sentences(lines, model, equation_owners=equation_owners, **kwargs)
    return result
