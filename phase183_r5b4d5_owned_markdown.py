"""Carry exact emission ownership through the four existing Markdown projections.

The legacy projectors remain the typed eligibility and display authorities.
Only actual recorded step keys and explicit positional edits can move owners.
A failed ownership transfer leaves the historical display path available.
"""
from __future__ import annotations

from typing import NamedTuple

from phase178_r17r3_common_renderer.projection import (
    ExpandedEmissionOwner, ProjectionRows, group_emission_owners,
)
from phase183_r5b4d5_post_split_suppression import direct_owner_position


class MarkdownOwnershipRecord(NamedTuple):
    stage: str
    before_keys: tuple[int, ...]
    after_keys: tuple[int, ...]
    suppressed_keys: tuple[int, ...]
    introduced_keys: tuple[int, ...]
    origins: tuple
    reference_map: tuple[tuple[int, int], ...]


def _require(condition):
    if not condition:
        raise ValueError("Invalid exact Markdown ownership transfer")


def _position(lines, owners, key):
    pos = direct_owner_position(lines, owners, key)
    _require(pos is not None)
    return pos


def _group_position(groups, keys):
    positions = [p for p, (_, members) in groups.items() if members == tuple(keys)]
    _require(len(positions) == 1)
    return positions[0]


def _paragraph(lines, pos):
    _require(type(pos) is int and 0 <= pos < len(lines)-1
             and lines[pos].strip() and lines[pos+1] == "")


def _suppressible(model, key):
    return (key != model.root_index and key not in model.root_indices
            and key not in model.hypothesis_indices and not model.step_citation_numbers[key]
            and not any(key in c.step_indices for c in model.citations))


def _replayed(step):
    from proof import ProofRule, apply_inference_match, find_inference_matches_for_rule

    return (step.rule is ProofRule.INFERENCE and step.inference_rule is not None
            and any(result.conclusion == step.conclusion
                    and len(result.premises) == len(step.premises)
                    and all(a is b for a, b in zip(result.premises, step.premises))
                    for m in find_inference_matches_for_rule(step.inference_rule, step.premises)
                    for result in (apply_inference_match(m),)))


