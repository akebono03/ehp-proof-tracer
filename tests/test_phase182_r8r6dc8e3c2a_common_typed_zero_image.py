"""Typed notation sharing; synthetic objects are not mathematical certificates."""
from dataclasses import replace

import pytest

from expression import Composition, GeneratorSymbol, HomotopyElement, Zero
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap, TodaHopfInvariantMap
from phase165_r14_r6_generic_iso import GeneratorImage
from phase168_r3_27_typed_statement_projection import zero_generator_sentence
from phase179_r6r1_common_renderer_refinement import projection as reason
from proof import ProofRule, ProofStep
from toda_human_readable_renderer import render_toda_public_group_generator_latex


def test_common_zero_image_projection_preserves_both_contracts():
    a = HomotopyElement('η₃', 3, source=4, target=3, generator=GeneratorSymbol('η', 3))
    b = HomotopyElement('η₄', 4, source=5, target=4, generator=GeneratorSymbol('η', 4))
    source = Composition(a, b)
    mapping = TodaSuspensionMap(TodaPrimaryGroup(5, 3), TodaPrimaryGroup(6, 4))
    value = GeneratorImage(mapping, source, Zero())
    step = ProofStep(value, (), ProofRule.INFERENCE)
    expected = '$E(' + render_toda_public_group_generator_latex(source) + ')=0$.'
    assert reason.zero_generator_sentence is zero_generator_sentence
    assert zero_generator_sentence(step) == expected
    assert zero_generator_sentence(step, require_typed_factors=True) == expected
    single = replace(step, conclusion=replace(value, source_generator=a))
    assert zero_generator_sentence(single) is None
    assert zero_generator_sentence(single, require_typed_factors=True) == (
        '$E(' + render_toda_public_group_generator_latex(a) + ')=0$.')
    # A different typed map is still considered in the broad legacy collision
    # check, but cannot become an eligible suspension-reason sentence.
    other_map = TodaHopfInvariantMap(TodaPrimaryGroup(5, 3), TodaPrimaryGroup(5, 5))
    other = replace(step, conclusion=replace(value, map=other_map))
    assert zero_generator_sentence(other) is None
    assert zero_generator_sentence(other, require_typed_factors=True) == expected
    nonzero = replace(step, conclusion=replace(value, target_generator=a))
    for mode in (False, True):
        assert zero_generator_sentence(nonzero, require_typed_factors=mode) is None
        assert zero_generator_sentence(ProofStep('unrelated', (), ProofRule.GIVEN),
                                       require_typed_factors=mode) is None
    invalid = replace(step, conclusion=replace(value, source_generator=Composition(b, a)))
    assert zero_generator_sentence(invalid, require_typed_factors=True) is None


def test_common_zero_image_projection_keeps_render_failure_contract(monkeypatch):
    import toda_human_readable_renderer as public

    a = HomotopyElement('η₃', 3, source=4, target=3, generator=GeneratorSymbol('η', 3))
    b = HomotopyElement('η₄', 4, source=5, target=4, generator=GeneratorSymbol('η', 4))
    mapping = TodaSuspensionMap(TodaPrimaryGroup(5, 3), TodaPrimaryGroup(6, 4))
    step = ProofStep(GeneratorImage(mapping, Composition(a, b), Zero()), (), ProofRule.INFERENCE)

    def bad_render(value):
        raise ValueError('fixture renderer failure')

    monkeypatch.setattr(public, 'render_toda_public_group_generator_latex', bad_render)
    assert zero_generator_sentence(step) is None
    with pytest.raises(ValueError, match='fixture renderer failure'):
        zero_generator_sentence(step, require_typed_factors=True)
    for invalid in ('', 'bad\nline', 'bad\rline'):
        monkeypatch.setattr(public, 'render_toda_public_group_generator_latex', lambda value: invalid)
        assert zero_generator_sentence(step) is None
        assert zero_generator_sentence(step, require_typed_factors=True) is None
