"""Canonical group publication preserves the native proof result and its forest."""
from dataclasses import replace

import pytest

from homotopy_groups import TodaPrimaryGroup
import phase165_r52_partial_proof as results
from proof import ProofRule, ProofStep
from phase168_r3_41p13_trust_boundary import UnverifiedProofTree


@pytest.mark.parametrize('n,k,mode', [(3, 1, 'narrative'), (2, 7, 'outline'), (9, 7, 'narrative')])
def test_real_native_publication_preserves_search_result_and_context(n, k, mode, monkeypatch):
    import phase165_r55_nk_only_goal as selector
    import phase168_r3_41p13_trust_boundary as boundary
    import phase168_r3_4_link_bridge as links
    import phase168_r3_5_model_renderer as renderer
    import phase165_r52_r3_web_adapter as adapter
    import web_prior_group_proof_links as navigation
    from web_group_proof import build_standard_web_group_proof_view

    searched, verified, modeled, projected, adapted, rendered, contexts = [], [], [], [], [], [], []
    real_search = selector.search_group_from_registered_goal
    real_verify = boundary.verify_proof_tree_for_narrative
    real_link = links.build_linked_proof_narrative_model
    real_project = navigation.project_prior_group_proof_links
    real_adapter = adapter.build_partial_web_group_proof_view
    real_renderer = renderer.render_model_backed_narrative_markdown

    def forbidden(*args, **kwargs):
        pytest.fail('canonical group publication constructed a legacy result')

    def search(**kwargs):
        assert kwargs.get('return_common') is True
        sink = kwargs['context_sink']
        def capture(bridge):
            contexts.append(bridge)
            sink(bridge)
        result = real_search(**dict(kwargs, context_sink=capture))
        assert isinstance(result, results.ProofResult)
        searched.append(result)
        return result

    def verify(result, bridge, **kwargs):
        assert result is searched[-1] and bridge is contexts[-1]
        counts = real_verify(result, bridge, **kwargs)
        verified.append((result, bridge, counts))
        return counts

    def link(result, bridge):
        assert result is verified[-1][0] and bridge is verified[-1][1]
        model = real_link(result, bridge)
        modeled.append((result, model))
        return model

    def project(result, model, *, screened_bridge):
        assert result is modeled[-1][0] and model is modeled[-1][1]
        assert screened_bridge is contexts[-1]
        projected.append(result)
        return real_project(result, model, screened_bridge=screened_bridge)

    def adapt(result, **kwargs):
        assert result is modeled[-1][0] and kwargs['narrative_model'] is modeled[-1][1]
        adapted.append(result)
        return real_adapter(result, **kwargs)

    def render(result, model, **kwargs):
        assert result is adapted[-1] and model is modeled[-1][1]
        rendered.append(result)
        return real_renderer(result, model, **kwargs)

    monkeypatch.setattr(results.PartialProofResult, '__init__', forbidden)
    monkeypatch.setattr(selector, 'search_group_from_registered_goal', search)
    monkeypatch.setattr(boundary, 'verify_proof_tree_for_narrative', verify)
    monkeypatch.setattr(links, 'build_linked_proof_narrative_model', link)
    monkeypatch.setattr(navigation, 'project_prior_group_proof_links', project)
    monkeypatch.setattr(adapter, 'build_partial_web_group_proof_view', adapt)
    monkeypatch.setattr(renderer, 'render_model_backed_narrative_markdown', render)
    view = build_standard_web_group_proof_view(n=n, k=k, mode=mode, require_catalog_match=True)
    result, = searched
    assert result is verified[0][0] is modeled[0][0] is projected[0] is adapted[0] is rendered[0]
    assert len(verified) == len(modeled) == len(projected) == len(adapted) == len(rendered) == len(contexts) == 1
    assert result.search_request == TodaPrimaryGroup(n+k, n)
    assert result.status is results.ProofSearchStatus.COMPLETE
    assert result.proven_steps is result.recorded_steps and result.conclusion is result.conclusions[0]
    assert result.target is result.search_request
    model = modeled[0][1]
    assert model.steps[model.root_index] is result.roots[0]
    assert tuple(map(id, model.steps)) == tuple(map(id, result.recorded_steps))
    assert view.key == 'generic-complete-proof' and not view.partial_result and view.rendered_lines
    if (n,k) == (9,7):
        assert [(link.citation_number, link.n, link.k) for link in view.prior_group_links] == [(4,7,7)]


