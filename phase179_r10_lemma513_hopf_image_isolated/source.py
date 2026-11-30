"""One isolated, typed Hopf image; no target presentation or public wiring."""
from pathlib import Path

from expression import GeneratorSymbol, HomotopyElement, MapApplication, Multiple
from map_facts import EHP_H_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r5_manifest_bridge import DEFAULT_MANIFEST
from phase166_r3b_publication_order_binding.phase166_r3b_publication_order_binding import (
    _load_manifest_reference_order,
)
from phase175_r4r10_cited_58_prop25_public.source import CHAPTER_5_BLOB, vetted_source
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep, Relation, RelationType
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ProofStepLink,
    ReferenceKind, UnifiedStatementRegistry,
)
from .source_contract import REFERENCE_ID, verify_clause, verify_positions

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = 'sources/toda/Toda_05_2.tex'
MANIFEST_BLOB = '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457'
ASSERTION_ID = 'toda:179:r10:lemma513:hopf_sigma_triple_prime'
LOCATOR = 'Lemma 5.13'


def canonical_hopf_image():
    """Literal left equality, with the same typed generators as the open goal."""
    sigma = HomotopyElement("σ'''", 5, 12, 5, GeneratorSymbol(r"\sigma'''"))
    nu = HomotopyElement('ν₉', 9, 12, 9, GeneratorSymbol('ν', index=9))
    return Relation(MapApplication(EHP_H_MAP,sigma),Multiple(4,nu),RelationType.EQUALITY)


def build_cited_lemma513_source(root=ROOT, manifest=DEFAULT_MANIFEST):
    """Register the source clause only, after adopted-source and manifest checks."""
    chapter = vetted_source(Path(root)/CHAPTER,CHAPTER_5_BLOB)
    line, block = verify_clause(chapter)
    vetted_source(Path(manifest),MANIFEST_BLOB)
    positions, rows, _ = _load_manifest_reference_order(Path(manifest))
    position = verify_positions(positions,rows,line=line,block=block)
    claim = canonical_hopf_image()
    registry = UnifiedStatementRegistry()
    registry.add_reference(LiteratureEntry(
        reference_id=REFERENCE_ID,kind=ReferenceKind.LEMMA,locator=LOCATOR,
        publication_position=position,
        source_id=CHAPTER+' (adopted Japanese TeX; original edition unverified)',
    ))
    registry.add_assertion(AssertionEntry(
        assertion_id=ASSERTION_ID,reference_id=REFERENCE_ID,kind=AssertionKind.STATEMENT,
        content=claim,origin=AssertionOrigin.FIXED_STATEMENT,
        scope='Only the Hopf image H(sigma triple-prime)=4 nu_9; no group structure or bracket assertion',
    ))
    step = ProofStep(claim,(),ProofRule.GIVEN,inference_rule=InferenceRule(
        name='Cited Toda Lemma 5.13 Hopf image',
        literature_reference=LiteratureReference(label='Toda Lemma 5.13',locator=LOCATOR),
    ))
    return RegistryBridgeResult(registry,(),(ProofStepLink(ASSERTION_ID,step=step),))
