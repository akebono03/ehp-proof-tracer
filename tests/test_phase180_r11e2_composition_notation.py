"""R11E2 common typed composition notation regression tests."""
from dataclasses import replace

import pytest

from expression import (
    Composition, GeneratorSymbol, HomotopyElement, IteratedSuspension,
    MapApplication, MapSymbol, Multiple, Sum, Suspension, Zero,
)
from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
from phase169_r10b_registered_stable_family_binding.family_registry import (
    read_registered_stable_families,
)
from proof import Relation
from toda_human_readable_renderer import (
    render_toda_expression_latex, render_toda_public_group_generator_latex,
    render_toda_public_group_relation_latex,
)


def element(family_id, n):
    row, = (row for row in read_registered_stable_families() if row.family_id == family_id)
    return HomotopyElement(name=row.name_at(n), dimension=n, source=n+row.stem,
                           target=n, generator=GeneratorSymbol(family=row.symbol_family, index=n))


def mixed():
    return Composition(element(9, 18), element(12, 25))


def test_mixed_composition_and_public_group():
    value = mixed()
    expected = r'\sigma_{18} \circ \mu_{25}'
    assert render_toda_expression_latex(value) == expected
    assert render_toda_public_group_generator_latex(value) == expected
    group = TodaPrimaryGroup(value.right.source, value.left.target)
    statement = Relation(group, FiniteCyclicGroup(2, value))
    assert render_toda_public_group_relation_latex(statement) == (
        rf'\pi_{{{group.group_dimension}}}^{{18}} = \mathbb{{Z}}/2\{{{expected}\}}')


@pytest.mark.parametrize('left_associative', [False, True])
def test_mixed_run_retains_power(left_associative):
    a, b, c = element(4, 30), element(4, 33), element(56, 36)
    value = Composition(Composition(a,b),c) if left_associative else Composition(a,Composition(b,c))
    assert render_toda_expression_latex(value) == r'\nu_{30}^{2} \circ \bar{\kappa}_{36}'
    assert render_toda_public_group_generator_latex(value) == r'\nu_{30}^{2} \circ \bar{\kappa}_{36}'


def test_pure_power_and_simple_prefixes():
    a = element(4,30)
    power = Composition(a,element(4,33))
    assert render_toda_expression_latex(power) == r'\nu_{30}^{2}'
    assert render_toda_expression_latex(Multiple(2,a)) == r'2\nu_{30}'
    assert render_toda_expression_latex(IteratedSuspension(a,2)) == r'E^{2}\nu_{30}'
    assert render_toda_expression_latex(Zero()) == '0'


def test_composite_prefix_scope_and_hopf_application():
    value = mixed()
    inside = r'\left(\sigma_{18} \circ \mu_{25}\right)'
    assert render_toda_expression_latex(Suspension(value)) == 'E' + inside
    assert render_toda_expression_latex(IteratedSuspension(value,2)) == 'E^{2}' + inside
    assert render_toda_expression_latex(Multiple(2,value)) == '2' + inside
    assert render_toda_expression_latex(Multiple(-1,value)) == '-' + inside
    assert render_toda_expression_latex(MapApplication(MapSymbol('H'),value)) == 'H' + inside


def test_sum_operand_scope_and_negative_multiple():
    a,b = mixed().left,mixed().right
    value = Composition(Sum(a,a),b)
    assert render_toda_expression_latex(value) == r'\left(\sigma_{18} + \sigma_{18}\right) \circ \mu_{25}'
    value = Sum(mixed(), Multiple(-2,mixed()))
    assert render_toda_expression_latex(value) == (
        r'\sigma_{18} \circ \mu_{25} - 2\left(\sigma_{18} \circ \mu_{25}\right)')


def test_invalid_mixed_run_does_not_create_power():
    a, b, c = element(4,30), replace(element(4,33),name='unregistered-name'), element(56,36)
    value = Composition(a,Composition(b,c))
    latex = render_toda_expression_latex(value)
    assert r'\nu_{30}^{2}' not in latex
    assert latex.count(r'\circ') == 2


def test_prime_and_nested_composition_notation():
    nu = HomotopyElement('ν′',3,6,3)
    eta6 = HomotopyElement('η₆',6,7,6,GeneratorSymbol('η',6))
    eta2 = HomotopyElement('η₂',2,3,2,GeneratorSymbol('η',2))
    pair = Composition(nu,eta6)
    assert render_toda_expression_latex(pair) == r"\nu' \circ \eta_{6}"
    assert render_toda_expression_latex(MapApplication(MapSymbol('H'),pair)) == (
        r"H\left(\nu' \circ \eta_{6}\right)")
    for chain in (Composition(eta2,pair),Composition(Composition(eta2,nu),eta6)):
        assert render_toda_public_group_generator_latex(chain) == r"\eta_{2} \circ \nu' \circ \eta_{6}"
