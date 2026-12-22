"""Display-only local alias for a repeated, proved Toda bracket."""
from __future__ import annotations

import re
from typing import NamedTuple

from expression import TodaBracket
from phase168_r3_29_order_projection import project_step_representatives
from phase168_r3_3_proof_narrative_model import narrative_graph_context
from phase178_r17r3_common_renderer.projection import MergedEmissionOwner, group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_double import CaseClaim, DefinedBracket, ProjectedBracketCoset, ProjectedBracketSingleton
from phase183_r6b1_exactness_narrative import _checked_section_headings, _citation_labels
from phase183_r6b2_direct_consequence_narrative import _expr
from toda_rules import (TodaBracketMembershipStatement,
                        TodaLemma52BracketCompositionMembershipStatement,
                        TodaLemma52BracketRepresentativeStatement)


class BracketAliasEdit(NamedTuple):
    position: int
    keys: tuple[int, ...]
    before: str
    after: str
    occurrences: int
    defines_alias: bool


def _bracket_of(claim):
    """Only the explicitly typed bracket-bearing claims in the owned proof."""
    if type(claim) is CaseClaim:
        return _bracket_of(claim.statement)
    if type(claim) in (DefinedBracket, TodaBracketMembershipStatement,
                       TodaLemma52BracketCompositionMembershipStatement):
        return claim.bracket
    if type(claim) in (TodaLemma52BracketRepresentativeStatement,
                       ProjectedBracketCoset, ProjectedBracketSingleton):
        return _bracket_of(claim.membership)
    return None


def _math_parts(row):
    parts = row.split("$")
    if len(parts) % 2 != 1 or any(not s for s in parts[1::2]):
        raise ValueError("unexpected math delimiters")
    return parts


def _math_count(row, expression):
    return sum(p.count(expression) for p in _math_parts(row)[1::2])


def _alias_row(row, expression):
    parts = _math_parts(row)
    for i in range(1, len(parts), 2):
        parts[i] = parts[i].replace(expression, "B")
    return "$".join(parts)


def project_owned_bracket_alias(lines, model, owners):
    """Introduce B once and replace only matched math spans in one proof section.

    A complete multi-root proof, unique replayed definition and signed
    membership predecessor, exact per-row typed occurrence coverage, no symbol
    collision and unchanged ownership are required; otherwise keep all rows.
    """
    unchanged = (lines, owners, ())
    try:
        if model.root_index is not None or not owners:
            return unchanged
        reps = project_step_representatives(model, preserve_recorded_indices=False)
        context = narrative_graph_context(model, representatives=reps)
        if context is None:
            return unchanged
        scope, raw_parents, _, _ = context
        roots = tuple(model.root_indices)
        if (not roots or any(k not in owners or k not in scope or reps[k] != k for k in roots)
                or any(k not in scope or reps[k] != k for k in owners)
                or not _checked_section_headings(lines, model, owners, reps, raw_parents, roots)
                or lines.count("証明") != 1 or lines.count("□") != 1):
            return unchanged
        begin, end = lines.index("証明"), lines.index("□")
        if not begin < end:
            return unchanged
        groups = group_emission_owners(owners, lines)
        defs = [k for k in owners if type(model.steps[k].conclusion) is DefinedBracket]
        if len(defs) != 1:
            return unchanged
        definition = defs[0]
        bracket = model.steps[definition].conclusion.bracket
        if type(bracket) is not TodaBracket or bracket.index != 1:
            return unchanged
        parents = tuple(tuple(reps[p] for p in ps) for ps in raw_parents)
        if len(parents[definition]) != 1:
            return unchanged
        seed, = parents[definition]
        if seed not in owners:
            return unchanged
        claim = model.steps[seed].conclusion
        if (type(claim) is not TodaLemma52BracketCompositionMembershipStatement
                or claim.bracket != bracket or claim.bracket_sign != -1
                or claim.bracket_suspension_exponent != 0
                or not all(replayable_inference(model.steps[k].conclusion, model.steps[k])
                           for k in (seed, definition))):
            return unchanged
        first = owners[seed][0]
        define_pos = owners[definition][0]
        if not begin < first < define_pos < end:
            return unchanged
        headings = [p for p in range(begin + 1, end)
                    if lines[p].startswith("### (") and lines[p].endswith(") の証明")]
        earlier = [p for p in headings if p < first]
        if not earlier:
            return unchanged
        section_start = earlier[-1]
        section_end = next((p for p in headings if p > first), end)
        if not section_start < first < define_pos < section_end:
            return unchanged

        # Check the symbol globally inside the proof and on cited math: a local
        # notation must not shadow an existing B or leak outside its section.
        if any(re.search(r"(?<![A-Za-z])B(?![A-Za-z])", part)
               for row in lines for part in _math_parts(row)[1::2]):
            return unchanged
        rendered = _expr(bracket)
        if not isinstance(rendered, str) or not rendered:
            return unchanged
        protected = set(roots) | set(model.hypothesis_indices)
        output = list(lines)
        updated = dict(owners)
        edits = []
        types_seen = set()
        for pos in range(begin + 1, end):
            row = lines[pos]
            count = _math_count(row, rendered)
            if not count:
                continue
            if not first <= pos < section_end or pos not in groups:
                return unchanged
            text, keys = groups[pos]
            if text != row or protected.intersection(keys):
                return unchanged
            matching = []
            for k in keys:
                typed = model.steps[k].conclusion
                if not replayable_inference(typed, model.steps[k]):
                    return unchanged
                if _bracket_of(typed) == bracket:
                    matching.append(k)
                    types_seen.add(type(typed))
            if len(matching) != count:
                return unchanged
            replacement = _alias_row(row, rendered)
            # Expanding the local symbol must recover the original math spans.
            restored = _math_parts(replacement)
            for i in range(1, len(restored), 2):
                restored[i] = restored[i].replace("B", rendered)
            if "$".join(restored) != row:
                return unchanged
            introduces = pos == first
            if introduces:
                replacement = f"$B={rendered}$ とおくと, " + replacement
            if _citation_labels(replacement) != _citation_labels(row):
                return unchanged
            output[pos] = replacement
            value = (pos, replacement) if len(keys) == 1 else MergedEmissionOwner(pos, replacement, keys)
            for k in keys:
                updated[k] = value
            edits.append(BracketAliasEdit(pos, keys, row, replacement, count, introduces))
        required = {DefinedBracket, CaseClaim, TodaBracketMembershipStatement,
                    TodaLemma52BracketCompositionMembershipStatement,
                    TodaLemma52BracketRepresentativeStatement, ProjectedBracketCoset, ProjectedBracketSingleton}
        if (not edits or edits[0].position != first or not required <= types_seen
                or sum(e.defines_alias for e in edits) != 1):
            return unchanged
        # Do not omit a typed owned occurrence because its rendering changed.
        edited_keys = {k for e in edits for k in e.keys}
        if any(_bracket_of(model.steps[k].conclusion) == bracket and k not in edited_keys
               for k in owners):
            return unchanged
        checked = group_emission_owners(updated, output)
        if (set(updated) != set(owners) or set(checked) != set(groups)
                or any(checked[p][1] != groups[p][1] for p in groups)
                or not _checked_section_headings(output, model, updated, reps, raw_parents, roots)):
            return unchanged
        return output, updated, tuple(edits)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return unchanged
