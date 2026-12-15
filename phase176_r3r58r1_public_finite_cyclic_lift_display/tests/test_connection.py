"""Strict inverse checks and actual public Web integration."""
from phase175_r3r11_cited_hopf_narrative.projection import _rendered_sentence
from phase176_r3r57_composite_hopf_display_isolated.tests.live_stage_inputs import capture_public_stage
from phase176_r3r58_finite_cyclic_lift_display_isolated.projection import match_lift


def test_exact_replacements_and_unknown_bytes(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_prior_stage_is_preserved(request):
    from phase176_r3r60r2_public_citation_premise_elision.tests.historical_installer import assert_historical_installer

    assert_historical_installer(request)


def test_public_finite_cyclic_lift_on_verified_model():
    model, before, after, plan, actual, disabled = capture_public_stage('project_finite_cyclic_lift')
    steps, indices, visible_image, reference = match_lift(model)
    assert indices == (7, 9, 10, 13, 59, 60, 61)
    assert all(step is model.steps[i] for step, i in zip(steps, indices, strict=True))
    assert all(a is b for a, b in zip(steps[:5], steps[5].premises, strict=True))
    assert visible_image is model.steps[58]
    assert plan['premise_indices'] == list(indices[:5])
    assert (plan['lift_index'], plan['root_index']) == indices[5:]
    assert plan['exactness_reference'] == reference == 3
    assert (plan['codomain_order'], plan['kernel_multiple'], plan['subgroup_order']) == (8, 4, 2)

    root = '以上より, ' + _rendered_sentence(steps[-1])
    reasons = plan['added_sentences']
    assert len(reasons) == len(set(reasons)) == 3
    assert reasons[0] == r'完全性より, $\operatorname{Im} H=\ker\Delta=\{4\nu_{5}\}$.'
    assert r'$\operatorname{ord}(4\nu_{5})=\frac{8}{\gcd(8,4)}=2$' in reasons[1]
    assert '$H$ は単射' in reasons[2] and '位数 $2$ の生成元' in reasons[2]
    assert all(after.count(reason) == actual.count(reason) == 1 for reason in reasons)
    block = ''.join(reason + '\n\n' for reason in reasons)
    assert after == before.replace(root, block + root, 1)
    # The two later elisions still run when the lift explanation is disabled.
    assert actual == disabled.replace(root, block + root, 1)
