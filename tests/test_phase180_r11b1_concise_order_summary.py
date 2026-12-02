"""R11B1: concise display of the existing certified order-four chain."""
from types import SimpleNamespace

from phase168_r3_27_typed_statement_projection import group_tex
from phase171_r2j_r4_r8_cyclic_structure.audit import build_cyclic_pi63_proof
from phase171_r20r12_verified_cyclic_narrative.projection import verified_order_four_summary
from toda_human_readable_renderer import render_toda_expression_latex


def test_concise_order_summary_keeps_all_certified_math():
    root, ancestors, report = build_cyclic_pi63_proof()
    assert report['pi63_cyclic_group_proven'] is True
    model = SimpleNamespace(steps=ancestors, root_index=next(i for i, s in enumerate(ancestors) if s is root))
    structure = root.premises[0] if len(root.premises) == 1 else root
    card, order = structure.premises
    left, sequence, right = (s.conclusion for s in card.premises)
    equation = order.premises[1].premises[0].conclusion
    source, middle, target = map(group_tex, (sequence.source_group, sequence.middle_group, sequence.target_group))
    lhs, rhs, element = map(render_toda_expression_latex, (equation.lhs, equation.rhs, order.conclusion.element))
    expected = (
        rf'$0\longrightarrow {source}\xrightarrow{{E}}{middle}'
        rf'\xrightarrow{{H}}{target}\longrightarrow 0$ は短完全列. '
        rf'$|{middle}|={left.rhs.order}\cdot{right.rhs.order}=4$. '
        rf'単射性により, ${lhs}={rhs}\neq0$. '
        rf'よって $\operatorname{{ord}}({element})=4$.'
    )
    before = model.steps, model.root_index
    assert verified_order_four_summary(model) == expected
    assert (model.steps, model.root_index) == before
    assert all(a is b for a, b in zip(model.steps, ancestors))
    assert '証明済み' not in expected
    assert '両端の群の位数' not in expected
    assert expected.count(r'\neq0') == 1


def test_missing_ancestry_still_rejects_summary():
    root, _, _ = build_cyclic_pi63_proof()
    assert verified_order_four_summary(SimpleNamespace(steps=(root,), root_index=0)) is None
