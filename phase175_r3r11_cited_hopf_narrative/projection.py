"""Source-bound reference and Hopf-chain display for a completed Proof Tree.

No goal, mathematical premise, rule, source registration, or ProofStep is added.
A presentation is modified only if exact cited GIVENs and a fully established
right-Hopf composition ancestry are present. Otherwise it remains untouched.
"""
from __future__ import annotations

import re

from expression import Composition, MapApplication, Suspension, Zero
from map_facts import EHP_H_MAP
from phase165_r14_r6_generic_iso import GeneratorImage
from phase168_r3_3_proof_narrative_model import (
    narrative_graph_context, narrative_step_locator, root_ancestor_step_indices,
)
from phase168_r3_27_typed_statement_projection import typed_sentence
from proof import ProofRule, Relation, RelationType


def _completed_scope(model: object) -> frozenset[int] | None:
    """Use the common exact graph for one completed root; no synthetic ancestry."""
    if type(getattr(model, "root_index", None)) is not int:
        return None
    context = narrative_graph_context(model)
    return None if context is None else context[0]


def _source_citation(model, scope: frozenset[int], *, statement_type: type,
                     assertion_id: str, reference_id: str, locator: str,
                     allow_provenance_fallback: bool = False):
    """Bind a real cited GIVEN to a typed, used, source-screened proof leaf.

    Prefer the precise registry IDs. The historical Proposition 2.2 path can
    carry only the original ProofStep's attached LiteratureReference in the
    Narrative Model. Its fallback requires the exact proved source leaf,
    citation membership, and verified source-rule identity; a bare locator
    alone never supplies a fact.
    """
    def namespace_prefixes(values, expected):
        prefixes = set()
        for value in values:
            match = re.fullmatch(r"(shared:[0-9]+:)" + re.escape(expected), value)
            if match is not None:
                prefixes.add(match.group(1))
        return prefixes

    citations = getattr(model, "citations", ())
    # The shared registry prefixes both IDs with the same source index.
    # Require a unique pair in a unique citation; a suffix alone is not evidence.
    namespaced = [citation for citation in citations
                  if citation.reference.locator == locator
                  and len(namespace_prefixes(citation.assertion_ids, assertion_id)
                          & namespace_prefixes(citation.reference_ids, reference_id)) == 1]
    namespace_citation = namespaced[0] if len(namespaced) == 1 else None
    matches = []
    namespace_matches = []
    for citation in citations:
        if citation.reference.locator != locator:
            continue
        for i in citation.step_indices:
            if (i not in scope or type(model.steps[i].conclusion) is not statement_type
                    or model.steps[i].rule is not ProofRule.GIVEN
                    or model.steps[i].premises
                    or citation.number not in model.step_citation_numbers[i]):
                continue
            registered = (assertion_id in citation.assertion_ids
                          and reference_id in citation.reference_ids)
            if not registered and allow_provenance_fallback:
                source = model.steps[i].inference_rule
                reference = getattr(source, "literature_reference", None)
                registered = (
                    statement_type.__name__ == "TodaProp22RightFormula"
                    and getattr(source, "name", None)
                    == "Toda Proposition 2.2 right-Hopf source"
                    and getattr(reference, "locator", None) == locator
                    and locator == "Proposition 2.2"
                )
            if registered:
                matches.append((citation, i))
            elif citation is namespace_citation:
                namespace_matches.append((citation, i))
    # Preserve the legacy direct/provenance path, including its ambiguity guard.
    if matches:
        return matches[0] if len(matches) == 1 else None
    return namespace_matches[0] if len(namespace_matches) == 1 else None


