"""Common eta definition evidence for typed map and equality projections."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from expression import Composition
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap
from phase165_r12_r20_eta_definition import (
    TodaEtaFamilyGeneralDefinition, eta_definition_specialization_rule,
)
from phase165_r12_r21_eta_generator_chain import (
    composition_eta_suspension_image_rule, eta_definition_to_suspension_rule,
    suspension_to_generator_image_rule,
)
from phase165_r14_r14_diagonal_and_prop42 import GeneratorSuspension
from phase165_r14_r6_generic_iso import GeneratorImage
from phase168_r3_3_proof_narrative_model import NarrativeCitation
from phase169_r3k_narrative_projection import (
    project_eta_definition_citation_numbers, project_specialization_citation_evidence,
    project_specialization_citation_numbers,
)
from proof import LiteratureReference, ProofRule, ProofStep
from toda_rules import toda_eta_family_definition_statement


@pytest.fixture
def eta_graph():
    source = ProofStep(TodaEtaFamilyGeneralDefinition(), (), ProofRule.GIVEN)
    claims = tuple(toda_eta_family_definition_statement(n) for n in (2, 3, 4))
    definitions = tuple(ProofStep(claim, (source,), ProofRule.INFERENCE,
        inference_rule=eta_definition_specialization_rule(claim)) for claim in claims)
    transports = []
    for offset, n in enumerate((2, 3)):
        mapping = TodaSuspensionMap(TodaPrimaryGroup(n + 1, n), TodaPrimaryGroup(n + 2, n + 1))
        claim = GeneratorSuspension(mapping, claims[offset].element, claims[offset + 1].element)
        transports.append(ProofStep(claim, definitions[offset:offset + 2], ProofRule.INFERENCE,
            inference_rule=eta_definition_to_suspension_rule(claim)))
    first, second = transports
    claim = GeneratorImage(first.conclusion.map, first.conclusion.source_generator,
                           first.conclusion.target_generator)
    image = ProofStep(claim, (first,), ProofRule.INFERENCE,
                      inference_rule=suspension_to_generator_image_rule())
    compound = GeneratorImage(
        TodaSuspensionMap(TodaPrimaryGroup(4, 2), TodaPrimaryGroup(5, 3)),
        Composition(claims[0].element, claims[1].element),
        Composition(claims[1].element, claims[2].element),
    )
    composite = ProofStep(compound, (first, second), ProofRule.INFERENCE,
                          inference_rule=composition_eta_suspension_image_rule(compound))
    steps = (source, *definitions, first, second, image, composite)
    citation = NarrativeCitation(1, LiteratureReference('eta definition', locator='Chapter V, i)'),
                                 (0,), statement_bodies=('eta family',))
    model = SimpleNamespace(steps=steps, citations=(citation,),
                            step_citation_numbers=((1,),) + ((),) * (len(steps) - 1))
    return model, definitions, first, second, image, composite


def test_typed_transports_share_checked_definition_nodes(eta_graph):
    model, definitions, first, second, image, composite = eta_graph
    for step, expected in ((first, definitions[:2]), (second, definitions[1:]),
                           (image, definitions[:2]), (composite, definitions)):
        numbers, nodes = project_specialization_citation_evidence(model, step)
        assert numbers == project_eta_definition_citation_numbers(model, step) == (1,)
        assert numbers == project_specialization_citation_numbers(model, step)
        assert tuple(map(id, nodes)) == tuple(map(id, expected))
    no_bodies = SimpleNamespace(**{**vars(model), 'citations': (
        replace(model.citations[0], statement_bodies=()),)})
    assert project_specialization_citation_evidence(no_bodies, composite) == ((1,), ())


def test_unlinked_or_wrong_definition_paths_are_not_coverage(eta_graph):
    model, definitions, first, second, image, composite = eta_graph
    for step in (replace(first, premises=()),
                 replace(first, premises=(replace(definitions[0]), definitions[1])),
                 replace(image, premises=(replace(first),)),
                 replace(image, premises=(second,)),
                 replace(composite, premises=(second, first)),
                 replace(composite, rule=ProofRule.GIVEN)):
        assert project_specialization_citation_evidence(model, step) == ((), ())
    source = model.steps[0]
    unlinked = replace(definitions[0], premises=(replace(source),))
    altered = SimpleNamespace(**{**vars(model), 'steps': (source, unlinked, *model.steps[2:])})
    assert project_specialization_citation_evidence(altered, replace(first, premises=(unlinked, definitions[1]))) == ((), ())
    wrong_locator = SimpleNamespace(**{**vars(model), 'citations': (
        replace(model.citations[0], reference=LiteratureReference('other', locator='other')), )})
    assert project_specialization_citation_evidence(wrong_locator, composite) == ((), ())
