"""Explicit type-level admission for the two active source screens.

Type admission is not source verification or validation of statement values.
New mathematical types require explicit review and admission here.
"""
from functools import lru_cache


@lru_cache(maxsize=1)
def mathematical_statement_types() -> tuple[type, ...]:
    """Return the reviewed concrete classes, not names or inferred subclasses.

    Imports are local to avoid expanding the module-level dependency graph.
    The catalog is independent of the contents of the supplied registry.
    """
    from homotopy_groups import (
        TodaPrimaryGroupZeroStatement,
    )
    from phase165_r12_r11_prop42_unified import (
        TodaProp42GeneralExactnessStatement,
    )
    from phase165_r12_r15_toda51 import (
        Toda51BelowDiagonalZeroStatement,
    )
    from phase165_r12_r20_eta_definition import (
        TodaEtaFamilyGeneralDefinition,
    )
    from phase165_r14_r14_diagonal_and_prop42 import (
        GeneratorSuspension,
    )
    from phase165_r14_r6_generic_iso import (
        GeneratorImage,
    )
    from phase165_r52_r27_r5_literature import (
        Toda52UniversalStatement,
        TodaProp44UniversalStatement,
    )
    from phase169_r10d2_general_family_definition.family_citation import (
        CitedStableFamilyDefinition,
    )
    from phase171_r2h_prop22_cited_hopf.source import (
        TodaProp22RightFormula,
    )
    from phase171_r2j_r4_r5_short_exact_sequence.source import (
        EHPShortExactSequence,
    )
    from phase173_r4_r1_lemma54_source_bridge.source import (
        TodaLemma54TypedSource,
    )
    from phase174_r3_r5_finite_cyclic_extension.rule import (
        Toda48UniversalConditionalStatement,
    )
    from phase174_r3_r6_r2_prop44_lemma54.source import (
        TodaPreProp44SplittingStatement,
    )
    from phase174_r3_r6_source_extension.source import (
        Toda55UniversalDoubleStatement,
    )
    from phase174_r3_r7_r12_toda59_annihilator_source.source import (
        CitedFamilyAnnihilator,
    )
    from phase174_r3_r7_r28_prop27_typed_literature_registration.registration import (
        Prop27UniversalLiteratureStatement,
    )
    from phase175_r3r9_lemma57_explicit_public.source import (
        TodaLemma57ExplicitNuPrimeZero,
    )
    from phase175_r4r10_cited_58_prop25_public.source import (
        CitedToda58SignedDelta,
        CitedTodaProp25,
    )
    from phase175_r4r12r10r1_cited_511_public.source import (
        CitedToda511,
    )
    from phase176_r3r27r1_toda55_quadruple_isolated.source import (
        Toda55UniversalQuadrupleStatement,
    )
    from phase178_r15_toda512_isolated.source import (
        CitedToda512,
    )
    from proof import (
        Relation,
    )
    from toda_rules import (
        Toda45IsomorphismStatement,
        TodaDeltaImageUpToSignStatement,
        TodaProp42ExactnessStatement,
        TodaProp51FiniteDimensionalStatement,
    )
    return (
        TodaPrimaryGroupZeroStatement,
        TodaProp42GeneralExactnessStatement,
        Toda51BelowDiagonalZeroStatement,
        TodaEtaFamilyGeneralDefinition,
        GeneratorSuspension,
        GeneratorImage,
        Toda52UniversalStatement,
        TodaProp44UniversalStatement,
        CitedStableFamilyDefinition,
        TodaProp22RightFormula,
        EHPShortExactSequence,
        Toda48UniversalConditionalStatement,
        TodaPreProp44SplittingStatement,
        Toda55UniversalDoubleStatement,
        CitedFamilyAnnihilator,
        Prop27UniversalLiteratureStatement,
        TodaLemma57ExplicitNuPrimeZero,
        CitedToda58SignedDelta,
        CitedTodaProp25,
        CitedToda511,
        Toda55UniversalQuadrupleStatement,
        CitedToda512,
        Relation,
        Toda45IsomorphismStatement,
        TodaDeltaImageUpToSignStatement,
        TodaProp42ExactnessStatement,
        TodaProp51FiniteDimensionalStatement,
        TodaLemma54TypedSource,
    )


def mathematical_statement_allows(content: object) -> bool:
    """Require exact class identity, not a name match or a dataclass marker."""
    return any(type(content) is allowed for allowed in mathematical_statement_types())