def _transfer_stage(lines, model, owners, stage, output, plan):
    """Transfer one actual projector result; return None on unsupported ownership."""
    from phase168_r3_3_proof_narrative_model import narrative_graph_context
    from phase176_r3r57_composite_hopf_display_isolated import projection as hopf
    from phase176_r3r58_finite_cyclic_lift_display_isolated import projection as lift
    from phase176_r3r60r1_citation_premise_elision_isolated import projection as citation

    try:
        _require(isinstance(owners, dict) and owners and model.root_index in owners)
        groups = group_emission_owners(owners, lines)
        keys = set(owners)
        _require(all(0 <= k < len(model.steps) for k in keys))
        if not plan:
            _require(output == "\n".join(lines))
            return lines, owners, MarkdownOwnershipRecord(
                stage, tuple(sorted(keys)), tuple(sorted(keys)), (), (),
                tuple(range(len(lines))), (),
            )
        context = narrative_graph_context(model)
        _require(context is not None and keys <= context[0]
                 and lines.count("証明") == lines.count("□") == 1)
        scope, parents, consumers, _ = context
        boundary, end = lines.index("証明"), lines.index("□")
        _require(all(boundary < p < end for p in groups))
        projection = ProjectionRows(lines)
        suppressed, introduced, mapping = (), (), ()
        new_entries = {}

        if stage == "project_composite_hopf_chain":
            indices = tuple(plan["chain_indices"])
            _require(len(indices) == 12)
            matched = hopf.match_chain(model, scope, indices[-1])
            _require(matched is not None and tuple(matched[1]) == indices)
            witness = indices[0]
            members = indices[1:4] + indices[6:]
            _require(not keys.intersection((indices[4], indices[5]))
                     and not set(members).intersection({model.root_index, *model.hypothesis_indices}))
            wp = _position(lines, owners, witness)
            positions = tuple(_position(lines, owners, i) for i in members)
            _require(positions == tuple(range(wp+2, wp+20, 2))
                     and plan["replaced_visible_lines"] == len(members)
                     and lines[wp] == plan["retained_witness"])
            for pos, key in zip(positions, members):
                _require(groups[pos][1] == (key,))
            for pos in (wp, *positions):
                _paragraph(lines, pos)
            projection.replace(wp+1, positions[-1]+1,
                               ["", plan["summary"]], [None, positions])

        elif stage == "project_finite_cyclic_lift":
            matched = lift.match_lift(model)
            _require(matched is not None)
            steps, indices, visible, number = matched
            injective, exact, codomain, kernel, image, lifted, root = steps
            i, ex, co, ke, im, li, ro = indices
            _require(tuple(plan["premise_indices"]) == indices[:5]
                     and (plan["lift_index"], plan["root_index"]) == indices[5:]
                     and plan["exactness_reference"] == number
                     and ex not in keys and li not in keys
                     and not model.step_citation_numbers[ex] and not model.step_citation_numbers[li]
                     and not any(ex in c.step_indices or li in c.step_indices for c in model.citations)
                     and all(model.steps[k] is step for k, step in zip(indices, steps))
                     and all(_replayed(step) for step in (injective, exact, kernel, image, lifted, root)))
            from math import gcd
            from phase176_r3r43r1_finite_cyclic_subgroup_lift_isolated.rule import (
                finite_cyclic_subgroup_lift_inputs,
            )
            values = tuple(step.conclusion for step in lifted.premises)
            _require(finite_cyclic_subgroup_lift_inputs(lifted.conclusion, *values[1:]) == values)
            m, q, order = codomain.conclusion.rhs.order, kernel.conclusion.multiple, lifted.conclusion.order
            _require(order == m // gcd(m, q)
                     and (m, q, order) == (plan["codomain_order"], plan["kernel_multiple"], plan["subgroup_order"]))
            vi = context[3](visible)
            anchors = [_position(lines, owners, k) for k in (i, co, ke, vi, ro)]
            _require(anchors == sorted(set(anchors)) and anchors[-1] == anchors[-2]+2)
            p = anchors[-1]
            reasons = tuple(plan["added_sentences"])
            _require(len(reasons) == 3 and len(set(reasons)) == 3
                     and all(isinstance(s, str) and s.strip() and s not in lines for s in reasons))
            projection.replace(p, p, [x for s in reasons for x in (s, "")], [None]*6)
            new_entries[ex] = (p, reasons[0])
            block = ((p+2, reasons[1]), (p+4, reasons[2]))
            new_entries[li] = ExpandedEmissionOwner(*block[-1], block)
            introduced = (ex, li)

        elif stage == "project_definitional_suspension_elision":
            indices = tuple(plan["chain_indices"])
            _require(len(indices) == 12)
            match = hopf.match_chain(model, scope, indices[-1])
            _require(match is not None and tuple(match[1]) == indices)
            witness, members = indices[0], indices[1:4] + indices[6:]
            joined, alias, quad = plan["joined_index"], plan["alias_index"], plan["quadruple_index"]
            nodes = set(plan["alias_nodes"])
            _require(parents[joined] == (indices[-1], alias) and alias in nodes
                     and not nodes.intersection(keys)
                     and _suppressible(model, witness) and consumers[witness] <= set(indices)
                     and plan["source_reference"] in model.step_citation_numbers[plan["source_index"]])
            wp = _position(lines, owners, witness)
            sp = _group_position(groups, members)
            qp = _position(lines, owners, quad)
            ap = sp+2
            _require((wp, sp, ap, qp) == tuple(range(wp, wp+8, 2))
                     and ap not in groups
                     and list(plan["removed_sentences"]) == [lines[wp], lines[ap]]
                     and set(plan["replacements"]) == {lines[sp], lines[qp]})
            for pos in (wp, sp, ap, qp):
                _paragraph(lines, pos)
            for pos in (sp, qp):
                projection.replace(pos, pos+1, [plan["replacements"][lines[pos]]], [pos])
            for pos in (ap, wp):
                projection.replace(pos, pos+2, [], [])
            suppressed = (witness,)

        elif stage == "project_citation_premise_elision":
            base, consumer, quad = plan["zero_base_index"], plan["zero_consumer_index"], plan["quadruple_index"]
            _require(parents[base] == (plan["zero_source_index"],)
                     and parents[consumer] == (base,) and consumers[base] == {consumer}
                     and _suppressible(model, base))
            bp, cp, qp = (_position(lines, owners, k) for k in (base, consumer, quad))
            _require(cp == bp+2 and list(plan["removed_sentences"]) == [lines[bp]]
                     and set(plan["replacements"]) == {lines[cp], lines[qp]})
            _paragraph(lines, bp)
            parsed = citation.parse_display("\n".join(lines))
            _require(parsed is not None and parsed[0] == lines and parsed[1] == boundary)
            blocks = parsed[2]
            drop = plan["removed_reference"]
            _require(drop in blocks and model.step_citation_numbers[plan["family_source_index"]] == (drop,))
            start, stop = blocks[drop]
            _require(not set(range(start, stop)).intersection(groups))
            refmap = {n: j for j, n in enumerate((n for n in blocks if n != drop), 1)}
            _require(plan["display_number_map"] == refmap)
            for pos in (cp, qp):
                projection.replace(pos, pos+1, [plan["replacements"][lines[pos]]], [pos])
            projection.replace(bp, bp+2, [], [])
            projection.replace(start, stop, [], [])
            _require({int(n) for line in projection for n in citation.TAG.findall(line)} == set(refmap))
            for pos, line in enumerate(projection):
                projection[pos] = citation.TAG.sub(lambda m: f"[R{refmap[int(m[1])]}]", line)
            suppressed, mapping = (base,), tuple(refmap.items())

        else:
            return None

        updated = dict(owners)
        result = projection.synchronize(lines, updated)
        _require(not set(new_entries).intersection(updated))
        updated.update(new_entries)
        _require(set(updated) == (keys - set(suppressed)) | set(introduced)
                 and model.root_index in updated and result == output.split("\n"))
        group_emission_owners(updated, result)
        return result, updated, MarkdownOwnershipRecord(
            stage, tuple(sorted(keys)), tuple(sorted(updated)), suppressed, introduced,
            tuple(projection.origins), mapping,
        )
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return None