def test_native_explicit_goal_publication_preserves_record_without_legacy(monkeypatch):
    import phase165_r54_explicit_web_goal as explicit
    import phase168_r3_41p13_trust_boundary as boundary
    import phase165_r52_r3_web_adapter as adapter

    searched, verified, adapted = [], [], []
    real_search, real_verify, real_adapter = explicit.search_shared_group_goal, boundary.verify_proof_tree_for_narrative, adapter.build_partial_web_group_proof_view

    def forbidden(*args, **kwargs):
        pytest.fail('explicit publication constructed a legacy result')

    def search(**kwargs):
        assert kwargs.get('return_common') is True
        result = real_search(**kwargs)
        searched.append(result)
        return result

    def verify(result, bridge, **kwargs):
        verified.append(result)
        return real_verify(result, bridge, **kwargs)

    def adapt(result, **kwargs):
        adapted.append(result)
        return real_adapter(result, **kwargs)

    monkeypatch.setattr(results.PartialProofResult, '__init__', forbidden)
    monkeypatch.setattr(explicit, 'search_shared_group_goal', search)
    monkeypatch.setattr(boundary, 'verify_proof_tree_for_narrative', verify)
    monkeypatch.setattr(adapter, 'build_partial_web_group_proof_view', adapt)
    view = explicit.build_explicit_free_cyclic_eta_web_view(n=2, k=1, generator='eta_2')
    source, = searched
    published, = verified
    assert published is adapted[0]
    assert isinstance(source, results.ProofResult) and isinstance(published, results.ProofResult)
    assert source.recorded_steps is published.recorded_steps
    assert source.roots is published.roots and source.declared_goals is published.declared_goals
    assert not view.partial_result and view.rendered_lines


def test_native_incomplete_abstract_publication_keeps_sidecar_and_open_goal(monkeypatch):
    from phase165_r52_r9_shared_math import build_shared_typed_bridge
    from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
    from phase173_r4_r15r8_public_abstract_sidecar.attach import attach_certified_abstract_structure
    from web_group_proof import build_screened_web_group_proof_view
    import phase168_r3_41p13_trust_boundary as boundary
    import phase165_r52_r3_web_adapter as adapter

    bridge = build_shared_typed_bridge()
    goal = exact_prior_database_result(4, 31)
    base = results.ProofResult(status=results.ProofSearchStatus.SEARCH_FAILED,
        search_request=goal.lhs, declared_goals=(goal,), open_goals=(goal,),
        diagnostics=('named goal unresolved',), structure_status=results.GroupStructureStatus.UNKNOWN)
    native = attach_certified_abstract_structure(base, n=4, k=31, goal=goal, bridge=bridge)
    assert native.abstract_structure is not None
    captured = []
    real_adapter = adapter.build_partial_web_group_proof_view

    def forbidden(*args, **kwargs):
        pytest.fail('abstract-only evidence must not become a named or legacy proof')

    def adapt(result, **kwargs):
        captured.append((result, kwargs['narrative_model']))
        return real_adapter(result, **kwargs)

    monkeypatch.setattr(results.PartialProofResult, '__init__', forbidden)
    monkeypatch.setattr(boundary, 'verify_proof_tree_for_narrative', forbidden)
    monkeypatch.setattr(adapter, 'build_partial_web_group_proof_view', adapt)
    view = build_screened_web_group_proof_view(native, bridge=bridge, search_contexts=[])
    result, model = captured[0]
    assert result is native and model.abstract_structure is native.abstract_structure
    assert model.open_goals is native.open_goals and model.root_index is None
    assert any(step is native.abstract_structure.proof_step for step in model.steps)
    assert view.partial_result and view.abstract_structure_certified
    assert view.key == 'generic-partial-proof' and not view.prior_group_links
    assert view.rendered_lines and not native.conclusions and not native.roots


def test_native_group_boundary_rejects_unscoped_shape_and_replays_all_records():
    from phase165_r52_r9_shared_math import build_shared_typed_bridge
    from phase165_r55_nk_only_goal import search_group_from_registered_goal
    from phase166_r3t_goal_source_binding.goal_source import resolve_specialized_goal_citing_id
    from phase168_r3_41p13_trust_boundary import verify_proof_tree_for_narrative
    from phase168_r3_4_link_bridge import build_linked_proof_narrative_model
    from phase168_r3_12_body_binding import build_narrative_body_lines

    bridge, contexts = build_shared_typed_bridge(), []
    result = search_group_from_registered_goal(n=2, k=1, bridge=bridge, context_sink=contexts.append, return_common=True)
    assert result.status is results.ProofSearchStatus.COMPLETE
    screened, = contexts
    citing = resolve_specialized_goal_citing_id(bridge, result.conclusions[0])
    assert citing is not None
    assert verify_proof_tree_for_narrative(result, screened, citing_assertion_id=citing)[0] > 0
    for malformed in (replace(result, source_scope=object()),
                      replace(result, structure_status=None),
                      replace(result, status=results.ProofSearchStatus.PARTIAL)):
        assert not results.is_group_proof_result(malformed)
        with pytest.raises(TypeError, match='ProofResult'):
            verify_proof_tree_for_narrative(malformed, screened, citing_assertion_id=citing)
    fake = ProofStep('unregistered unused source', (), ProofRule.GIVEN)
    corrupted = replace(result, recorded_steps=result.recorded_steps + (fake,))
    with pytest.raises(UnverifiedProofTree, match='GIVEN'):
        verify_proof_tree_for_narrative(corrupted, screened, citing_assertion_id=citing)
    model = build_linked_proof_narrative_model(result, screened)
    copies = tuple(replace(step) for step in model.steps)
    with pytest.raises(ValueError, match='exact proof identities'):
        build_narrative_body_lines(result, replace(model, steps=copies))
