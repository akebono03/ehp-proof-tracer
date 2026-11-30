"""The actual public search remains partial at the reviewed typed kernel."""
from phase179_r7_finite_cyclic_source_first_audit.audit import observe


def test_public_signed_multiple_kernel_frontier():
    result = observe()
    assert result['status'] == 'partial'
    assert result['web_key'] == 'generic-partial-proof'
    assert result['target_given_count'] == 0
    assert result['source_leaf_count'] == 1
    assert result['verified_priors'] == [True, True]
    assert result['kernel_candidate_count'] == 0
    assert result['existing_free_rule_accepts'] is False
    assert result['existing_finite_rule_accepts'] is False
    assert result['arithmetic'] == {'domain_order': 8, 'codomain_order': 8, 'coefficient': 2,
                                   'image_order': 4, 'kernel_order': 2, 'kernel_multiple': 4}
    assert result['classification'] == 'SIGNED_PROPER_MULTIPLE_KERNEL_RULE_MISSING'
