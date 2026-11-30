"""Six literal, typed equalities from Lemma 5.14, not group presentations."""
from pathlib import Path

from expression import (
    Composition, GeneratorSymbol, HomotopyElement, IteratedSuspension,
    MapApplication, Multiple, Suspension,
)
from map_facts import EHP_H_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r5_manifest_bridge import DEFAULT_MANIFEST
from phase166_r3b_publication_order_binding.phase166_r3b_publication_order_binding import (
    _load_manifest_reference_order,
)
from phase175_r4r10_cited_58_prop25_public.source import CHAPTER_5_BLOB, vetted_source
from phase179_r10_lemma513_hopf_image_isolated.source import canonical_hopf_image
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep, Relation, RelationType
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ProofStepLink,
    ReferenceKind, UnifiedStatementRegistry,
)
from .source_contract import REFERENCE_ID, verify_clause, verify_positions

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = 'sources/toda/Toda_05_2.tex'
MANIFEST_BLOB = '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457'
LOCATOR = 'Lemma 5.14'
ASSERTION_IDS = tuple('toda:179:r12:lemma514:' + key for key in (
    'hopf_sigma8', 'double_suspended_sigma8',
    'hopf_sigma_prime', 'double_sigma_prime',
    'hopf_sigma_double_prime', 'double_sigma_double_prime',
))


def canonical_lemma514():
    """Literal orientations and existing typed generator conventions."""
    sigma8 = HomotopyElement('σ₈', 8, 15, 8, GeneratorSymbol('σ', index=8))
    sigma_prime = HomotopyElement("σ'", 7, 14, 7, GeneratorSymbol(r"\sigma'"))
    sigma_double = HomotopyElement("σ''", 6, 13, 6, GeneratorSymbol(r"\sigma''"))
    sigma_triple = canonical_hopf_image().lhs.expression
    eta11 = HomotopyElement('η₁₁', 11, 12, 11, GeneratorSymbol('η', index=11))
    eta12 = HomotopyElement('η₁₂', 12, 13, 12, GeneratorSymbol('η', index=12))
    eta13 = HomotopyElement('η_13', 13, 14, 13, GeneratorSymbol('η', index=13))
    iota15 = HomotopyElement('ι_15', 15, 15, 15, GeneratorSymbol('ι', index=15))
    pairs = (
        (MapApplication(EHP_H_MAP, sigma8), iota15),
        (Multiple(2, Suspension(sigma8)), IteratedSuspension(sigma_prime, 2)),
        (MapApplication(EHP_H_MAP, sigma_prime), eta13),
        (Multiple(2, sigma_prime), Suspension(sigma_double)),
        (MapApplication(EHP_H_MAP, sigma_double), Composition(eta11, eta12)),
        (Multiple(2, sigma_double), Suspension(sigma_triple)),
    )
    return tuple(Relation(lhs, rhs, RelationType.EQUALITY) for lhs, rhs in pairs)


def build_cited_lemma514_source(root=ROOT, manifest=DEFAULT_MANIFEST):
    """Authenticate adopted TeX and manifest, then build only six fixed leaves."""
    chapter = vetted_source(Path(root) / CHAPTER, CHAPTER_5_BLOB)
    line, block = verify_clause(chapter)
    vetted_source(Path(manifest), MANIFEST_BLOB)
    positions, rows, _ = _load_manifest_reference_order(Path(manifest))
    position = verify_positions(positions, rows, line=line, block=block)
    registry = UnifiedStatementRegistry()
    registry.add_reference(LiteratureEntry(
        reference_id=REFERENCE_ID, kind=ReferenceKind.LEMMA, locator=LOCATOR,
        publication_position=position,
        source_id=CHAPTER + ' (adopted Japanese TeX; original edition unverified)',
    ))
    links = []
    for assertion_id, claim in zip(ASSERTION_IDS, canonical_lemma514()):
        registry.add_assertion(AssertionEntry(
            assertion_id=assertion_id, reference_id=REFERENCE_ID,
            kind=AssertionKind.STATEMENT, content=claim,
            origin=AssertionOrigin.FIXED_STATEMENT,
            scope='Literal equality only; no group presentation, order, exact sequence or map property',
        ))
        links.append(ProofStepLink(assertion_id, step=ProofStep(
            conclusion=claim, premises=(), rule=ProofRule.GIVEN,
            inference_rule=InferenceRule(
                name='Cited Toda Lemma 5.14',
                literature_reference=LiteratureReference(label='Toda Lemma 5.14', locator=LOCATOR),
            ),
        )))
    return RegistryBridgeResult(registry, (), tuple(links))
