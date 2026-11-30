"""Check the public candidate contract and actual verified Web proof."""
from homotopy_groups import TodaPrimaryGroup, TodaPrimaryGroupZeroStatement, TodaSuspensionMap
from map_property_rules import ImageZeroStatement
from phase165_r52_r9_shared_math import build_shared_typed_bridge, shared_expansion_provider
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase179_r5_zero_domain_image_isolated.rule import RULE_NAME, expand_zero_domain_image
from phase179_r6_zero_domain_image_public_connection.audit import observe
from proof import ProofStep


def image(q, n):
    return ImageZeroStatement(TodaSuspensionMap(TodaPrimaryGroup(q, n), TodaPrimaryGroup(q + 1, n + 1)))


def test_public_provider_reuses_verified_r5_without_new_leaves():
    root = exact_prior_database_result(3, 7)
    assert root == TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(10, 3))
    bridge = screen_independent_sources_for_derived_goal(build_shared_typed_bridge(), goal=root)
    before = tuple(bridge.proof_links), tuple(bridge.registry._assertions.items())
    public = shared_expansion_provider(bridge, proof_target=root)
    for q, n in ((9, 2), (9, 3)):
        goal = image(q, n)
        expected, = expand_zero_domain_image(goal, proof_target=root, bridge=bridge)
        candidates = public(goal)
        matches = tuple(o for o in candidates if o.rule.name == RULE_NAME)
        assert len(matches) == 1 and matches[0].subgoals == expected.subgoals
        assert matches[0].subgoals == (TodaPrimaryGroupZeroStatement(TodaPrimaryGroup(q, n)),)
        assert all(not isinstance(g, ProofStep) for g in matches[0].subgoals)
    for q, n in ((8, 2), (10, 3), (11, 3)):
        assert not any(o.rule.name == RULE_NAME for o in public(image(q, n)))
    assert before == (tuple(bridge.proof_links), tuple(bridge.registry._assertions.items()))


def test_actual_public_web_root_uses_verified_r5_ancestor():
    result = observe()
    assert result['status'] == 'complete'
    assert result['web_key'] == 'generic-complete-proof'
    assert result['trust_verified'] is True
    assert result['open_goal_count'] == result['target_given_count'] == 0
    assert result['r5_rule_used_in_root_ancestry'] is True
    assert result['r5_verified_prior'] is True
