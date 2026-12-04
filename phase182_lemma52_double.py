"""Lemma 5.2 second conclusion; cited Cor 3.7, not its independent proof.

The dimension i ranges over positive integers, as required by eta_(i+1).
CaseClaim and UniversalGroupClaim describe conditional/quantified obligations,
not new local hypotheses or proof leaves. Only the fixed symbolic task is
reviewed here; no new general-purpose inference API or group provider.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
from pathlib import Path

from barratt_hilton_rules import HomotopyGroupMembershipStatement
from expression import Composition, GeneratorSymbol, HomotopyElement, IteratedSuspension, Multiple, ScalarSum, ScalarSymbol, Suspension, TodaBracket, Zero
from homotopy_groups import FreeCyclicGroup, TodaPrimaryGroup, TodaSuspensionMap
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import GoalExpansion
from phase165_r5_manifest_bridge import DEFAULT_MANIFEST
from phase165_r12_r15_toda51 import Toda51BelowDiagonalZeroStatement
from phase165_r14_r6_generic_iso import MapInjective
from phase180_publication_order_domain import adopted_order_domain
from phase182_lemma52_hopf import (
    ANCHOR, ROOT, DIAGONAL, REVIEWED, _eq, _zero, _two, _iota, _exact_expansion,
    build_lemma52_hopf_bridge, build_lemma52_hopf_provider, lemma52_hopf_scope,
)
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep
from relation_rules import zero_equality_implies_zero_inference_rule
from statement_proof_scope import StatementProofScope, reconstruct_statement_proof
from toda_rules import (
    TodaBracketMembershipStatement, TodaLemma52BracketCompositionMembershipStatement,
    TodaLemma52BracketRepresentativeStatement, toda_eta_family_definition_statement,
)
from unified_statement_registry import AssertionEntry, AssertionKind, AssertionOrigin, ProofStepLink, UnifiedStatementRegistry


@dataclass(frozen=True)
class Toda11CosetSchema:
    """Indexed bracket: [E^(n+1)X,Z] o E^(n+1)c + a o E^n[EW,Y]."""
    positive_index_coset: bool = True
    first_term: str = '[E^(n+1)X,Z] o E^(n+1)c'
    second_term: str = 'a o E^n[EW,Y]'


@dataclass(frozen=True)
class Toda12ZeroEntrySchema:
    """Proposition 1.2(0): a defined bracket with a zero entry contains zero."""
    zero_entry_contains_zero: bool = True


@dataclass(frozen=True)
class Toda13SuspensionSchema:
    formula: str = '-E{a,E^n b,E^n c}_n subset {Ea,E^(n+1)b,E^(n+1)c}_(n+1)'


@dataclass(frozen=True)
class Toda14CompositionSchema:
    conditions: tuple[str, ...] = ('a o E^n b=0', 'b o c=0', 'c o d=0')
    formula: str = '{a,E^n b,E^n c}_n o E^(n+1)d = (-1)^(n+1) a o E^n{b,c,d}'


@dataclass(frozen=True)
class Toda37RepresentativeSchema:
    """Cited r=2 mod 4 branch only; k>0 is mandatory."""
    positive_stem_required: bool = True
    residue: int = 2
    modulus: int = 4
    eta_order: int = 2
    formula: str = 'E b o eta_(m+k+1) in {r iota_(m+1),E b,r iota_(m+k+1)}_1'


DOUBLE_REVIEWED = (
    ('toda:tex:ch1:0004', 'LABEL lem:double-coset', 1600,
     '1b83e325afd3cf9b5d76050bde8a7770d29fe1021a3a375d7fb36992147ac5d1', Toda11CosetSchema()),
    ('toda:tex:ch1:0006', 'Proposition 1.2', 1800,
     '03107202dd6e3d7c14ba27acd48752a9154bf996efe40808df5566f3390d6c92', Toda12ZeroEntrySchema()),
    ('toda:tex:ch1:0007', 'Proposition 1.3', 1900,
     '1436b8a26183920a5bc20bb58d73155b0bdb696284f27cf75ae76f3e7bd035da', Toda13SuspensionSchema()),
    ('toda:tex:ch1:0008', 'Proposition 1.4', 2000,
     'bb1a9ace16b435db0729fda04ea9de77a38aa7fdb58329a2e2fba152ebc8f51e', Toda14CompositionSchema()),
    ('toda:tex:ch3:0008', 'Corollary 3.7', 5400,
     '71fad6848937d4c11df63489b94057a3268704441e54f4ff44aef4246ac6212c', Toda37RepresentativeSchema()),
)


class IndexCase(Enum):
    POSITIVE_STEM = 'i > 3'
    LOW_DIMENSION = '1 <= i <= 3'


@dataclass(frozen=True)
class CaseClaim:
    index: ScalarSymbol
    case: IndexCase
    statement: object


@dataclass(frozen=True)
class UniversalGroupClaim:
    """For every element satisfying the binding, the relation holds."""
    binding: HomotopyGroupMembershipStatement
    relation: object


@dataclass(frozen=True)
class DefinedBracket:
    bracket: TodaBracket


@dataclass(frozen=True)
class ProjectedBracketCoset:
    """The signed, postcomposed bracket is a coset of the two image subgroups."""
    membership: TodaLemma52BracketCompositionMembershipStatement
    ambient: TodaPrimaryGroup
    first_binding: HomotopyGroupMembershipStatement
    first_image: object
    second_binding: HomotopyGroupMembershipStatement
    second_image: object


@dataclass(frozen=True)
class ProjectedBracketSingleton:
    """All elements of the indicated signed, postcomposed bracket coincide."""
    membership: TodaLemma52BracketCompositionMembershipStatement
    ambient: TodaPrimaryGroup


def build_lemma52_double_bridge(hopf_bridge=None, *, root: Path = ROOT) -> RegistryBridgeResult:
    """Extend the R4 context; use only pinned archive text and actual positions."""
    root = Path(root)
    domain = adopted_order_domain(root / DEFAULT_MANIFEST.relative_to(ROOT), sources=(
        (root / 'sources/toda/Toda_01_2.tex', 'c241522e2d60a2eeb7ddb5fd5f1f1e7039c3a38c'),
        (root / 'sources/toda/Toda_03_2.tex', 'd914b25d9fd154529a0b0559434661380c42a301'),
    ))
    if domain is None:
        raise ValueError('unverified adopted Chapter I/III or manifest')
    base = build_lemma52_hopf_bridge(root=root) if hopf_bridge is None else hopf_bridge
    scope = lemma52_hopf_scope()
    scope.validate(base)
    # The already-reviewed R4 sources must still be present and eligible.
    for source_id, locator, position, digest, schema in REVIEWED:
        key = 'phase182:typed:' + source_id
        entry = base.registry.assertion(key)
        ref = base.registry.reference(entry.reference_id)
        if (entry.content != schema or entry.scope != ('reviewed adopted source schema', source_id, digest)
                or ref.locator != locator or ref.publication_position != position
                or ref.publication_order_domain != domain or not scope.source_allowed(base, key)):
            raise ValueError('R4 typed source changed: ' + locator)
    registry = UnifiedStatementRegistry()
    for ref in base.registry._references.values():
        registry.add_reference(ref)
    for entry in base.registry._assertions.values():
        registry.add_assertion(entry)
    links = list(base.proof_links)
    for sid, locator, pos, digest, schema in DOUBLE_REVIEWED:
        rows = tuple(a for a in base.registry._assertions.values()
                     if a.origin is AssertionOrigin.SOURCE_ARCHIVE and isinstance(a.content, dict)
                     and a.content.get('source_statement_id') == sid)
        if len(rows) != 1:
            raise ValueError('missing or duplicate archive: ' + locator)
        archive, = rows
        ref = registry.reference(archive.reference_id)
        content = archive.content
        text = content.get('source_text')
        if (not isinstance(text, str) or sha256(text.encode('utf-8')).hexdigest() != digest
                or content.get('source_sha256') != digest or content.get('proof_eligible') is not False
                or ref.locator != locator or ref.publication_position != pos
                or ref.publication_order_domain != domain):
            raise ValueError('reviewed source identity mismatch: ' + locator)
        key = 'phase182:typed:' + sid
        registry.add_assertion(AssertionEntry(
            key, ref.reference_id, AssertionKind.STATEMENT, schema,
            origin=AssertionOrigin.FIXED_STATEMENT,
            scope=('reviewed adopted source schema', sid, digest),
        ))
        label = 'Lemma 1.1' if locator == 'LABEL lem:double-coset' else locator
        links.append(ProofStepLink(key, step=ProofStep(
            schema, (), ProofRule.GIVEN, inference_rule=InferenceRule(
                name='Cited Toda ' + label,
                literature_reference=LiteratureReference('Toda ' + label, locator=locator),
            ),
        )))
    return RegistryBridgeResult(registry, base.records, tuple(links))


def _indexed_iota(index, name):
    return HomotopyElement(name, index, generator=GeneratorSymbol(family='ι', index=index))


def _symbolic_eta(i):
    ip1, ip2 = ScalarSum(i, 1), ScalarSum(i, 2)
    return HomotopyElement('η_(i+1)', ip1, source=ip2, target=ip1,
                           generator=GeneratorSymbol(family='η', index=ip1))


def lemma52_double_scope() -> StatementProofScope:
    """The exact second-clause task with the same three hypotheses as R4."""
    original = lemma52_hopf_scope()
    member, _, bracket_member = original.hypotheses
    alpha = member.element
    eta3 = bracket_member.bracket.first
    eta = _symbolic_eta(member.group_dimension)
    target = _eq(_two(bracket_member.element), Composition(eta3, Composition(Suspension(alpha), eta)))
    return StatementProofScope(ANCHOR, original.hypotheses, (target,))


def build_lemma52_double_provider(bridge: RegistryBridgeResult):
    """Fixed reviewed symbolic obligations, with R4 subgoals reconstructed anew.

    In particular, neither a representative nor a bracket membership alone
    proves the equality; both universally zero image subgroups are required.
    Conditional cases remain typed statements throughout and are eliminated
    only after the two exhaustive positive-integer cases agree.
    """
    scope = lemma52_double_scope()
    member, two_alpha_zero, bracket_member = scope.hypotheses
    target, = scope.conclusions
    alpha, i = member.element, member.group_dimension
    beta = bracket_member.element
    ip1, ip2, ip3 = ScalarSum(i, 1), ScalarSum(i, 2), ScalarSum(i, 3)
    eta3, eta4 = (toda_eta_family_definition_statement(n).element for n in (3, 4))
    def3, def4 = (toda_eta_family_definition_statement(n) for n in (3, 4))
    eta = _symbolic_eta(i)
    iota3, iota4 = _iota(3), _iota(4)
    ii, ii1, ii2 = (_indexed_iota(i, 'ι_i'), _indexed_iota(ip1, 'ι_(i+1)'),
                    _indexed_iota(ip2, 'ι_(i+2)'))
    s21, _, s45 = (row[-1] for row in REVIEWED)
    s11, s12, s13, s14, s37 = (row[-1] for row in DOUBLE_REVIEWED)
    diagonal = bridge.registry.assertion(DIAGONAL).content
    below = Toda51BelowDiagonalZeroStatement()
    pi33 = _eq(TodaPrimaryGroup(3, 3), FreeCyclicGroup(iota3))
    ea = Suspension(alpha)
    rep = Composition(ea, eta)
    minus_rep = Multiple(-1, rep)
    signed_rep = Composition(eta3, minus_rep)
    positive_rep = target.rhs
    inner = TodaBracket(_two(iota3), alpha, _two(ii))
    indexed = TodaBracket(_two(iota4), ea, _two(ii1), index=1)
    first_zero = _zero(Composition(eta3, _two(iota4)))
    first_eq = _eq(first_zero.lhs, _two(eta3))
    second_zero = _zero(Composition(_two(iota3), alpha))
    third_zero = _zero(Composition(alpha, _two(ii)))
    third_eq = _eq(third_zero.lhs, _two(alpha))
    beta_degree = _eq(Composition(beta, _two(ii2)), _two(beta))
    e_iota3 = _eq(Suspension(_two(iota3)), _two(iota4))
    e_ii = _eq(Suspension(_two(ii)), _two(ii1))
    e2_ii = _eq(IteratedSuspension(_two(ii), 2), _two(ii2))
    inner_member = TodaLemma52BracketCompositionMembershipStatement(_two(beta), eta3, inner, 1, 1)
    transformed = TodaLemma52BracketCompositionMembershipStatement(_two(beta), eta3, indexed, -1, 0)
    defined = DefinedBracket(indexed)
    positive = CaseClaim(i, IndexCase.POSITIVE_STEM, TodaBracketMembershipStatement(rep, indexed))
    low_alpha = CaseClaim(i, IndexCase.LOW_DIMENSION, _zero(alpha))
    low_ea = CaseClaim(i, IndexCase.LOW_DIMENSION, _zero(ea))
    low_zero_member = CaseClaim(i, IndexCase.LOW_DIMENSION, TodaBracketMembershipStatement(Zero(), indexed))
    low_rep_zero = CaseClaim(i, IndexCase.LOW_DIMENSION, _zero(rep))
    low_rep_member = CaseClaim(i, IndexCase.LOW_DIMENSION, TodaBracketMembershipStatement(rep, indexed))
    rep_member = TodaBracketMembershipStatement(rep, indexed)
    representative = TodaLemma52BracketRepresentativeStatement(transformed, signed_rep)
    two_rep = _zero(_two(rep))
    # E alpha is a suspension, so use postcomposition by eta3 AFTER using
    # right additivity to establish 2(eta3 o E alpha)=0. To establish
    # 2(E alpha o eta) for arbitrary i, use the positive-stem eta order or
    # low-dimensional alpha=0, rather than assuming eta itself is suspended.
    positive_rep_zero = CaseClaim(i, IndexCase.POSITIVE_STEM, two_rep)
    low_rep_double = CaseClaim(i, IndexCase.LOW_DIMENSION, two_rep)
    sign_eq = _eq(minus_rep, rep)
    sign_composition_eq = _eq(signed_rep, positive_rep)
    # Lemma 1.1 with n=1, X=W=S^i, Y=S^3, Z=S^4.
    # The second domain is [EW,Y]=pi_(i+1)(S^3), not pi_(i+2)(S^4).
    gamma = HomotopyElement('γ', ip2, source=ip2, target=4)
    delta = HomotopyElement('δ', ip1, source=ip1, target=3)
    gamma_binding = HomotopyGroupMembershipStatement(gamma, ip2, 4)
    delta_binding = HomotopyGroupMembershipStatement(delta, ip1, 3)
    gamma_image = Composition(eta3, Composition(gamma, _two(ii2)))
    delta_image = Composition(eta3, Composition(_two(iota4), Suspension(delta)))
    coset = ProjectedBracketCoset(transformed, TodaPrimaryGroup(ip2, 3),
                                  gamma_binding, gamma_image, delta_binding, delta_image)
    egamma = Suspension(gamma)
    egamma_image = Suspension(gamma_image)
    gamma_middle = Composition(eta4, _two(egamma))
    gamma_last = Composition(_two(eta4), egamma)
    gamma_eq1 = UniversalGroupClaim(gamma_binding, _eq(egamma_image, gamma_middle))
    gamma_eq2 = UniversalGroupClaim(gamma_binding, _eq(gamma_middle, gamma_last))
    gamma_last_zero = UniversalGroupClaim(gamma_binding, _zero(gamma_last))
    gamma_middle_zero = UniversalGroupClaim(gamma_binding, _zero(gamma_middle))
    gamma_suspended_zero = UniversalGroupClaim(gamma_binding, _zero(egamma_image))
    gamma_inj = MapInjective(TodaSuspensionMap(TodaPrimaryGroup(ip2, 3), TodaPrimaryGroup(ip3, 4)))
    gamma_zero = UniversalGroupClaim(gamma_binding, _zero(gamma_image))
    delta_zero = UniversalGroupClaim(delta_binding, _zero(delta_image))
    singleton = ProjectedBracketSingleton(transformed, coset.ambient)
    signed_target = _eq(_two(beta), signed_rep)
    fixed = []

    def add(name, goal, premises, explanation):
        fixed.append((goal, _exact_expansion(name, goal, premises, explanation)))

    def zero_transfer(goal, zero, equality):
        fixed.append((goal, GoalExpansion(zero_equality_implies_zero_inference_rule(), (zero, equality))))

    add('Toda (2.1): eta3 right degree two', first_eq, (s21,),
        'Right additivity and identity composition yield eta3 o 2iota4 = 2eta3.')
    zero_transfer(first_zero, _zero(_two(eta3)), first_eq)
    add('Toda (2.1): alpha right degree two', third_eq, (s21, member),
        'The identity of S^i acts on the right, so alpha o 2iota_i = 2alpha.')
    zero_transfer(third_zero, two_alpha_zero, third_eq)
    add('Toda (2.1): beta right degree two', beta_degree, (s21, bracket_member),
        'The bracket element is a sphere map S^(i+2)->S^3; right degree two is doubling.')
    add('suspend the symbolic degree-two identity', e_ii, (diagonal,),
        'For the positive integer i, suspension of a degree-two identity has degree two in dimension i+1.')
    add('double suspension of the symbolic degree-two identity', e2_ii, (e_ii, diagonal),
        'Suspend once more, retaining degree two in dimension i+2.')
    add('Toda Proposition 1.4: indexed composition at n=1', inner_member,
        (s14, member, bracket_member, e_iota3, e2_ii, first_zero, second_zero, third_zero, beta_degree),
        'Use a=eta3,b=2iota3,c=alpha,d=2iota_i; E^2 d=2iota_(i+2) and (-1)^(1+1)=+1.')
    add('Toda Proposition 1.3: signed suspension inclusion at n=0', transformed,
        (s13, inner_member, member, e_iota3, e_ii, second_zero, third_zero),
        'E of the ordinary inner bracket is contained in the negative of the indexed once-suspended bracket; E preserves identities and multiples.')
    add('indexed bracket is defined', defined, (transformed,),
        'An exhibited member of eta3 composed with the negative bracket proves the inner indexed bracket is nonempty.')
    add('Toda Corollary 3.7: positive-stem r=2 representative', positive,
        (s37, member, two_alpha_zero, defined),
        'Conditional on i>3, take m=3,k=i-3>0,r=2; the cited residue-two branch gives the representative. Not an unconditional application.')
    add('low dimensions: alpha is zero', low_alpha, (member, two_alpha_zero, below, pi33),
        'Conditional on 1<=i<=3, below-diagonal groups vanish for i<3; at i=3 the group is free cyclic and has no two-torsion.')
    add('low dimensions: suspension preserves zero', low_ea, (low_alpha,),
        'Under the same low-dimensional condition, E alpha=0.')
    add('Toda Proposition 1.2(0): low-dimensional zero representative', low_zero_member,
        (s12, defined, low_ea), 'A defined bracket with its middle entry zero contains zero, under the low-dimensional condition.')
    add('low dimensions: the candidate representative is zero', low_rep_zero, (low_ea,),
        'Composition of the zero map E alpha with eta_(i+1) is zero, including i=1 where eta2 is not two-torsion.')
    add('low dimensions: substitute the zero representative', low_rep_member,
        (low_zero_member, low_rep_zero), 'The candidate equals zero and zero belongs to this bracket, in the same case.')
    add('exhaustive positive-integer index cases', rep_member, (positive, low_rep_member),
        'For the well-formed index i>=1, i>3 and 1<=i<=3 exhaust the cases, with the same bracket membership.')
    add('project the signed representative', representative, (transformed, rep_member),
        'The representative of the indexed bracket gives eta3 o (-(E alpha o eta_(i+1))) in its signed postcomposition.')
    # No new hypothesis on eta_(i+1): its order in the positive stem case
    # is supplied by the exact cited Cor 3.7 statement, which names eta as
    # the generator of a cyclic group of order two in that range.
    add('positive stem: representative annihilated by two', positive_rep_zero,
        (s37, positive, s21),
        'When i>3 the cited eta_(i+1) has order two; right additivity gives 2(E alpha o eta)=E alpha o 2eta=0.')
    add('low dimensions: double of zero representative', low_rep_double, (low_rep_zero,),
        'The zero representative is annihilated by two in the low-dimensional case.')
    add('representative annihilated by two in both cases', two_rep,
        (positive_rep_zero, low_rep_double), 'Eliminate the exhaustive cases, obtaining the zero multiple for every admissible i.')
    add('representative equals its negative', sign_eq, (two_rep,), 'In an abelian group, 2x=0 implies -x=x.')
    add('substitute sign equality under composition', sign_composition_eq,
        (sign_eq,), 'Postcomposition by eta3 preserves equality.')
    add('Toda Lemma 1.1: signed postcomposed bracket coset', coset,
        (s11, defined, transformed, s21),
        'At n=1 take X=W=S^i,Y=S^3,Z=S^4; apply the negative sign and the homomorphism given by postcomposition with eta3. The subgroups are invariant under negation.')
    add('Toda (2.1): suspend first indeterminacy term', gamma_eq1,
        (s21, def3, def4), 'For arbitrary gamma in pi_(i+2)(S^4), suspend the composite; use E eta3=eta4 and right additivity.')
    add('Toda (2.1): suspended right factor permits left additivity', gamma_eq2,
        (s21,), 'For every gamma, eta4 o (2 E gamma) = (2eta4) o E gamma because E gamma is suspended.')
    add('first indeterminacy: zero left factor', gamma_last_zero,
        (_zero(_two(eta4)),), 'For every gamma, composition with 2eta4=0 is zero.')
    add('first indeterminacy: substitute suspended distributivity', gamma_middle_zero,
        (gamma_eq2, gamma_last_zero), 'Pointwise equality and zero with the same bound variable.')
    add('first indeterminacy: suspended zero', gamma_suspended_zero,
        (gamma_eq1, gamma_middle_zero), 'Pointwise equality and zero with the same bound variable.')
    add('Toda Lemma 4.5: symbolic suspension injection at n=4', gamma_inj,
        (s45,), 'For every i, E:pi_(i+2)(S^3)->pi_(i+3)(S^4) is injective.')
    add('first indeterminacy: injective suspension kills the term', gamma_zero,
        (gamma_inj, gamma_suspended_zero), 'The first image lies in pi_(i+2)(S^3); its suspension is zero for each gamma, so it vanishes.')
    add('second indeterminacy: zero eta3 degree-two composite', delta_zero,
        (first_zero,), 'For every delta in pi_(i+1)(S^3), associativity gives (eta3 o 2iota4) o E delta=0.')
    add('both indeterminacy images vanish', singleton, (coset, gamma_zero, delta_zero),
        'The coset of the sum of the two zero image subgroups is a singleton. Both universally quantified vanishings are mandatory.')
    add('identify the arbitrary element with the representative', signed_target,
        (transformed, representative, singleton), 'Both elements lie in this same singleton; hence they are equal.')
    add('eliminate representative sign', target, (signed_target, sign_composition_eq),
        'Substitution yields exactly 2beta = eta3 o (E alpha o eta_(i+1)).')
    r4 = build_lemma52_hopf_provider(bridge)

    def provider(goal):
        matches = tuple(exp for expected, exp in fixed if type(expected) is type(goal) and expected == goal)
        return matches if matches else r4(goal)
    return provider


def reconstruct_lemma52_double(bridge: RegistryBridgeResult, *, scope=None):
    canonical = lemma52_double_scope()
    if scope is None:
        scope = canonical
    if (scope.citing_assertion_id != canonical.citing_assertion_id
            or scope.hypotheses != canonical.hypotheses or scope.conclusions != canonical.conclusions):
        raise ValueError('not the exact Lemma 5.2 second-clause task')
    return reconstruct_statement_proof(scope, bridge, build_lemma52_double_provider(bridge))
