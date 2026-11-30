"""Replay the historical R7 kernel frontier with only the R9 addition disabled."""
from phase179_r7_finite_cyclic_source_first_audit.audit import observe
from phase179_r11_lemma513_public_completion.tests.historical import without_lemma513_public_source


def test_public_signed_multiple_kernel_frontier(monkeypatch):
    from phase179_r9_signed_multiple_kernel_public import provider as r9
    # R7 recorded the pre-connection frontier; this is not the live R9 gate.
    with monkeypatch.context() as m:
        m.setattr(r9, 'expand_public_signed_multiple_kernel', lambda *args, **kwargs: ())
        with without_lemma513_public_source():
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