def _reference_body_edits(model, scope: frozenset[int], *, merged_zero=False, right_formula=True):
    """Bind the shared source clauses to actual cited GIVENs, before prose."""
    from phase175_r3r9_lemma57_explicit_public.source import (
        ASSERTION_ID as LEMMA_ASSERTION,
        REFERENCE_ID as LEMMA_REFERENCE,
        PARTICULAR_CLAUSE,
        TodaLemma57ExplicitNuPrimeZero,
    )
    from phase171_r2h_prop22_cited_hopf.source import (
        ASSERTION_ID as PROP_ASSERTION,
        REFERENCE_ID as PROP_REFERENCE,
        RIGHT_FORMULA,
        TodaProp22RightFormula,
    )

    wanted = (
        (TodaLemma57ExplicitNuPrimeZero, LEMMA_ASSERTION, LEMMA_REFERENCE,
         "Lemma 5.7", "$" + PARTICULAR_CLAUSE + "$."),
        (TodaProp22RightFormula, PROP_ASSERTION, PROP_REFERENCE,
         "Proposition 2.2", "$" + re.sub(
             r" +", " ", RIGHT_FORMULA
             .replace(r"\ =\ ", "=")) + "$."),
    )
    edits = []
    for source_type, assertion, reference, locator, sentence in wanted:
        is_right_formula = source_type is TodaProp22RightFormula
        if is_right_formula and not right_formula:
            continue
        found = _source_citation(
            model, scope, statement_type=source_type,
            assertion_id=assertion, reference_id=reference, locator=locator,
            allow_provenance_fallback=is_right_formula,
        )
        if found is None:
            continue
        citation, index = found
        if model.steps[index].conclusion != source_type():
            continue
        # The explicit zero clause can supplement a merged source block.
        # For the right-Hopf formula keep existing typed bodies authoritative.
        if citation.statement_bodies and (is_right_formula or not merged_zero):
            continue
        edits.append((citation, sentence))
    return tuple(edits)


def _reference_body_lines(lines: list[str], model, scope: frozenset[int]):
    """Historical reference insertion API, sharing the typed clause plan."""
    output = list(lines)
    if output.count("証明") != 1:
        return output
    proof_boundary = output.index("証明")
    for citation, sentence in _reference_body_edits(model, scope):
        header = f"**[R{citation.number}] {citation.reference.locator}.**"
        indices = [i for i, text in enumerate(output[:proof_boundary]) if text == header]
        if len(indices) != 1:
            continue
        insert_at = indices[0] + 1
        if sentence not in output[indices[0]:proof_boundary]:
            output[insert_at:insert_at] = ["", sentence]
            proof_boundary += 2
    return output


def _normalized_zero_image_edit(lines: list[str], model, scope: frozenset[int]):
    """Return a checked (step index, position, replacement) for the existing zero-image display."""
    from phase175_r3r9_lemma57_explicit_public.source import (
        ASSERTION_ID, REFERENCE_ID, TodaLemma57ExplicitNuPrimeZero,
    )
    found = _source_citation(
        model, scope, statement_type=TodaLemma57ExplicitNuPrimeZero,
        assertion_id=ASSERTION_ID, reference_id=REFERENCE_ID, locator="Lemma 5.7",
    )
    if found is None:
        return None
    citation, source_index = found
    steps = model.steps
    candidates = (
        (i, step) for i, step in enumerate(steps)
        if i in scope and step.rule is ProofRule.INFERENCE
        and isinstance(step.conclusion, GeneratorImage)
        and isinstance(step.conclusion.target_generator, Zero)
        and isinstance(step.conclusion.source_generator, Composition)
        and len(step.premises) == 1
        and step.premises[0] is steps[source_index]
    )
    candidates = tuple(candidates)
    if len(candidates) != 1:
        return None
    index, step = candidates[0]
    sentence = typed_sentence(step.conclusion, step)
    if sentence is None or not sentence.startswith("$E(") or not sentence.endswith(")=0$."):
        return None
    original = f"[R{citation.number}]より, " + sentence
    try:
        proof_start = lines.index("証明") + 1
    except ValueError:
        return None
    occurrences = [i for i in range(proof_start, len(lines)) if lines[i] == original]
    if len(occurrences) == 1:
        from toda_human_readable_renderer import render_toda_public_group_generator_latex
        try:
            latex = render_toda_public_group_generator_latex(step.conclusion.source_generator)
        except (TypeError, ValueError):
            return None
        if latex and '\n' not in latex and '\r' not in latex:
            return index, occurrences[0], f"[R{citation.number}]より, $E({latex})=0$."
    return None

