"""Read-only probes and explicit replays of already existing rules.

Nothing here is installed as a public provider. A successful replay is not a
public proof or a new GIVEN. Keep the original result and its open goals.
"""
from unittest.mock import patch

from expression import IteratedSuspension, Multiple, Suspension
from homotopy_groups import FiniteCyclicGroup, FreeCyclicGroup, DirectSumGroup, TodaIteratedSuspensionMap
from phase165_r12_r2_quotient_rules import CyclicStructureStatement
from phase165_r3_recursive_search import _typed_reference_steps
from phase169_r10d2_general_family_definition.family_citation import (
    CitedStableFamilyDefinition, canonical_member, expand_cited_stable_family,
    verified_source_positions,
)
from phase169_r10e4_ordered_db_prior.db_prior import (
    admitted_prior_group_step, exact_prior_database_result, verified_db_step,
)
from phase169_r10eq_r1_universal_stable_definition.definition import is_defined_stable_image
from phase174_r3_r5_finite_cyclic_extension.rule import (
    Toda48IndexTwoDoubleSuspensionStatement, expand_finite_index_two_cyclic_structure,
)
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase177_r5_general_suspension_equality_isolated.rule import (
    IMAGE_RULE, expand_suspension_image_equality, suspension_image_input,
)
from phase178_r1_k6_source_first_audit.audit import proof_tree, statement
from phase179_r1_source_first_audit import audit as r1
from phase179_r12_lemma514_source_isolated.source import canonical_lemma514
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import capture_public_result
from phase179_r28_cited_direct_sum_public.tests.test_public import verify_n8_public
from proof import ProofRule, ProofStep, Relation, RelationType, apply_inference_match, find_inference_matches_for_rule
from relation_rules import (
    equality_preserved_under_multiple_inference_rule, equality_symmetry_inference_rule,
    equality_transitivity_inference_rule,
)

CASES = ((8, 7), (9, 7))
FAMILY = CitedStableFamilyDefinition(9, 8, 7)
MEMBER_RULE = 'specialize cited stable-family definition'
FAMILY_RULE = 'consecutive cited stable-family instances imply generator image'
MULTIPLE_RULE = 'equality preserved under multiple'
SYMMETRY_RULE = 'equality symmetry'
TRANSITIVITY_RULE = 'equality transitivity'
CYCLIC_RULE = 'finite cyclic extension by an index-two injective image'


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def capture(n, k):
    require((n, k) in CASES, 'AUDIT_CASE_OUTSIDE_SCOPE')
    # Only the old audit helper's measurement whitelist is extended.
    with patch.object(r1, 'TARGETS', CASES):
        return capture_public_result(n, k)


def signature(options):
    return tuple((o.rule.name, o.subgoals) for o in options)


def exact_candidate(options, rule_name, subgoals):
    return any(name == rule_name and parents == subgoals
               for name, parents in signature(options))


def replay(rule, parents, goal):
    """Use first successful ordered match; never manufacture a proof leaf."""
    if any(not isinstance(p, ProofStep) for p in parents):
        return None
    for match in find_inference_matches_for_rule(rule, parents):
        if len(match.premises) != len(parents) or not all(a is b for a,b in zip(match.premises,parents)):
            continue
        step = apply_inference_match(match)
        if (step.rule is ProofRule.INFERENCE and type(step.conclusion) is type(goal)
                and step.conclusion == goal and step.premises == parents):
            return step
    return None


def replay_option(options, name, parents, goal):
    if any(not isinstance(p, ProofStep) for p in parents):
        return None
    required = tuple(p.conclusion for p in parents)
    for option in options:
        if option.rule.name == name and option.subgoals == required:
            step = replay(option.rule, parents, goal)
            if step is not None:
                return step
    return None


def source_record(bridge, claim):
    leaves = linked_cited_steps(bridge, claim)
    refs = []
    for leaf in leaves:
        for link in bridge.proof_links:
            if link.step is leaf:
                assertion = bridge.registry.assertion(link.assertion_id)
                ref = bridge.registry.reference(assertion.reference_id)
                refs.append({'assertion_id':link.assertion_id,'reference_id':assertion.reference_id,
                             'locator':ref.locator,'position':ref.publication_position})
    return (leaves[0] if len(leaves) == 1 else None,
            {'claim':statement(claim),'count':len(leaves),'references':refs})


