"""R6: close the last two Lemma 5.2 clauses in the existing scoped search.

R4/R5 are reconstructed, not admitted as source facts. This is a four-root
conditional proof candidate, not a public completed-statement registration.
The domain of i is the positive integers, as in R5.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from barratt_hilton_rules import HomotopyGroupMembershipStatement
from expression import Composition, MapApplication, Multiple, ScalarSum, Zero
from homotopy_groups import (
    PrimaryComponent, PrimaryComponentMembershipStatement, TodaPrimaryGroup,
    TodaPrimaryGroupMembershipStatement, TodaEHPExactnessWindow,
)
from map_facts import EHP_H_MAP, EHP_DELTA_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r12_r11_prop42_unified import TodaProp42GeneralExactnessStatement
from phase165_r5_manifest_bridge import DEFAULT_MANIFEST
from phase180_publication_order_domain import adopted_order_domain
from phase182_lemma52_hopf import (
    ANCHOR, ROOT, CH4, REVIEWED, _eq, _zero, _two, _exact_expansion,
    lemma52_hopf_scope,
)
from phase182_lemma52_double import (
    DOUBLE_REVIEWED, build_lemma52_double_bridge, build_lemma52_double_provider,
    lemma52_double_scope,
)
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep
from statement_proof_scope import (
    StatementProofScope, _build_statement_proof_candidate, reconstruct_statement_proof,
)
from toda_rules import TodaProp42ExactnessStatement
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, ProofStepLink,
    UnifiedStatementRegistry,
)


@dataclass(frozen=True)
class Toda43PrimaryGroupDefinition:
    """The three branches of (4.3); no particular group order asserted."""
    diagonal: str = 'pi_n(S^n)'
    exceptional: str = 'E^-1(pi_(2n)(S^(n+1);2))'
    otherwise: str = 'pi_j(S^n;2)'


PRIMARY_ID = 'phase182:typed:toda:tex:ch4:0003'
PRIMARY_DIGEST = '2b65647fb206a676c725ee7e0e277997b03b1654307ac4a94e0a8ced8a59773f'


def build_lemma52_closure_bridge(double_bridge=None, *, root: Path = ROOT) -> RegistryBridgeResult:
    """Add only a reviewed definition (4.3), retaining the R4/R5 links."""
    root = Path(root)
    domain = adopted_order_domain(root / DEFAULT_MANIFEST.relative_to(ROOT), sources=(
        (root / 'sources/toda/Toda_04_2.tex', CH4),
    ))
    if domain is None:
        raise ValueError('unverified adopted Chapter IV or manifest')
    base = build_lemma52_double_bridge(root=root) if double_bridge is None else double_bridge
    scope = lemma52_hopf_scope()
    scope.validate(base)
    for sid, locator, position, digest, schema in REVIEWED + DOUBLE_REVIEWED:
        key = 'phase182:typed:' + sid
        entry = base.registry.assertion(key)
        ref = base.registry.reference(entry.reference_id)
        if (entry.content != schema or entry.scope != ('reviewed adopted source schema', sid, digest)
                or ref.locator != locator or ref.publication_position != position
                or ref.publication_order_domain != domain or not scope.source_allowed(base, key)):
            raise ValueError('prior typed source changed: ' + locator)
    rows = tuple(a for a in base.registry._assertions.values()
                 if a.origin is AssertionOrigin.SOURCE_ARCHIVE and isinstance(a.content, dict)
                 and a.content.get('source_statement_id') == 'toda:tex:ch4:0003')
    if len(rows) != 1:
        raise ValueError('missing or duplicate (4.3) archive')
    archive, = rows
    ref = base.registry.reference(archive.reference_id)
    content = archive.content
    source_text = content.get('source_text')
    if (not isinstance(source_text, str)
            or sha256(source_text.encode('utf-8')).hexdigest() != PRIMARY_DIGEST
            or content.get('source_sha256') != PRIMARY_DIGEST
            or content.get('proof_eligible') is not False
            or ref.locator != '(4.3)' or ref.publication_position != 6600
            or ref.publication_order_domain != domain):
        raise ValueError('reviewed (4.3) identity mismatch')
    registry = UnifiedStatementRegistry()
    for reference in base.registry._references.values():
        registry.add_reference(reference)
    for assertion in base.registry._assertions.values():
        registry.add_assertion(assertion)
    schema = Toda43PrimaryGroupDefinition()
    registry.add_assertion(AssertionEntry(
        PRIMARY_ID, ref.reference_id, AssertionKind.STATEMENT, schema,
        origin=AssertionOrigin.FIXED_STATEMENT,
        scope=('reviewed adopted source schema', 'toda:tex:ch4:0003', PRIMARY_DIGEST),
    ))
    link = ProofStepLink(PRIMARY_ID, step=ProofStep(
        schema, (), ProofRule.GIVEN, inference_rule=InferenceRule(
            name='Cited Toda (4.3)',
            literature_reference=LiteratureReference('Toda (4.3)', locator='(4.3)'),
        ),
    ))
    return RegistryBridgeResult(registry, base.records, base.proof_links + (link,))


def lemma52_closure_scope() -> StatementProofScope:
    """All four original conclusions; four-beta zero is an intermediate."""
    hopf = lemma52_hopf_scope()
    double = lemma52_double_scope()
    member, _, bracket_member = hopf.hypotheses
    i = member.group_dimension
    beta = bracket_member.element
    hp = hopf.conclusions[0]
    membership = TodaPrimaryGroupMembershipStatement(beta, TodaPrimaryGroup(ScalarSum(i, 2), 3))
    delta_zero = _zero(MapApplication(EHP_DELTA_MAP, hp.rhs))
    return StatementProofScope(ANCHOR, hopf.hypotheses,
                               (hp, double.conclusions[0], membership, delta_zero))


def build_lemma52_closure_provider(bridge: RegistryBridgeResult):
    """Fixed symbolic specializations plus the existing R4/R5 providers.

    No blanket symbolic EHP specializer is introduced. The exact n=2 window
    has index i+2 >= 3; the original Proposition 4.2 schema is a premise.
    """
    scope = lemma52_closure_scope()
    member, _, bracket_member = scope.hypotheses
    hopf, double, target_member, target_delta = scope.conclusions
    i = member.group_dimension
    ip2 = ScalarSum(i, 2)
    beta = bracket_member.element
    eta3 = bracket_member.bracket.first
    rep = double.rhs.right
    s21 = REVIEWED[0][-1]
    s11 = DOUBLE_REVIEWED[0][-1]
    s43 = Toda43PrimaryGroupDefinition()
    prop42 = TodaProp42GeneralExactnessStatement()
    ordinary = HomotopyGroupMembershipStatement(beta, ip2, 3)
    twice_rep_zero = _zero(_two(rep))
    twice_beta_eq = _eq(_two(_two(beta)), _two(double.rhs))
    double_composite_eq = _eq(_two(double.rhs), Composition(eta3, _two(rep)))
    zero_composite = _zero(Composition(eta3, _two(rep)))
    twice_composite_zero = _zero(_two(double.rhs))
    twice_twice_beta_zero = _zero(_two(_two(beta)))
    four_beta_eq = _eq(Multiple(4, beta), _two(_two(beta)))
    four_beta_zero = _zero(Multiple(4, beta))
    component = PrimaryComponentMembershipStatement(beta, PrimaryComponent(ip2, 3, 2))
    exact = TodaProp42ExactnessStatement(TodaEHPExactnessWindow(
        target_member.group, TodaPrimaryGroup(ip2, 5), TodaPrimaryGroup(i, 2),
        EHP_H_MAP, EHP_DELTA_MAP,
    ))
    hopf_member = TodaPrimaryGroupMembershipStatement(hopf.lhs, exact.window.middle_term)
    suspension_member = TodaPrimaryGroupMembershipStatement(hopf.rhs, exact.window.middle_term)
    delta_hopf_zero = _zero(MapApplication(EHP_DELTA_MAP, hopf.lhs))
    delta_equality = _eq(MapApplication(EHP_DELTA_MAP, hopf.rhs),
                         MapApplication(EHP_DELTA_MAP, hopf.lhs))
    fixed = []

    def add(name, goal, premises, explanation):
        fixed.append((goal, _exact_expansion(name, goal, premises, explanation)))

    from relation_rules import zero_equality_implies_zero_inference_rule
    from phase165_r3_recursive_search import GoalExpansion

    def zero_transfer(goal, zero, equality):
        fixed.append((goal, GoalExpansion(zero_equality_implies_zero_inference_rule(), (zero, equality))))

    add('Toda Lemma 1.1: ambient sphere group of indexed bracket', ordinary,
        (s11, member, bracket_member),
        'The bracket at n=1 with W=S^i and Z=S^3 lies in [E^2 W,Z]=pi_(i+2)(S^3).')
    add('double the proved equality', twice_beta_eq, (double,),
        'Multiplication by two preserves equality in the ambient homotopy group.')
    add('Toda (2.1): double of the outer composite', double_composite_eq, (s21, double),
        'Right additivity gives 2(eta3 o rep)=eta3 o 2rep.')
    add('postcompose the proved zero multiple', zero_composite, (twice_rep_zero,),
        'Composition with a null-homotopic map is zero.')
    zero_transfer(twice_composite_zero, zero_composite, double_composite_eq)
    zero_transfer(twice_twice_beta_zero, twice_composite_zero, twice_beta_eq)
    add('integer multiplication associates', four_beta_eq, (ordinary,),
        'In the homotopy group 4 beta = 2(2 beta).')
    zero_transfer(four_beta_zero, twice_twice_beta_zero, four_beta_eq)
    add('annihilation by four implies two-primary membership', component,
        (ordinary, four_beta_zero), '4=2^2; the order divides four, including the zero element.')
    add('Toda (4.3): two-primary subgroup is contained in Toda group', target_member,
        (s43, component),
        'Diagonal: the whole group. Exceptional j=2n-1: E preserves 2-power annihilation, so the element lies in the defining preimage. Otherwise: the two-primary subgroup itself.')
    add('Toda Proposition 4.2: symbolic H-Delta exact window', exact, (prop42,),
        'Set n=2 and the source equation index to i+1. For positive integer i the H-Delta window is pi_(i+2)^3 -> pi_(i+2)^5 -> pi_i^2.')
    add('Hopf image lies in the exact window middle group', hopf_member,
        (exact, target_member), 'H has the indicated source and target groups.')
    add('substitute Hopf equality in middle-group membership', suspension_member,
        (hopf_member, hopf), 'The proved Hopf equality identifies E^2 alpha with that member.')
    add('exactness kills the Hopf image', delta_hopf_zero,
        (exact, target_member, hopf_member), 'Image H is kernel Delta in the exact window.')
    add('substitute Hopf equality under Delta', delta_equality,
        (hopf, hopf_member, suspension_member, exact), 'Apply the same Delta to equal members of its source group.')
    zero_transfer(target_delta, delta_hopf_zero, delta_equality)
    prior = build_lemma52_double_provider(bridge)

    def provider(goal):
        matches = tuple(exp for expected, exp in fixed if type(expected) is type(goal) and expected == goal)
        return matches if matches else prior(goal)

    return provider


def _checked_lemma52_closure_scope(scope):
    canonical = lemma52_closure_scope()
    if scope is None:
        scope = canonical
    if (scope.citing_assertion_id != canonical.citing_assertion_id
            or scope.hypotheses != canonical.hypotheses or scope.conclusions != canonical.conclusions):
        raise ValueError('not the exact four-clause Lemma 5.2 task')
    return scope


def _build_lemma52_closure_candidate(bridge: RegistryBridgeResult, *, scope=None):
    """Internal Web search handoff; the caller must verify the returned forest."""
    scope = _checked_lemma52_closure_scope(scope)
    return _build_statement_proof_candidate(
        scope, bridge, build_lemma52_closure_provider(bridge),
    )


def reconstruct_lemma52_closure(bridge: RegistryBridgeResult, *, scope=None, return_common=False):
    scope = _checked_lemma52_closure_scope(scope)
    return reconstruct_statement_proof(
        scope, bridge, build_lemma52_closure_provider(bridge), return_common=return_common,
    )