def _project_normalized_zero_image(lines, model, scope, owners=None):
    """Apply one typed edit; retain owners only through an explicitly checked occurrence."""
    from phase178_r17r3_common_renderer.projection import (
        ProjectionRows, group_emission_owners,
    )

    edit = _normalized_zero_image_edit(lines, model, scope)
    result = list(lines)
    if edit is not None:
        index, pos, replacement = edit
        result[pos] = replacement
    if not isinstance(owners, dict) or not owners:
        return result, None
    try:
        groups = group_emission_owners(owners, lines)
        updated = dict(owners)
        if edit is None:
            return result, updated
        if (lines.count("証明") != 1 or lines.count("□") != 1
                or not lines.index("証明") < pos < lines.index("□")
                or groups.get(pos) != (lines[pos], (index,))
                or type(owners.get(index)) is not tuple
                or owners[index] != (pos, lines[pos])
                or len(owners[index]) != 2):
            return result, None
        output = ProjectionRows(lines)
        output.replace(pos, pos + 1, [replacement], [pos])
        projected = output.synchronize(lines, updated)
        if (projected != result or set(updated) != set(owners)
                or updated[index] != (pos, replacement)):
            return result, None
        group_emission_owners(updated, projected)
        return projected, updated
    except (TypeError, ValueError):
        return result, None


def _normalized_zero_image(lines: list[str], model, scope: frozenset[int]):
    """Historical text-only compatibility entry for the shared checked edit."""
    return _project_normalized_zero_image(lines, model, scope)[0]


def _unique_conclusion(model, scope: frozenset[int], conclusion, rule: ProofRule):
    matches = tuple(
        (i, step) for i, step in enumerate(model.steps)
        if i in scope and step.conclusion == conclusion and step.rule is rule
    )
    return matches[0] if len(matches) == 1 else None


def _ancestor_citation(model, scope: frozenset[int], step, expected_type: type):
    """Find one citation by reaching a typed GIVEN through exact recorded premises."""
    try:
        index = narrative_step_locator(model.steps)(step)
        if index not in scope:
            return None
        ancestry = root_ancestor_step_indices(model.steps, index, allow_equal=False)
    except ValueError:
        return None
    if not ancestry.issubset(scope):
        return None
    source_numbers = {
        number for i in ancestry
        if model.steps[i].rule is ProofRule.GIVEN
        and type(model.steps[i].conclusion) is expected_type
        for number in model.step_citation_numbers[i]
    }
    return next(iter(source_numbers)) if len(source_numbers) == 1 else None


def _rendered_sentence(step):
    """Reproduce a sentence only from the exact typed conclusion."""
    sentence = typed_sentence(step.conclusion, step)
    if sentence is not None:
        return sentence
    from web_group_proof_common import _group_proof_statement_latex
    latex, fallback = _group_proof_statement_latex(step.conclusion)
    if latex is None or fallback is not None:
        return None
    return f"${latex}$."


def _unique_display_index(lines: list[str], boundary: int, sentence: str):
    if not sentence:
        return None
    matches = [i for i in range(boundary, len(lines))
               if lines[i] == sentence or lines[i].endswith(sentence)]
    return matches[0] if len(matches) == 1 else None


def _render_verified_hopf_chain_math(hopf, formula, substituted, tail, final, given):
    """Render the existing typed equality edges, never concatenate generators.

    The caller has already verified source ownership and root ancestry. These
    additional endpoint checks concern only this compact display. Keep ordinary
    parentheses for compatibility with the existing one-line Hopf layout.
    """
    from toda_human_readable_renderer import render_toda_expression_latex

    relations = (hopf, formula, substituted, tail, final, given)
    if any(type(r) is not Relation or r.relation_type is not RelationType.EQUALITY
           for r in relations):
        return None
    if (hopf.rhs != formula.lhs or formula.lhs != substituted.lhs
            or substituted.rhs != tail.lhs or final.lhs != hopf.lhs
            or final.rhs != tail.rhs
            or not isinstance(formula.rhs, Composition)
            or not isinstance(substituted.rhs, Composition)
            or formula.rhs.left != given.lhs
            or substituted.rhs.left != given.rhs
            or formula.rhs.right != substituted.rhs.right):
        return None
    terms = (hopf.lhs, hopf.rhs, formula.rhs, substituted.rhs, tail.rhs)
    try:
        rendered = tuple(render_toda_expression_latex(term) for term in terms)
    except (TypeError, ValueError):
        return None
    if any(not value or any(c in value for c in ('=', '$', '\n', '\r'))
           for value in rendered):
        return None
    return '='.join(value.replace(r'\left(', '(').replace(r'\right)', ')')
                    for value in rendered)


