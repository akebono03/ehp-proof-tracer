"""Bind a Web-only equation layout to the verified final coset owner."""
from __future__ import annotations

from typing import NamedTuple

from phase165_r52_partial_proof import ProofSearchStatus
from phase178_r17r3_common_renderer.projection import group_emission_owners
from phase179_r18_common_finite_order_renderer.projection import replayable_inference
from phase182_lemma52_double import ProjectedBracketCoset, Toda11CosetSchema
from phase182_lemma52_hopf import Toda21CompositionSchema
from phase183_r6b2_direct_consequence_narrative import _expr, _latex
from phase183_r6b11a_representative_conclusion_reason import _ADD_BODY, _source_body_label
from phase183_r6b11c_projected_coset_reason import _COSET_BODY, ProjectedCosetReasonEdit


class ProjectedCosetEquationLayout(NamedTuple):
    owner_key: int
    position: int
    markdown_position: int
    original_row: str
    prefix: str
    subject: str
    subgroup: str


def bind_projected_coset_equation_layout(lines, model, owners, coset_edits):
    """Retain the Markdown and ownership; emit only a verified presentation hint.

    The B11C edit is accepted only from the actual preceding projection, with
    the same single owner after subsequent projections. Reconstruct the math
    and the citation labels from the typed claim and its actual premises.
    """
    try:
        if (model.status is not ProofSearchStatus.COMPLETE or model.open_goals
                or model.root_index is not None or not isinstance(owners, dict)
                or len(coset_edits) != 1):
            return ()
        edit, = coset_edits
        if type(edit) is not ProjectedCosetReasonEdit or len(edit.keys) != 1:
            return ()
        key, = edit.keys
        if (type(key) is not int or not 0 <= key < len(model.steps)
                or key in model.root_indices or key in model.hypothesis_indices):
            return ()
        step = model.steps[key]
        coset = step.conclusion
        if type(coset) is not ProjectedBracketCoset or not replayable_inference(coset, step):
            return ()
        owner = owners[key]
        if type(owner) is not tuple or len(owner) != 2:
            return ()
        pos, text = owner
        groups = group_emission_owners(owners, lines)
        if (groups[pos] != (edit.after, (key,)) or lines[pos] != text
                or text != edit.after or lines.count(text) != 1
                or lines.count("証明") != 1 or lines.count("□") != 1
                or not lines.index("証明") < pos < lines.index("□")):
            return ()
        indices = {id(s): i for i, s in enumerate(model.steps)}
        parents = tuple(indices[id(p)] for p in step.premises)
        if len(parents) != 4:
            return ()
        additive, = [k for k in parents if type(model.steps[k].conclusion) is Toda21CompositionSchema]
        given, = [k for k in parents if type(model.steps[k].conclusion) is Toda11CosetSchema]
        a = _source_body_label(model, additive, Toda21CompositionSchema(), "(2.1)", _ADD_BODY)
        c = _source_body_label(model, given, Toda11CosetSchema(), "LABEL lem:double-coset", _COSET_BODY)
        bracket = _expr(coset.membership.bracket)
        formula = _latex(coset)
        outer = r"\operatorname{Ind}\left("
        if (not bracket or not formula or not formula.startswith(outer)
                or formula.count(bracket) != 1):
            return ()
        aliased = formula.replace(bracket, "B")
        subject, subgroup = aliased[len(outer):].split(r"\right)=", 1)
        prefix = f"{a}, {c}より, "
        if (subject != _expr(coset.membership.outer_left) + r"\circ\left(-B\right)"
                or not subgroup.startswith(r"\{") or not subgroup.endswith(r"\}")
                or edit.before != f"{a}, {c}を用いて, ${aliased}$."
                or text != f"{prefix}${subject}$ は部分群 ${subgroup}$ の剰余類である."):
            return ()
        markdown_pos = sum(row.count("\n") + 1 for row in lines[:pos])
        return (ProjectedCosetEquationLayout(key, pos, markdown_pos, text, prefix, subject, subgroup),)
    except (TypeError, ValueError, IndexError, KeyError, AttributeError):
        return ()