def project_markdown_with_owners(lines, model, owners, markdown):
    """Run each historical projector once, retaining its real input/output chain.

    A successful transfer feeds the next stage; otherwise the complete
    historical display is returned with no owner map or partial ledger.
    """
    from phase176_r3r57_composite_hopf_display_isolated.projection import project_composite_hopf_chain
    from phase176_r3r58_finite_cyclic_lift_display_isolated.projection import project_finite_cyclic_lift
    from phase176_r3r59r3_definitional_suspension_elision_isolated.projection import project_definitional_suspension_elision
    from phase176_r3r60r1_citation_premise_elision_isolated.projection import project_citation_premise_elision

    original = "\n".join(lines)
    current, records = lines, []
    updated = owners if markdown == original else None
    for name, projector in (
        ("project_composite_hopf_chain", project_composite_hopf_chain),
        ("project_finite_cyclic_lift", project_finite_cyclic_lift),
        ("project_definitional_suspension_elision", project_definitional_suspension_elision),
        ("project_citation_premise_elision", project_citation_premise_elision),
    ):
        output, plan = projector(markdown, model)
        if updated is not None:
            transfer = _transfer_stage(current, model, updated, name, output, plan)
            if transfer is None:
                updated, records = None, []
            else:
                current, updated, record = transfer
                records.append(record)
        markdown = output
    if updated is None:
        return (lines if markdown == original else markdown.split("\n")), None, ()
    return current, updated, tuple(records)
