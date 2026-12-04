"""Lemma 5.2, first conclusion only, on the shared scoped search.

No completed lemma, group query, Corollary 3.7, or later source is admitted.
The three reviewed schemas extend the shared registry for statement search;
existing group source screens and providers are unchanged in R4B2.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from barratt_hilton_rules import HomotopyGroupMembershipStatement
from expression import (
    Composition, GeneratorSymbol, HomotopyElement, IteratedSuspension,
    MapApplication, Multiple, ScalarSum, ScalarSymbol, Suspension,
    TodaBracket, Zero,
)
from homotopy_groups import (
    FiniteCyclicGroup, FreeCyclicGroup, TodaDeltaMap, TodaEHPExactnessWindow,
    TodaPrimaryGroup, TodaSuspensionMap,
)
from map_facts import EHP_DELTA_MAP, EHP_E_MAP, EHP_H_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import GoalExpansion
from phase165_r5_manifest_bridge import DEFAULT_MANIFEST
from phase165_r12_r11_prop42_unified import (
    TodaProp42GeneralExactnessStatement, expand_cited_prop42_exactness,
)
from phase165_r12_r20_eta_definition import (
    TodaEtaFamilyGeneralDefinition, expand_cited_eta_definition,
)
from phase165_r14_r6_generic_iso import MapInjective
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r57_r20_general_specialization import expand_cited_general_specialization
from phase180_publication_order_domain import adopted_order_domain
from proof import (
    InferenceRule, LiteratureReference, PremisePattern, ProofRule, ProofStep,
    Relation, RelationType,
)
from relation_rules import zero_equality_implies_zero_inference_rule
from statement_proof_scope import StatementProofScope, reconstruct_statement_proof
from toda_rules import (
    TodaBracketMembershipStatement, TodaDeltaImageUpToSignStatement,
    TodaDeltaPreimageUpToSignStatement, TodaProp51FiniteDimensionalStatement,
    TodaProp26HopfBracketConsequenceStatement, TodaProp42ExactnessStatement,
    toda_eta_family_definition_statement,
)
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, ProofStepLink,
    UnifiedStatementRegistry,
)


ANCHOR = 'shared:0:phase163:archive:toda:tex:ch5:0004'
DIAGONAL = 'shared:3:adopted:assertion:toda51:diagonal'
PROP51 = 'shared:2:toda:adopted:prop5.1:finite_dimensional'
ETA_DEFINITION = 'shared:7:adopted:assertion:toda5:eta_family_definition'
ROOT = Path(__file__).resolve().parent
CH2 = 'ed3667788805a429140dedf5d183736e43e0f2c3'
CH4 = '4d0c32b196f4bd51c04650dd26b0fd7133b6d4f7'


@dataclass(frozen=True)
class Toda21CompositionSchema:
    """(2.1): right additivity; left additivity for a suspended right map."""
    right_formula: str = 'f o (g +/- h) = f o g +/- f o h'
    suspended_left_formula: str = '(f +/- g) o E h = f o E h +/- g o E h'


@dataclass(frozen=True)
class Toda26HopfBracketSchema:
    """Prop. 2.6: a:K->S^m, b:S^k->K, c:S^i->S^k."""
    conditions: tuple[str, str] = ('E(a o b)=0', 'b o c=0')
    formula: str = 'H{Ea,Eb,Ec}_1 = -Delta^-1(a o b) o E^2 c'


@dataclass(frozen=True)
class Toda45SuspensionCompositionSchema:
    """Lemma 4.5: n in {2,4,8}; beta in pi_(j-1)(S^(n-1))."""
    dimensions: tuple[int, ...] = (2, 4, 8)
    suspension_injective: bool = True
    formula: str = '(r iota_(n-1)) o beta = r beta'


@dataclass(frozen=True)
class HopfValueUpToSign:
    """A single map value up to sign, not a claim of two distinct values."""
    element: object
    positive_value: object


REVIEWED = (
    ('toda:tex:ch2:0001', '(2.1)', 2900,
     '4bb1cc2f1bf47b28f112c7a915a43102dc28565be465ec15d776dba34413d9ab',
     Toda21CompositionSchema()),
    ('toda:tex:ch2:0017', 'Proposition 2.6', 4500,
     '7214a32e70b96ecc85c8ca6bc5a03e564e40f51a8d7d420909f9d34fa8d5a532',
     Toda26HopfBracketSchema()),
    ('toda:tex:ch4:0011', 'Lemma 4.5', 7400,
     'f6d608623c54139a73045558f00786ca24b43c7278cc89087cb209f3c70b8385',
     Toda45SuspensionCompositionSchema()),
)


def build_lemma52_hopf_bridge(base=None, *, root: Path = ROOT) -> RegistryBridgeResult:
    """Extend the real shared bridge by exactly three reviewed source schemas.

    Archive records are never GIVEN leaves. The adopted file and archive text
    identities must both match before a new typed assertion can be introduced.
    The new assertion uses the original positioned reference, not a new rank.
    """
    root = Path(root)
    domain = adopted_order_domain(
        root / DEFAULT_MANIFEST.relative_to(ROOT),
        sources=((root / 'sources/toda/Toda_02_2.tex', CH2),
                 (root / 'sources/toda/Toda_04_2.tex', CH4),
                 (root / 'sources/toda/Toda_05_2.tex',
                  '579661138928499ba04a51327f686d9b971b5314')),
    )
    if domain is None:
        raise ValueError('unverified adopted source files or manifest')
    if base is None:
        base = build_shared_typed_bridge()
    anchor = base.registry.assertion(ANCHOR)
    anchor_ref = base.registry.reference(anchor.reference_id)
    anchor_text = anchor.content.get('source_text') if isinstance(anchor.content, dict) else None
    if (anchor.origin is not AssertionOrigin.SOURCE_ARCHIVE
            or not isinstance(anchor_text, str)
            or sha256(anchor_text.encode('utf-8')).hexdigest() !=
               '228252ff09fbaccabeb8304a701ff14e5800189cc88d565ffd53933a7b116196'
            or anchor_ref.locator != 'Lemma 5.2'
            or anchor_ref.publication_position != 8000
            or anchor_ref.publication_order_domain != domain):
        raise ValueError('unverified Lemma 5.2 statement anchor')
    registry = UnifiedStatementRegistry()
    for ref in base.registry._references.values():
        registry.add_reference(ref)
    for entry in base.registry._assertions.values():
        registry.add_assertion(entry)
    links = list(base.proof_links)
    for source_id, locator, pos, digest, schema in REVIEWED:
        candidates = tuple(a for a in base.registry._assertions.values()
                           if a.origin is AssertionOrigin.SOURCE_ARCHIVE
                           and isinstance(a.content, dict)
                           and a.content.get('source_statement_id') == source_id)
        if len(candidates) != 1:
            raise ValueError('missing or duplicate source archive: ' + locator)
        archive = candidates[0]
        ref = registry.reference(archive.reference_id)
        content = archive.content
        source_text = content.get('source_text')
        if (not isinstance(source_text, str)
                or sha256(source_text.encode('utf-8')).hexdigest() != digest
                or content.get('source_sha256') != digest
                or content.get('proof_eligible') is not False
                or ref.locator != locator or ref.publication_position != pos
                or ref.publication_order_domain != domain):
            raise ValueError('reviewed source identity mismatch: ' + locator)
        key = 'phase182:typed:' + source_id
        registry.add_assertion(AssertionEntry(
            assertion_id=key, reference_id=ref.reference_id,
            kind=AssertionKind.STATEMENT, content=schema,
            origin=AssertionOrigin.FIXED_STATEMENT,
            scope=('reviewed adopted source schema', source_id, digest),
        ))
        links.append(ProofStepLink(key, step=ProofStep(
            schema, (), ProofRule.GIVEN,
            inference_rule=InferenceRule(
                name='Cited Toda ' + locator,
                literature_reference=LiteratureReference('Toda ' + locator, locator=locator),
            ),
        )))
    return RegistryBridgeResult(registry, base.records, tuple(links))


def _iota(n):
    return HomotopyElement(name='ι_' + str(n), dimension=n,
                           generator=GeneratorSymbol(family='ι', index=n))


def _eq(lhs, rhs):
    return Relation(lhs, rhs, RelationType.EQUALITY)


def _zero(lhs):
    return Relation(lhs, Zero(), RelationType.ZERO)


def _two(value):
    return Multiple(2, value)


def _exact_expansion(name, goal, premises, description):
    """Private constructor for the fixed reviewed specializations below.

    Exact values are checked again on replay. This is not an arbitrary-goal
    rule API, and must never be exported as a general inference provider.
    """
    def guard(steps, bindings):
        return (len(steps) == len(premises)
                and all(type(step.conclusion) is type(p) and step.conclusion == p
                        for step, p in zip(steps, premises)))
    rule = InferenceRule(
        name=name, description=description,
        premise_patterns=tuple(PremisePattern(statement_type=type(p), statement_pattern=p)
                               for p in premises),
        match_guard=guard, conclusion_pattern=goal,
    )
    return GoalExpansion(rule, premises)


def lemma52_hopf_scope() -> StatementProofScope:
    """Symbolic i, alpha and arbitrary member beta: only the first conclusion."""
    i = ScalarSymbol('i')
    alpha = HomotopyElement(name='α', dimension=i)
    ip2 = ScalarSum(i, 2)
    beta = HomotopyElement(name='β', dimension=ip2, source=ip2, target=3)
    eta3 = toda_eta_family_definition_statement(3).element
    bracket = TodaBracket(eta3, _two(_iota(4)), Suspension(alpha), index=1)
    return StatementProofScope(ANCHOR, (
        HomotopyGroupMembershipStatement(alpha, i, 3),
        _zero(_two(alpha)), TodaBracketMembershipStatement(beta, bracket),
    ), (_eq(MapApplication(EHP_H_MAP, beta), IteratedSuspension(alpha, 2)),))


def build_lemma52_hopf_provider(bridge: RegistryBridgeResult):
    """Backward proposals for the exact symbolic first-clause task.

    All source leaves are resolved by StatementProofScope, not by this
    provider. General scalar, eta and EHP specializations and zero transfer
    use the existing factories. New rules are narrowly reviewed obligations.
    """
    scope = lemma52_hopf_scope()
    member, two_alpha_zero, bracket_member = scope.hypotheses
    target, = scope.conclusions
    alpha, beta, bracket = member.element, bracket_member.element, bracket_member.bracket
    eta2 = toda_eta_family_definition_statement(2).element
    def3, def4 = (toda_eta_family_definition_statement(n) for n in (3, 4))
    eta3, eta4 = def3.element, def4.element
    iota3, iota4, iota5 = (_iota(n) for n in (3, 4, 5))
    s21, s26, s45 = (row[-1] for row in REVIEWED)
    diagonal = bridge.registry.assertion(DIAGONAL).content
    p51 = bridge.registry.assertion(PROP51).content
    eta_schema = TodaEtaFamilyGeneralDefinition()
    prop42 = TodaProp42GeneralExactnessStatement()
    n = ScalarSymbol('n')
    expected_diagonal = _eq(TodaPrimaryGroup(n, n), FreeCyclicGroup(
        HomotopyElement(name='ι_n', dimension=n, generator=GeneratorSymbol(family='ι', index=n))))
    expected_higher = _eq(TodaPrimaryGroup(ScalarSum(n, 1), n), FiniteCyclicGroup(2,
        HomotopyElement(name='η_n', dimension=n, source=ScalarSum(n, 1), target=n,
                        generator=GeneratorSymbol(family='η', index=n))))
    expected_pi32 = _eq(TodaPrimaryGroup(3, 2), FreeCyclicGroup(eta2))
    expected_signed_delta = TodaDeltaImageUpToSignStatement(
        TodaDeltaMap(TodaPrimaryGroup(5, 5), TodaPrimaryGroup(3, 2)), iota5, _two(eta2))
    if (diagonal != expected_diagonal or type(p51) is not TodaProp51FiniteDimensionalStatement
            or p51.pi3_2_group_relation != expected_pi32
            or p51.delta_iota5_relation != expected_signed_delta
            or p51.higher_eta_group_relation != expected_higher):
        raise ValueError('unexpected prior typed source content')
    pi32 = expected_pi32
    signed_delta = expected_signed_delta
    higher = expected_higher
    pi55 = _eq(TodaPrimaryGroup(5, 5), FreeCyclicGroup(iota5))
    pi54 = _eq(TodaPrimaryGroup(5, 4), FiniteCyclicGroup(2, eta4))
    delta = TodaDeltaMap(TodaPrimaryGroup(5, 5), TodaPrimaryGroup(3, 2))
    exact = TodaProp42ExactnessStatement(TodaEHPExactnessWindow(
        delta.source_group, delta.target_group, TodaPrimaryGroup(4, 3),
        EHP_DELTA_MAP, EHP_E_MAP,
    ))
    comp_alpha = Composition(_two(iota3), alpha)
    comp_eta = Composition(eta2, _two(iota3))
    eq_alpha = _eq(comp_alpha, _two(alpha))
    eq_eta = _eq(comp_eta, _two(eta2))
    zero_alpha_comp = _zero(comp_alpha)
    two_eta4_zero = _zero(_two(eta4))
    e_two_eta3 = Suspension(_two(eta3))
    e_two_eta3_eq = _eq(e_two_eta3, _two(eta4))
    e_two_eta3_zero = _zero(e_two_eta3)
    e_inj = MapInjective(TodaSuspensionMap(TodaPrimaryGroup(4, 3), TodaPrimaryGroup(5, 4)))
    two_eta3_zero = _zero(_two(eta3))
    e_comp_eta_eq = _eq(Suspension(comp_eta), _two(eta3))
    e_comp_eta_zero = _zero(Suspension(comp_eta))
    e_eta2_eq = _eq(Suspension(eta2), eta3)
    e_iota_eq = _eq(Suspension(_two(iota3)), _two(iota4))
    e2alpha = IteratedSuspension(alpha, 2)
    consequence = TodaProp26HopfBracketConsequenceStatement(
        bracket_element=beta, bracket=bracket, delta_preimage_value=comp_eta,
        right_factor=e2alpha, sign=-1,
    )
    delta_inj = MapInjective(delta)
    preimage = TodaDeltaPreimageUpToSignStatement(delta, _two(eta2), iota5)
    signed_hopf = HopfValueUpToSign(beta, e2alpha)
    two_e2alpha_zero = _zero(_two(e2alpha))
    minus_e2alpha_eq = _eq(Multiple(-1, e2alpha), e2alpha)
    specializations = (diagonal, higher)
    expansions = (
        _exact_expansion('Toda Lemma 4.5: n=4, r=2', eq_alpha,
                         (s45, member), 'Use alpha in pi_i(S^3) and the n=4 identity-composition clause.'),
        GoalExpansion(zero_equality_implies_zero_inference_rule(), (two_alpha_zero, eq_alpha)),
        _exact_expansion('Toda (2.1): right additivity', eq_eta, (s21,),
                         'Right additivity and eta2 o iota3=eta2 give eta2 o 2iota3=2eta2.'),
        _exact_expansion('order of a cyclic generator', two_eta4_zero, (pi54,),
                         'The generator of the proved cyclic group of order two is annihilated by two.'),
        _exact_expansion('eta-family suspension at n=3', e_two_eta3_eq, (def3, def4),
                         'Suspension is additive and E(E eta2)=E^2 eta2, so E(2eta3)=2eta4.'),
        GoalExpansion(zero_equality_implies_zero_inference_rule(), (two_eta4_zero, e_two_eta3_eq)),
        _exact_expansion('Toda Lemma 4.5: suspension injectivity at n=4', e_inj, (s45,),
                         'Specialize the suspension injection to pi4(S^3) -> pi5(S^4).'),
        _exact_expansion('zero image under injective suspension', two_eta3_zero,
                         (e_inj, e_two_eta3_zero), 'The injective suspension has zero kernel.'),
        _exact_expansion('eta-family suspension at n=2', e_eta2_eq, (def3,),
                         'The cited n=3 definition identifies E eta2 with eta3.'),
        _exact_expansion('suspension preserves identity and integer multiples', e_iota_eq, (diagonal,),
                         'The identity of S^3 suspends to the identity of S^4; suspension is additive.'),
        _exact_expansion('suspend the Toda (2.1) equality', e_comp_eta_eq, (eq_eta, e_eta2_eq),
                         'Suspension preserves equality and addition, giving E(eta2 o 2iota3)=2eta3.'),
        GoalExpansion(zero_equality_implies_zero_inference_rule(), (two_eta3_zero, e_comp_eta_eq)),
        _exact_expansion('Toda Proposition 2.6: bracket Hopf consequence', consequence,
                         (s26, member, bracket_member, e_eta2_eq, e_iota_eq, e_comp_eta_zero, zero_alpha_comp),
                         'Apply a=eta2, b=2iota3, c=alpha; both defining zero conditions hold and the bracket is their once-suspended bracket.'),
        _exact_expansion('nonzero map between infinite cyclic groups is injective', delta_inj,
                         (exact, pi55, pi32, signed_delta),
                         'The EHP exact sequence consists of homomorphisms. On infinite cyclic groups the displayed signed generator image is multiplication by +2 or -2; its kernel is zero.'),
        _exact_expansion('signed Delta preimage under injection', preimage,
                         (delta_inj, signed_delta),
                         'For a fixed Delta the preimage is unique. The signed generator image identifies it up to the convention-dependent sign.'),
        _exact_expansion('normalize the signed Hopf value', signed_hopf,
                         (consequence, eq_eta, preimage, s21),
                         'Substitute the equal Delta argument and the signed identity preimage; composition with E^2 alpha is additive in the left factor by (2.1). The leading minus is absorbed in the sign.'),
        _exact_expansion('double suspension preserves the zero multiple', two_e2alpha_zero,
                         (two_alpha_zero,), 'E^2 is a homomorphism, so 2E^2 alpha=E^2(2alpha)=0.'),
        _exact_expansion('an element annihilated by two equals its negative', minus_e2alpha_eq,
                         (two_e2alpha_zero,), 'Add the inverse of E^2 alpha to 2E^2 alpha=0.'),
        _exact_expansion('eliminate the sign of the Hopf value', target,
                         (signed_hopf, minus_e2alpha_eq), 'Both possible signs give E^2 alpha.'),
    )
    # The three existing zero-transfer rules have general conclusion patterns.
    # Dispatch by the exact result of each reviewed use, not by pattern equality.
    goals = (eq_alpha, zero_alpha_comp, eq_eta, two_eta4_zero, e_two_eta3_eq,
             e_two_eta3_zero, e_inj, two_eta3_zero, e_eta2_eq, e_iota_eq,
             e_comp_eta_eq, e_comp_eta_zero, consequence, delta_inj, preimage,
             signed_hopf, two_e2alpha_zero, minus_e2alpha_eq, target)
    fixed = tuple(zip(goals, expansions))

    def provider(goal):
        matches = tuple(expansion for result, expansion in fixed
                        if type(result) is type(goal) and result == goal)
        if matches:
            return matches
        return (expand_cited_general_specialization(goal, specializations)
                + expand_cited_eta_definition(goal, (eta_schema,))
                + expand_cited_prop42_exactness(goal, (prop42,)))
    return provider


def reconstruct_lemma52_hopf(bridge: RegistryBridgeResult, *, scope=None):
    """Reconstruct and replay only H(beta)=E^2 alpha; never publish full lemma."""
    canonical = lemma52_hopf_scope()
    if scope is None:
        scope = canonical
    if (scope.citing_assertion_id != canonical.citing_assertion_id
            or scope.hypotheses != canonical.hypotheses
            or scope.conclusions != canonical.conclusions):
        raise ValueError('not the exact Lemma 5.2 first-clause task')
    return reconstruct_statement_proof(scope, bridge, build_lemma52_hopf_provider(bridge))