def audit_ancestry(step, bridge, target):
    """Recheck the actual tree for audit only; no transferable certificate."""
    seen, active = set(), set()
    def visit(node):
        key = id(node)
        if key in active:
            return False
        if key in seen:
            return True
        active.add(key)
        try:
            if node.rule is ProofRule.GIVEN:
                valid = not node.premises and (verified_db_step(node, proof_target=target, bridge=bridge)
                         or any(s == node for s in linked_cited_steps(bridge,node.conclusion)))
            elif node.rule is ProofRule.INFERENCE and node.inference_rule is not None:
                valid = all(visit(p) for p in node.premises) and replay(node.inference_rule,node.premises,node.conclusion) is not None
            else:
                valid = False
            if valid:
                seen.add(key)
            return valid
        finally:
            active.remove(key)
    return visit(step)


def inspect_n8():
    row, context, result = capture(8,7)
    root = verify_n8_public(row,context,result)
    return {'public':row,'root_steps':len(proof_tree((root,))['nodes']),
            'root_tree':proof_tree((root,))}


def inspect_n9():
    row, context, result = capture(9,7)
    bridge, target, provider = context['bridge'], context['goal'], context['expansion_provider']
    require(target == exact_prior_database_result(9,7) and result.target == target.lhs,'TARGET_CHANGED')
    require(row['status'] in ('partial','search_failed') and row['web_key']=='generic-partial-proof'
            and not row['trust_verified'] and result.conclusion is None,'N9_BASELINE_CHANGED')
    require(row['target_given_count']==0 and not _typed_reference_steps(bridge,target)
            and admitted_prior_group_step(target.lhs,proof_target=target,bridge=bridge) is None,'TARGET_GIVEN_PRESENT')
    lower, mixed = exact_prior_database_result(7,7), exact_prior_database_result(8,7)
    require(type(target.rhs) is FiniteCyclicGroup and target.rhs.order==16
            and type(lower.rhs) is FiniteCyclicGroup and lower.rhs.order==8
            and type(mixed.rhs) is DirectSumGroup,'TARGET_PRESENTATION_CHANGED')
    free, = [s for s in mixed.rhs.summands if type(s) is FreeCyclicGroup]
    hopf, literal = canonical_lemma514()[:2]
    eq = Relation(Suspension(free.generator),target.rhs.generator,RelationType.EQUALITY)
    reverse = Relation(eq.rhs,eq.lhs,RelationType.EQUALITY)
    alias = Relation(Multiple(2,reverse.lhs),Multiple(2,reverse.rhs),RelationType.EQUALITY)
    named = Relation(alias.lhs,literal.rhs,RelationType.EQUALITY)
    require(literal.lhs==alias.rhs and literal.rhs==IteratedSuspension(lower.rhs.generator,2)
            and hopf.lhs.expression==free.generator,'LITERAL_SOURCE_MISMATCH')
    image = suspension_image_input(eq)
    member8, member9 = canonical_member(FAMILY,8),canonical_member(FAMILY,9)
    require(image is not None and member8 is not None and member9 is not None,'FAMILY_INPUT_MISSING')
    require(member8.suspension_exponent==0 and member9.suspension_exponent==1,'MEMBER_EXPONENT_CHANGED')
    index = Toda48IndexTwoDoubleSuspensionStatement(TodaIteratedSuspensionMap(2,lower.lhs,target.lhs))
    cyclic = CyclicStructureStatement(target.lhs,target.rhs.generator,16)
    goals = {'SOURCE':FAMILY,'MEMBER8':member8,'MEMBER9':member9,'IMAGE':image,
             'EQUALITY':eq,'REVERSE':reverse,'DOUBLE_ALIAS':alias,
             'DOUBLE_ALIAS_REVERSE':Relation(alias.rhs,alias.lhs,RelationType.EQUALITY),
             'DOUBLE_LITERAL':literal,'DOUBLE_NAMED':named,
             'DOUBLE_NAMED_REVERSE':Relation(named.rhs,named.lhs,RelationType.EQUALITY),
             'INDEX_TWO':index,'PRIOR':lower,'CYCLIC':cyclic,'ROOT':target}
    options = {key:tuple(provider(goal)) for key,goal in goals.items()}
    probes = {}
    for key,goal in goals.items():
        probes[key] = {'goal':statement(goal),'candidates':[{'rule':o.rule.name,'subgoals':[statement(g) for g in o.subgoals]} for o in options[key]],
                       'accepted_in_public_search':any(s.conclusion==goal for s in result.proven_steps),
                       'observed_in_public_search':any(c['goal']==statement(goal) for c in row['provider_calls']),
                       'exact_cited_count':len(_typed_reference_steps(bridge,goal))}
    family_leaf, family_report = source_record(bridge,FAMILY)
    literal_leaf, literal_report = source_record(bridge,literal)
    source_positions = dict(verified_source_positions())
    require(source_positions.get(9)==10450,'FAMILY_SOURCE_POSITION_CHANGED')
    if family_leaf is not None:
        require(len(family_report['references'])==1 and family_report['references'][0]['position']==source_positions[9],
                'SCREENED_FAMILY_POSITION_MISMATCH')
    if literal_leaf is not None:
        require(len(literal_report['references'])==1 and literal_report['references'][0]['locator']=='Lemma 5.14'
                and literal_report['references'][0]['position']==10400,'SCREENED_LEMMA514_POSITION_MISMATCH')
    prior = admitted_prior_group_step(lower.lhs,proof_target=target,bridge=bridge)
    require(prior is not None and prior.conclusion==lower and verified_db_step(prior,proof_target=target,bridge=bridge),'LOWER_DB_NOT_VERIFIED')
    accepted_index = next((s for s in result.proven_steps if s.conclusion==index and s.rule is ProofRule.INFERENCE),None)
    steps = {'SOURCE':family_leaf,'DOUBLE_LITERAL':literal_leaf,'INDEX_TWO':accepted_index,'PRIOR':prior}
    stages = {}

    def record(key, name, parent_keys, isolated_options=None, rule=None):
        parents = tuple(steps.get(k) for k in parent_keys)
        subgoals = tuple(goals[k] for k in parent_keys)
        public = exact_candidate(options[key],name,subgoals)
        from_public = replay_option(options[key],name,parents,goals[key])
        if rule is not None:
            isolated = replay(rule,parents,goals[key])
        else:
            isolated = replay_option(isolated_options or (),name,parents,goals[key])
        step = from_public if from_public is not None else isolated
        steps[key] = step
        valid = step is not None and audit_ancestry(step,bridge,target)
        require(step is None or valid,'REPLAY_ANCESTRY_REJECTED:'+key)
        stages[key] = {'rule':name,'public_exact_candidate':public,
                       'public_candidate_replay':from_public is not None,
                       'existing_rule_replay':isolated is not None,
                       'verified_replay':valid,
                       'missing_parent_keys':[k for k,p in zip(parent_keys,parents) if p is None],
                       'tree':proof_tree((step,)) if valid else None}

    available = (FAMILY,) if family_leaf is not None else ()
    for key in ('MEMBER8','MEMBER9'):
        record(key,MEMBER_RULE,('SOURCE',),expand_cited_stable_family(goals[key],available))
    record('IMAGE',FAMILY_RULE,('MEMBER8','MEMBER9'),expand_cited_stable_family(image,available))
    record('EQUALITY',IMAGE_RULE,('IMAGE',),expand_suspension_image_equality(eq))
    record('REVERSE',SYMMETRY_RULE,('EQUALITY',),rule=equality_symmetry_inference_rule())
    record('DOUBLE_ALIAS',MULTIPLE_RULE,('REVERSE',),rule=equality_preserved_under_multiple_inference_rule(2))
    record('DOUBLE_NAMED',TRANSITIVITY_RULE,('DOUBLE_ALIAS','DOUBLE_LITERAL'),rule=equality_transitivity_inference_rule())
    record('CYCLIC',CYCLIC_RULE,('INDEX_TWO','PRIOR','DOUBLE_NAMED'),expand_finite_index_two_cyclic_structure(cyclic))
    # Inspect the public root conversion without declaring a new complete result.
    record('ROOT','finite cyclic structure gives group relation',('CYCLIC',))
    return {'public':row,'probes':probes,'sources':{'family':family_report,'literal':literal_report},
            'family_source_position':source_positions[9],
            'stable_range_definition_accepts_image':is_defined_stable_image(image),
            'accepted_index_verified':accepted_index is not None and audit_ancestry(accepted_index,bridge,target),
            'stages':stages,'first_missing_public_connection':next((k for k,v in stages.items() if not v['public_exact_candidate']),None),
            'double_equality_replay_verified':stages['DOUBLE_NAMED']['verified_replay'],
            'cyclic_replay_verified':stages['CYCLIC']['verified_replay'],
            'root_replay_verified':stages['ROOT']['verified_replay']}