def _merge_owned_hopf_chain(lines, owners, selected, summary, result):
    """Merge only the ordinary owners of the selected, contiguous proof rows."""
    from phase178_r17r3_common_renderer.projection import (
        MergedEmissionOwner, ProjectionRows, group_emission_owners,
    )

    try:
        ordered = sorted(selected)
        positions = tuple(pos for pos, _ in ordered)
        indices = tuple(index for _, index in ordered)
        if (len(positions) < 2 or len(set(positions)) != len(positions)
                or len(set(indices)) != len(indices)
                or lines.count("証明") != 1 or lines.count("□") != 1
                or not lines.index("証明") < positions[0] < positions[-1] < lines.index("□")
                or tuple(pos for pos in range(positions[0], positions[-1] + 1)
                         if lines[pos].strip()) != positions):
            return None
        groups = group_emission_owners(owners, lines)
        if any(groups.get(pos) != (lines[pos], (index,))
               or type(owners.get(index)) is not tuple
               or owners[index] != (pos, lines[pos]) for pos, index in ordered):
            return None
        projected, updated = ProjectionRows.merge_owned_interval(
            lines, owners, positions[0], positions[-1] + 1, summary,
        )
        merged = MergedEmissionOwner(positions[0], summary, indices)
        if (not _same_row_occurrences(projected, result)
                or set(updated) != set(owners)
                or any(updated[index] != merged for index in indices)):
            return None
        group_emission_owners(updated, projected)
        return updated
    except (TypeError, ValueError, IndexError):
        return None


