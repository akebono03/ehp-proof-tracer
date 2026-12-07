"""Display-only headings: no proof or source is admitted by these fixtures."""
from dataclasses import replace

import pytest

from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import NarrativeCitation, ProofNarrativeModel
from phase168_r3_37c_reference_projection import project_reference_locator
from phase169_r10d2_general_family_definition.family_citation import (
    CitedStableFamilyDefinition, SOURCE_RECORDS,
)
from phase182_lemma52_double import Toda11CosetSchema
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep


RAW = 'LABEL lem:double-coset'
KEY = 'phase182:typed:toda:tex:ch1:0004'


def sample(statement, locator, *, group, assertion_ids=(), reference_ids=(), note=None):
    reference = LiteratureReference(locator, locator=locator)
    step = ProofStep(statement, (), ProofRule.GIVEN, note=note,
                     inference_rule=InferenceRule(name='display fixture', literature_reference=reference))
    root = ProofStep('synthetic conclusion', (step,), ProofRule.INFERENCE)
    citation = NarrativeCitation(1, reference, (0,), assertion_ids=assertion_ids,
                                 reference_ids=reference_ids)
    model = ProofNarrativeModel(
        steps=(step, root), citations=(citation,), step_citation_numbers=((1,), ()),
        root_index=1 if group else None, root_indices=(1,),
        target=TodaPrimaryGroup(5, 3) if group else None,
        status=ProofSearchStatus.COMPLETE,
    )
    return model, citation


@pytest.mark.parametrize('group', (False, True))
def test_reviewed_alias_uses_same_typed_source_in_both_models(group):
    model, citation = sample(Toda11CosetSchema(), RAW, group=group,
                             assertion_ids=(KEY,), reference_ids=('registered source',))
    assert project_reference_locator(citation, model, completed=True) == 'Lemma 1.1'
    assert project_reference_locator(citation, model, completed=False) == RAW
    assert model.citations[0] is citation
    assert citation.reference.locator == RAW
    assert model.step_citation_numbers == ((1,), ())


@pytest.mark.parametrize('damage', ('assertion', 'reference', 'type', 'schema', 'rule',
                                   'premises', 'rule_locator', 'ownership', 'index'))
def test_label_alone_cannot_authorize_alias(damage):
    model, citation = sample(Toda11CosetSchema(), RAW, group=False,
                             assertion_ids=(KEY,), reference_ids=('registered source',))
    step = model.steps[0]
    if damage == 'assertion':
        citation = replace(citation, assertion_ids=())
    elif damage == 'reference':
        citation = replace(citation, reference_ids=())
    elif damage == 'type':
        step = replace(step, conclusion='same label only')
    elif damage == 'schema':
        step = replace(step, conclusion=replace(step.conclusion, positive_index_coset=False))
    elif damage == 'rule':
        step = replace(step, rule=ProofRule.INFERENCE)
    elif damage == 'premises':
        step = replace(step, premises=(ProofStep('unrelated', (), ProofRule.GIVEN),))
    elif damage == 'rule_locator':
        step = replace(step, inference_rule=replace(step.inference_rule,
                       literature_reference=LiteratureReference('other', locator='other')))
    elif damage == 'ownership':
        model = replace(model, step_citation_numbers=((), ()))
    elif damage == 'index':
        citation = replace(citation, step_indices=(99,))
    root = replace(model.steps[1], premises=(step,))
    model = replace(model, steps=(step, root), citations=(citation,))
    assert project_reference_locator(citation, model, completed=True) == RAW


@pytest.mark.parametrize('group', (False, True))
def test_family_heading_is_independent_of_proof_kind(group):
    record, = [row for row in SOURCE_RECORDS if row.family_id == 4]
    source = CitedStableFamilyDefinition(record.family_id, record.minimum_n, record.stem)
    model, citation = sample(source, record.locator, group=group)
    assert project_reference_locator(citation, model, completed=True) == 'Chapter V, iii)'
    assert project_reference_locator(citation, model, completed=False) == record.locator
    bad = replace(model, step_citation_numbers=((), ()))
    assert project_reference_locator(citation, bad, completed=True) == record.locator


def test_db_heading_retains_typed_target_chronology_and_source_conditions(monkeypatch):
    from phase169_r10e4_ordered_db_prior import db_prior
    from phase172_r5_prior_reference_display.projection import display_prior_reference_locator

    locator = 'DB prior: sphere.csv (n=2, k=1)'
    model, citation = sample(TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(3, 2)),
                             locator, group=True,
                             note='ADOPTED_DATABASE_PRIOR; independent reference not asserted')
    def forbidden(*args, **kwargs):
        pytest.fail('heading display must not perform DB search')
    monkeypatch.setattr(db_prior, 'exact_prior_database_result', forbidden)
    expected = display_prior_reference_locator(citation, model)
    assert expected is not None and expected.startswith('先行DB ')
    assert project_reference_locator(citation, model, completed=True) == expected
    assert project_reference_locator(citation, model, completed=False) == locator
    for damaged in (replace(model, target=None), replace(model, root_index=None),
                    replace(model, target=TodaPrimaryGroup(3, 2)),
                    replace(model, step_citation_numbers=((), ()))):
        assert project_reference_locator(citation, damaged, completed=True) == locator


def test_live_reviewed_alias_uses_owned_source_without_rewriting_it():
    import web_statement_proof as web
    view = web.build_standard_web_statement_proof_view(web.LEMMA52)
    model = view.narrative_model
    citation, = [c for c in model.citations if KEY in c.assertion_ids]
    assert citation.reference.locator == RAW
    assert project_reference_locator(citation, model, completed=True) == 'Lemma 1.1'
    assert view.citations is model.citations
    assert len(model.citations) == 13
