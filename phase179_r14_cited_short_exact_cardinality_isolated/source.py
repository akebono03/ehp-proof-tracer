"""Two literal typed short exact sequences, no group-cardinality GIVEN."""
from pathlib import Path

from homotopy_groups import TodaHopfInvariantMap, TodaPrimaryGroup, TodaSuspensionMap
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r5_manifest_bridge import DEFAULT_MANIFEST
from phase166_r3b_publication_order_binding.phase166_r3b_publication_order_binding import (
    _load_manifest_reference_order,
)
from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence, expand_ehp_short_exact
from phase175_r4r10_cited_58_prop25_public.source import CHAPTER_5_BLOB, vetted_source
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ProofStepLink,
    ReferenceKind, UnifiedStatementRegistry,
)
from .source_contract import REFERENCE_ID, verify_clause, verify_positions

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = 'sources/toda/Toda_05_2.tex'
MANIFEST_BLOB = '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457'
LOCATOR = '(5.14)'
ASSERTION_IDS = ('toda:179:r14:equation514:first_short_exact',
                 'toda:179:r14:equation514:second_short_exact')


def canonical_514():
    """Encode the two printed sequences using the existing exact-sequence type."""
    triples = ((TodaPrimaryGroup(12, 5), TodaPrimaryGroup(13, 6), TodaPrimaryGroup(13, 11)),
               (TodaPrimaryGroup(13, 6), TodaPrimaryGroup(14, 7), TodaPrimaryGroup(14, 13)))
    result = tuple(EHPShortExactSequence(a, b, c, TodaSuspensionMap(a, b),
                                        TodaHopfInvariantMap(b, c)) for a, b, c in triples)
    if any(len(expand_ehp_short_exact(seq)) != 1 for seq in result):
        raise ValueError('EQUATION514_TYPED_GEOMETRY_CHANGED')
    return result


def build_cited_514_source(root=ROOT, manifest=DEFAULT_MANIFEST):
    """Authenticate the adopted sources and register exactly two fixed leaves."""
    chapter = vetted_source(Path(root) / CHAPTER, CHAPTER_5_BLOB)
    line, block = verify_clause(chapter)
    vetted_source(Path(manifest), MANIFEST_BLOB)
    positions, rows, _ = _load_manifest_reference_order(Path(manifest))
    position = verify_positions(positions, rows, line=line, block=block)
    registry = UnifiedStatementRegistry()
    registry.add_reference(LiteratureEntry(
        reference_id=REFERENCE_ID, kind=ReferenceKind.EQUATION, locator=LOCATOR,
        publication_position=position,
        source_id=CHAPTER + ' (adopted Japanese TeX; original edition unverified)',
    ))
    links = []
    for assertion_id, claim in zip(ASSERTION_IDS, canonical_514()):
        registry.add_assertion(AssertionEntry(
            assertion_id=assertion_id, reference_id=REFERENCE_ID,
            kind=AssertionKind.STATEMENT, content=claim, origin=AssertionOrigin.FIXED_STATEMENT,
            scope='Printed short exact sequence only; no middle group structure or cardinality',
        ))
        links.append(ProofStepLink(assertion_id, step=ProofStep(
            conclusion=claim, premises=(), rule=ProofRule.GIVEN,
            inference_rule=InferenceRule(
                name='Cited Toda (5.14) short exact sequence',
                literature_reference=LiteratureReference(label='Toda (5.14)', locator=LOCATOR),
            ),
        )))
    return RegistryBridgeResult(registry, (), tuple(links))