def _verified_hopf_chain_lines(lines: list[str], model, scope: frozenset[int],
                               owners=None, publish=None):
    """Summarize only a verified right-Hopf chain actually used by the root.

    The final Hopf image and the specialized right-Hopf equation must each be
    distinct proved INFERENCE steps. Both must descend from the cited general
    Proposition 2.2, the separately cited H(alpha) value and the eta-family
    suspension witness. Only matching uncited intermediate proof equations
    are omitted. No new equality, citation, or proof step is constructed.
    """
    from phase165_r12_r20_eta_definition import TodaEtaFamilyGeneralDefinition
    from phase171_r2h_prop22_cited_hopf.source import (
        ASSERTION_ID, REFERENCE_ID, TodaProp22RightFormula,
    )
    from phase171_r2i_eta_hopf_bridge.source import _make_chain
    from phase175_r3r9_lemma57_explicit_public.source import (
        ASSERTION_ID as LEMMA_ASSERTION_ID,
        REFERENCE_ID as LEMMA_REFERENCE_ID,
        TodaLemma57ExplicitNuPrimeZero,
    )

    result = list(lines)
    if result.count("証明") != 1:
        return result
    # Phase 172 already provides a compact Hopf chain for other complete
    # roots.  Do not collapse that previously approved presentation a second
    # time.  This additional single equation is only for a completed root
    # with the separately cited *and derived* Lemma 5.7 zero-image bridge.
    # No group dimensions, reference numbers or text-only labels are matched.
    lemma_source = _source_citation(
        model, scope, statement_type=TodaLemma57ExplicitNuPrimeZero,
        assertion_id=LEMMA_ASSERTION_ID, reference_id=LEMMA_REFERENCE_ID,
        locator="Lemma 5.7",
    )
    if lemma_source is None:
        return result
    _, lemma_index = lemma_source
    zero_bridges = tuple(
        step for i, step in enumerate(model.steps)
        if i in scope and step.rule is ProofRule.INFERENCE
        and isinstance(step.conclusion, GeneratorImage)
        and isinstance(step.conclusion.target_generator, Zero)
        and isinstance(step.conclusion.source_generator, Composition)
        and len(step.premises) == 1
        and step.premises[0] is model.steps[lemma_index]
    )
    if len(zero_bridges) != 1:
        return result
    boundary = result.index("証明") + 1
    prop_source = _source_citation(
        model, scope, statement_type=TodaProp22RightFormula,
        assertion_id=ASSERTION_ID, reference_id=REFERENCE_ID,
        locator="Proposition 2.2", allow_provenance_fallback=True,
    )
    if prop_source is None:
        return result
    prop_citation, prop_index = prop_source

    for given_index in sorted(scope):
        hopf_given = model.steps[given_index]
        if (hopf_given.rule is not ProofRule.GIVEN
                or not isinstance(hopf_given.conclusion, Relation)
                or hopf_given.conclusion.relation_type is not RelationType.EQUALITY):
            continue
        chain = _make_chain(hopf_given.conclusion)
        if chain is None:
            continue
        hopf_numbers = model.step_citation_numbers[given_index]
        if len(hopf_numbers) != 1:
            continue
        hopf_number = hopf_numbers[0]
        if not any(
            cite.number == hopf_number and given_index in cite.step_indices
            for cite in model.citations
        ):
            continue

        formula = Relation(
            lhs=chain.cited_hopf.lhs,
            rhs=Composition(
                MapApplication(EHP_H_MAP, chain.alpha), Suspension(chain.beta),
            ),
            relation_type=RelationType.EQUALITY,
        )
        witnesses = {
            "witness": chain.generator_suspension,
            "formula": formula,
            "conclusion": chain.conclusion,
        }
        located = {
            name: _unique_conclusion(model, scope, claim, ProofRule.INFERENCE)
            for name, claim in witnesses.items()
        }
        if any(item is None for item in located.values()):
            continue
        indices = {name: pair[0] for name, pair in located.items()}
        steps = {name: pair[1] for name, pair in located.items()}

        try:
            final_ancestry = root_ancestor_step_indices(
                model.steps, indices["conclusion"], allow_equal=False,
            )
            formula_ancestry = root_ancestor_step_indices(
                model.steps, indices["formula"], allow_equal=False,
            )
        except ValueError:
            continue
        # Verify real premise ownership. This also prevents independently
        # proven, similarly rendered equations from being silently conflated.
        if (not {given_index, prop_index, indices["witness"],
                 indices["formula"]}.issubset(final_ancestry)
                or prop_index not in formula_ancestry):
            continue
        eta_number = _ancestor_citation(
            model, scope, steps["witness"], TodaEtaFamilyGeneralDefinition,
        )
        if (eta_number is None
                or len({eta_number, prop_citation.number, hopf_number}) != 3):
            continue
        if any(model.step_citation_numbers[indices[name]]
               for name in ("formula", "conclusion")):
            continue

        anchors = {
            name: _unique_display_index(
                result, boundary, _rendered_sentence(steps[name]),
            )
            for name in ("witness", "formula", "conclusion")
        }
        hopf_anchor = _unique_display_index(
            result, boundary, _rendered_sentence(hopf_given),
        )
        if any(i is None for i in anchors.values()) or hopf_anchor is None:
            continue
        if not (anchors["witness"] < anchors["formula"] < hopf_anchor
                < anchors["conclusion"]):
            continue

        # An inline equality chain is legitimate only if every intermediate
        # equality actually occurs as an uncited derived step in this root.
        # It is not enough to reconstruct a plausible equation from labels.
        required_equalities = (
            chain.eta_forward, chain.eta_backward,
            chain.alpha_composition, chain.hopf_composition,
            chain.cited_hopf, chain.intermediate, chain.beta_composition,
        )
        required_indices = []
        for equality in required_equalities:
            found = _unique_conclusion(
                model, scope, equality, ProofRule.INFERENCE,
            )
            if (found is None or found[0] not in final_ancestry
                    or model.step_citation_numbers[found[0]]):
                break
            required_indices.append(found[0])
        if len(required_indices) != len(required_equalities):
            continue

        hidden_indices = []
        hidden_owners = []
        for name, claim in (
            ("forward", chain.eta_forward),
            ("backward", chain.eta_backward),
            ("alpha", chain.alpha_composition),
            ("hopf", chain.hopf_composition),
            ("cited", chain.cited_hopf),
            ("intermediate", chain.intermediate),
            ("beta", chain.beta_composition),
        ):
            located_step = _unique_conclusion(
                model, scope, claim, ProofRule.INFERENCE,
            )
            if located_step is None or located_step[0] not in final_ancestry:
                continue
            if model.step_citation_numbers[located_step[0]]:
                continue
            display_index = _unique_display_index(
                result, boundary, _rendered_sentence(located_step[1]),
            )
            if display_index is None or result[display_index].startswith("[R"):
                continue
            if not (anchors["witness"] < display_index
                    < anchors["conclusion"]):
                continue
            hidden_indices.append(display_index)
            hidden_owners.append((display_index, located_step[0]))
        if len(hidden_indices) != len(set(hidden_indices)):
            continue
        # All inputs below are actual, ancestry-checked proof conclusions.
        chain_math = _render_verified_hopf_chain_math(
            model.steps[required_indices[3]].conclusion,
            steps["formula"].conclusion,
            model.steps[required_indices[4]].conclusion,
            model.steps[required_indices[6]].conclusion,
            steps["conclusion"].conclusion,
            hopf_given.conclusion,
        )
        if chain_math is None:
            continue
        tags = ", ".join(f"[R{n}]" for n in (
            eta_number, prop_citation.number, hopf_number,
        ))
        summary = f"{tags}より, ${chain_math}$."
        omitted = set(hidden_indices)
        omitted.update((
            anchors["witness"], anchors["formula"], hopf_anchor,
        ))
        if anchors["conclusion"] in omitted:
            continue
        changed: list[str] = []
        for i, line in enumerate(result):
            if i in omitted:
                continue
            if i == anchors["conclusion"]:
                changed.append(summary)
            else:
                changed.append(line)
        # Suppressed equations can leave adjacent empty paragraphs. This is
        # presentation-only and applies only after verified compression.
        projected = [line for i, line in enumerate(changed)
                     if line or i == 0 or changed[i - 1] != ""]
        if owners and callable(publish):
            selected = hidden_owners + [
                (anchors[name], indices[name]) for name in
                ("witness", "formula", "conclusion")
            ] + [(hopf_anchor, given_index)]
            updated = _merge_owned_hopf_chain(result, owners, selected, summary, projected)
            if updated is not None:
                publish(projected, updated)
        return projected
    return result


def _same_row_occurrences(before, after):
    """Check identity without reconstructing ownership from equal strings."""
    return len(before) == len(after) and all(a is b for a, b in zip(before, after))


def _run_owned_summary_stage(project, lines, owners, *args):
    """Accept only an unchanged occurrence sequence or an explicit checked edit."""
    if not owners:
        return project(lines, *args), None
    before = tuple(lines)
    published = []

    def publish(rows, updated):
        published.append((tuple(rows), updated))

    result = project(lines, *args, owners, publish)
    if _same_row_occurrences(before, result):
        return result, dict(owners)
    if (len(published) == 1 and _same_row_occurrences(published[0][0], result)
            and set(published[0][1]) == set(owners)):
        return result, published[0][1]
    return result, None


def _source_and_hopf_summary_projection(lines, model, *, reference_bodies_emitted=False, owners=None):
    """Share the text pipeline and retain only explicitly verified ownership."""
    scope = _completed_scope(model)
    if scope is None:
        return list(lines), None
    from phase175_r3r12_hopf_conclusion.projection import (
        project_verified_hopf_lift_conclusion,
    )

    original = tuple(lines)
    with_sources = lines if reference_bodies_emitted else _reference_body_lines(lines, model, scope)
    current_owners = owners if _same_row_occurrences(original, with_sources) else None
    normalized, updated = _project_normalized_zero_image(with_sources, model, scope, current_owners)
    summary, updated = _run_owned_summary_stage(
        _verified_hopf_chain_lines, normalized, updated, model, scope,
    )
    result, updated = _run_owned_summary_stage(
        project_verified_hopf_lift_conclusion, summary, updated, model,
    )
    return result, updated


def project_verified_source_and_hopf_summary(
    lines: list[str], model, *, reference_bodies_emitted=False,
) -> list[str]:
    """Keep the historical list-only API and the original display."""
    return _source_and_hopf_summary_projection(
        lines, model, reference_bodies_emitted=reference_bodies_emitted,
    )[0]


def project_owned_source_and_hopf_summary(lines, model, owners, *, reference_bodies_emitted=False):
    """Return rows and a checked map, or None for an uncertified occurrence change."""
    return _source_and_hopf_summary_projection(
        lines, model, reference_bodies_emitted=reference_bodies_emitted, owners=owners,
    )
