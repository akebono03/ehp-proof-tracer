"""Shared Phase 165 typed backward-search path. Never replay saved proofs.

Typed source claims may be reused across goals; a source's role as a leaf
is not a license to use an untyped archive or an earlier derived proof.
"""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from homotopy_groups import FreeCyclicGroup, TodaPrimaryGroup
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r14_r6_generic_iso import GeneratorImage, MapIsomorphism, expand_generic_iso_goal
from phase165_r14_r9_ehp_exactness import expand_generic_ehp_hopf_goal
from phase165_r14_r11_delta_zero import expand_delta_zero_from_suspension_iso
from phase165_r14_r14_diagonal_and_prop42 import expand_diagonal_suspension
from phase165_r14_r33_final_group import reverse_free_cyclic_transport_rule
from phase165_r3_recursive_search import GoalExpansion
from phase165_r6_2_unified_registry_r3_r4.context_provider_registry import build_context_expansion_provider_registry
from phase165_r6_2_unified_registry_r3_r3.provider_registry import build_shared_expansion_provider_registry
from phase165_r6_2_unified_registry_r1.unified_backward_rule_registry import build_unified_backward_rule_registry
from phase165_r52_r2_search_adapter import search_registered_partial_proof
from phase165_r52_partial_proof import GroupStructureStatus, ProofSearchStatus
from proof import ProofRule, ProofStep, Relation, RelationType
from unified_statement_registry import (
    AssertionOrigin, UnifiedStatementRegistry,
)


def build_shared_typed_bridge(*, sources: tuple[RegistryBridgeResult, ...] | None = None) -> RegistryBridgeResult:
    """Merge eligible typed statements without importing derived group proofs.

    The R38 adopted-Tex *source assertions* are currently the first available
    rigorously linked typed leaves. They are shared with every query, not
    selected because the requested group is pi3^2.
    """
    default_sources = sources is None
    if sources is None:
        from phase165_r9_production_wiring import discover_goal_search_inputs
        from phase165_r14_r38_direct_registry import build_adopted_typed_reference_registry
        production = discover_goal_search_inputs().bridge
        from phase168_r2_7_4_typed_registry_bridge.phase168_r2_7_4_literature_connection import (
            connect_explicit_literature_components,
        )
        production = connect_explicit_literature_components(production)
        adopted_tex = Path(__file__).resolve().with_name("phase165_r14_r39_toda51.tex")
        from phase165_r52_r13_reference_registration import build_adopted_prop51_reference
        from phase165_r52_r27_r5_literature import build_typed_literature_bridge
        from phase165_r57_r20_general_specialization import build_adopted_toda51_diagonal_reference
        literature = build_typed_literature_bridge(production)
        from phase165_r12_r11_prop42_unified import build_adopted_prop42_general_reference
        from phase165_r12_r15_toda51 import build_adopted_toda51_zero_reference
        from phase165_r12_r20_eta_definition import build_cited_eta_family_definition
        from phase169_r3h_source_registry import build_adopted_toda53_hopf_reference
        sources = (production, build_adopted_typed_reference_registry(adopted_tex),
                   build_adopted_prop51_reference(),
                   build_adopted_toda51_diagonal_reference(adopted_tex)) + (literature, build_adopted_prop42_general_reference(), build_adopted_toda51_zero_reference(adopted_tex), build_cited_eta_family_definition(Path(__file__).resolve().parent / 'sources' / 'toda' / 'Toda_05_2.tex'),
                   build_adopted_toda53_hopf_reference(production))
        from phase169_r10d2_general_family_definition.family_citation import (
            build_cited_stable_family_definitions,
        )
        from phase169_r10e8_hyoujigen_generic_suspension.chapter_vi_reference import (
            build_cited_chapter_vi_family_definitions,
        )
        sources = sources + (
            build_cited_stable_family_definitions(),
            build_cited_chapter_vi_family_definitions(),
        )
        from phase169_r10eo_r3_reviewed_definition_bridge.reviewed_definitions import (
            build_cited_reviewed_definitions,
        )
        sources = sources + (build_cited_reviewed_definitions(),)
        from phase171_r2e_toda53_double_reference import (
            build_adopted_toda53_double_reference,
        )
        sources = sources + (build_adopted_toda53_double_reference(production),)
        from phase171_r2h_prop22_cited_hopf.source import (
            build_cited_prop22_right_reference,
        )
        sources = sources + (build_cited_prop22_right_reference(production),)
        from phase174_r3_r6_source_extension.source import build_cited_extension_sources
        sources = sources + (build_cited_extension_sources(),)
        from phase174_r3_r6_r2_prop44_lemma54.source import (
            build_cited_preprop44_splitting,
        )
        sources = sources + (build_cited_preprop44_splitting(),)
        from phase174_r3_r7_r13_cited_annihilator_bridge.registry import (
            build_isolated_toda59_annihilator_bridge,
        )
        sources = sources + (build_isolated_toda59_annihilator_bridge(),)
        from phase174_r3_r7_r30_prop27_public_provider_wiring.provider import (
            register_positioned_prop27,
        )
        sources = sources + (register_positioned_prop27(Path(__file__).resolve().parent),)
        from phase174_r3_r7_r34_prior_lower_delta_source_wiring.source import (
            build_cited_lower_delta_sources,
        )
        sources = sources + (
            build_cited_lower_delta_sources(Path(__file__).resolve().parent),
        )
        # Phase 175 R4R10: source-only (5.8) and universal Proposition 2.5.
        from phase175_r4r10_cited_58_prop25_public.source import (
            build_cited_58_prop25_sources,
        )
        sources = sources + (build_cited_58_prop25_sources(),)
        # Phase 175 R4R12R10R1: cite Toda (5.11) without re-proving it.
        from phase175_r4r12r10r1_cited_511_public.source import (
            build_cited_511_source,
        )
        sources = sources + (build_cited_511_source(),)
        # Phase 176 R3R16: cited particular clause, not a direct image GIVEN.
        from phase175_r3r9_lemma57_explicit_public.source import (
            build_explicit_lemma57_source,
        )
        sources = sources + (
            build_explicit_lemma57_source(Path(__file__).resolve().parent),
        )
    # Phase 176 R3R28: append a separate source-checked (5.5) quadruple clause.
    # Existing source indices remain unchanged; no target group is GIVEN.
    if default_sources:
        from phase176_r3r27r1_toda55_quadruple_isolated.source import (
            build_cited_toda55_quadruple_source,
        )
        sources = sources + (build_cited_toda55_quadruple_source(),)
    # R3R48: append the independently cited signed Lemma 5.7 clause.
    if default_sources:
        from phase176_r3r48_cited_finite_delta_kernel.source import build_cited_lemma57_delta_source
        sources = sources + (build_cited_lemma57_delta_source(),)
    # Phase 178 R15R2: append the reviewed, positioned Toda (5.12) claims.
    if default_sources:
        from phase178_r15_toda512_isolated.source import build_cited_512_source
        sources = sources + (build_cited_512_source(),)
    # Phase 178 R16R2: append the reviewed, positioned Toda (5.13) images.
    if default_sources:
        from phase178_r16_toda513_isolated.source import build_cited_513_source
        sources = sources + (build_cited_513_source(),)
    # Phase 179 R11: append only the reviewed Lemma 5.13 Hopf image.
    if default_sources:
        from phase179_r10_lemma513_hopf_image_isolated.source import build_cited_lemma513_source
        sources = sources + (build_cited_lemma513_source(),)
    # Phase 179 R13: append the six reviewed Lemma 5.14 equalities.
    if default_sources:
        from phase179_r12_lemma514_source_isolated.source import build_cited_lemma514_source
        sources = sources + (build_cited_lemma514_source(),)
    # Phase 179 R15: append the two reviewed Toda (5.14) short exact sequences.
    if default_sources:
        from phase179_r14_cited_short_exact_cardinality_isolated.source import (
            build_cited_514_source,
        )
        sources = sources + (build_cited_514_source(),)
    registry = UnifiedStatementRegistry()
    links = []
    records = []
    for index, source in enumerate(sources):
        if not isinstance(source, RegistryBridgeResult):
            raise TypeError("source must be RegistryBridgeResult")
        # R3-C: reuse Phase 163 positions on original reference IDs before
        # shared: index namespacing. No locator or synthetic rank matching.
        from phase166_r3b_publication_order_binding.phase166_r3b_publication_order_binding import (
            connect_phase163_publication_order,
        )
        source, _publication_binding = connect_phase163_publication_order(source)
        prefix = f"shared:{index}:"
        for ref in source.registry._references.values():
            registry.add_reference(replace(ref, reference_id=prefix + ref.reference_id))
        for assertion in source.registry._assertions.values():
            if assertion.origin is AssertionOrigin.PROOF_INTERNAL:
                continue
            registry.add_assertion(replace(
                assertion, assertion_id=prefix + assertion.assertion_id,
                reference_id=prefix + assertion.reference_id,
                component_position=(
                    assertion.component_position * 100
                    if assertion.component_position is not None
                    and assertion.component_position < 100
                    else assertion.component_position
                ),
                dependencies=tuple(prefix + dep for dep in assertion.dependencies),
            ))
        eligible_ids = {
            a.assertion_id for a in source.registry._assertions.values()
            if a.origin is AssertionOrigin.FIXED_STATEMENT
        }
        for link in source.proof_links:
            if link.assertion_id not in eligible_ids:
                continue
            if link.step is not None and (
                link.step.rule is not ProofRule.GIVEN
                or link.step.conclusion != source.registry.assertion(link.assertion_id).content
            ):
                raise ValueError("source link is not a typed fixed Reference")
            links.append(replace(link, assertion_id=prefix + link.assertion_id))
        records.extend(
            replace(record, assertion_id=prefix + record.assertion_id)
            if record.assertion_id is not None else record
            for record in source.records
        )
    from phase165_r52_r12_component_bridge import expand_cited_given_components
    from phase166_r3l_reference_order import connect_all_reference_orders
    joined = expand_cited_given_components(
        RegistryBridgeResult(registry, tuple(records), tuple(links))
    )
    # Leave archived assertion identities untouched. In the default context,
    # these four old concrete (5.1) GIVENs must be derived by the already
    # registered universal source instead of short-circuiting the Proof Tree.
    if default_sources:
        legacy_ids = {
            "shared:1:adopted:assertion:1",
            "shared:1:adopted:assertion:2",
            "shared:1:adopted:assertion:4",
            "shared:1:adopted:assertion:6",
        }
        joined = RegistryBridgeResult(
            joined.registry, joined.records,
            tuple(link for link in joined.proof_links
                  if link.assertion_id not in legacy_ids),
        )
    # Preserve registered mathematical statements/IDs, but keep one direct
    # GIVEN for the Hopf-image fact; relation views are derived by a rule.
    hopf_relation_ids = {
        "shared:2:toda:adopted:prop5.1:eta2_hopf_relation",
        "shared:2:toda:adopted:prop5.1:finite_dimensional:component:eta2_hopf_relation",
    }
    joined = RegistryBridgeResult(
        joined.registry,
        joined.records,
        tuple(link for link in joined.proof_links
              if link.assertion_id not in hopf_relation_ids),
    )
    ordered, _order_report = connect_all_reference_orders(joined)
    if default_sources:
        from phase166_r3p_position_binding import place_r3p_reference_positions
        return place_r3p_reference_positions(ordered)
    return ordered


def shared_expansion_provider(bridge: RegistryBridgeResult, extra_providers: tuple = (), *, proof_target=None, prior_conclusions: tuple = ()):
    """Build backward proposals from typed source witnesses and common rules."""
    if not isinstance(bridge, RegistryBridgeResult):
        raise TypeError("bridge must be RegistryBridgeResult")
    # Phase 176 R3R16: source-screened Lemma 5.7 and generic typed
    # right-composition zero-image inference; both remain open DFS subgoals.
    from phase176_r3r16_public_connection.provider import (
        build_public_lemma57_right_provider,
    )
    extra_providers = (
        build_public_lemma57_right_provider(bridge),
    ) + tuple(extra_providers)
    # Phase 175 R4R12R13R4: retain H=0 as a verified intermediate ProofStep.
    # All subgoals are resolved by the ordinary source-first recursive search.
    from phase175_r4r12r13r4_hopf_zero_public.provider import (
        expand_public_hopf_zero_ehp,
    )
    extra_providers = (expand_public_hopf_zero_ehp,) + tuple(extra_providers)
    # Phase 175 R4R12R13R3: conditional Delta injectivity and E surjectivity.
    # Every parent is independently verified by recursive proof search.
    from phase175_r4r12r13r3_public_delta_e_bridge.provider import (
        build_public_delta_e_provider,
    )
    extra_providers = (build_public_delta_e_provider(bridge),) + tuple(extra_providers)
    # Phase 175 R4R12R9: infer a generator image from a proved typed
    # Delta equality; the equality itself remains an independent proof goal.
    from phase175_r4r12r9_delta_generator_image_bridge.rule import (
        expand_proved_delta_equality_image,
    )
    extra_providers = (expand_proved_delta_equality_image,) + tuple(extra_providers)
    # Phase 175 R4R10: screened literature claims produce only open subgoals.
    # Phase 175 R4R12R10R1: cited (5.11) becomes an inferred typed equality.
    from phase175_r4r12r10r1_cited_511_public.provider import (
        build_cited_511_provider,
    )
    extra_providers = (build_cited_511_provider(bridge),) + tuple(extra_providers)
    from phase175_r4r10_cited_58_prop25_public.provider import (
        build_cited_58_prop25_provider,
    )
    extra_providers = (build_cited_58_prop25_provider(bridge),) + tuple(extra_providers)
    # Phase 175 R4R11: signed two-torsion normalization is conditional.
    # It requires verified Prop 2.5, order-two and eta-family premises.
    from phase175_r4r11_signed_eta_torsion_public.provider import (
        build_signed_eta_torsion_provider,
    )
    extra_providers = (build_signed_eta_torsion_provider(bridge),) + tuple(extra_providers)
    # Phase 175 R4R12: propose the already-audited generic EHP quotient.
    # All six independent proof obligations remain mandatory.
    from phase175_r4r12_public_two_summand_quotient.provider import (
        build_public_two_summand_quotient_provider,
    )
    extra_providers = (
        build_public_two_summand_quotient_provider(proof_target=proof_target),
    ) + tuple(extra_providers)
    # Phase 175 R4R14R5: source-screened composite-value zero transport.
    # Each premise is still proved by the shared source-first DFS.
    from phase175_r4r14r5_public_zero_transport.provider import (
        build_public_composite_zero_transport_provider,
    )
    extra_providers = (
        build_public_composite_zero_transport_provider(bridge),
    ) + tuple(extra_providers)
    # Phase 175 R4R14R9: independently cited finite-cyclic zero image.
    # The R41 DB-specific verification remains unchanged.
    from phase175_r4r14r9_literature_zero_image.provider import (
        build_literature_zero_image_provider,
    )
    extra_providers = (
        build_literature_zero_image_provider(
            bridge=bridge, proof_target=proof_target,
        ),
    ) + tuple(extra_providers)
    # R41: retain DB-prior provenance and the actual cited source boundary.
    # This only proposes an inference; it never registers a proof or GIVEN.
    from phase174_r3_r7_r41_adopted_db_zero_image_public_wiring.provider import (
        build_public_adopted_zero_image_provider,
    )
    extra_providers = (
        build_public_adopted_zero_image_provider(
            bridge=bridge, proof_target=proof_target,
        ),
    ) + tuple(extra_providers)
    # R43: add only two source-dependent, conditional EHP map-property goals.
    # No citation, verified proof, or GIVEN is registered by these providers.
    from phase174_r3_r7_r5_zero_image_hopf_injective.rule import (
        expand_hopf_injective_from_zero_image,
    )
    from phase174_r3_r7_r37_upper_delta_surjectivity_isolated.rule import (
        expand_upper_delta_surjectivity,
    )
    extra_providers = (
        expand_hopf_injective_from_zero_image,
        expand_upper_delta_surjectivity,
    ) + tuple(extra_providers)
    # R56: two ordinary typed EHP consequences, shared by every root query.
    # Prefer the two-step generator route while preserving the old R37 rule.
    from phase174_r3_r7_r56_cyclic_generator_bridge.rule import (
        expand_cyclic_generator_from_hopf,
        expand_delta_surjectivity_from_generator,
    )
    extra_providers = (
        expand_delta_surjectivity_from_generator,
        expand_cyclic_generator_from_hopf,
    ) + tuple(extra_providers)
    # R4-4 stage4: exactness-map binding from cited fixed statements only.
    from phase165_r6_2_r4_r4_stage4_binding import build_exactness_binding_provider
    from phase165_r12_r11_prop42_unified import build_prop42_specialization_provider
    from phase165_r12_r12_ehp_consequences import expand_ehp_exactness_consequences
    from phase165_r12_r13_kernel_image import build_concrete_kernel_provider
    from phase165_r12_r26_map_candidates import build_cited_eta_quotient_provider
    extra_providers = (build_cited_eta_quotient_provider(bridge),) + tuple(extra_providers)
    from phase165_r12_r28_presentation_connection import expand_eta_presentation
    extra_providers = (expand_eta_presentation,) + tuple(extra_providers)
    from phase165_r12_r29_kernel_connection import expand_kernel_multiple_from_suspension
    extra_providers = (expand_kernel_multiple_from_suspension,) + tuple(extra_providers)
    from phase165_r12_r30_ehp_surjectivity import expand_ehp_whole_image
    extra_providers = (expand_ehp_whole_image,) + tuple(extra_providers)
    from phase165_r12_r31_proven_cyclic_reuse import expand_free_cyclic_structure_from_relation
    extra_providers = (expand_free_cyclic_structure_from_relation,) + tuple(extra_providers)
    extra_providers = (build_concrete_kernel_provider(bridge),) + tuple(extra_providers)
    extra_providers = (build_exactness_binding_provider(bridge), build_prop42_specialization_provider(bridge), expand_ehp_exactness_consequences) + tuple(extra_providers)
    # Phase 169 R3E: connect the pre-existing typed EHP goal expansions.
    # These propose subgoals only; no completed map property or proof leaf is inserted.
    from phase165_r14_r5_ehp_connection import (
        expand_registered_ehp_goal, expand_registered_ehp_terminal_goal,
        expand_cited_ehp_terminal_goal,
    )
    extra_providers = (expand_registered_ehp_goal,) + tuple(extra_providers)
    available = []
    for link in bridge.proof_links:
        if link.step is None or link.step.rule is not ProofRule.GIVEN:
            continue
        assertion = bridge.registry.assertion(link.assertion_id)
        if assertion.origin is AssertionOrigin.FIXED_STATEMENT:
            available.append(link.step.conclusion)

    # Phase 176 R3R28: conditional general right-hand side of Toda (5.5).
    # The source and both definitions must survive source-first screening.
    from phase176_r3r27r1_toda55_quadruple_isolated.source import (
        expand_cited_quadruple,
    )
    def expand_public_toda55_quadruple(goal: object):
        return expand_cited_quadruple(goal, tuple(available))
    extra_providers = (expand_public_toda55_quadruple,) + tuple(extra_providers)
    from phase165_r12_r15_toda51 import expand_cited_toda51_zero
    from phase165_r12_r24_web_search_connection import expand_finite_cyclic_relation
    from phase165_r12_r20_eta_definition import expand_cited_eta_definition
    from phase165_r12_r21_eta_generator_chain import expand_cited_eta_generator
    from phase169_r10d2_general_family_definition.family_citation import (
        expand_cited_stable_family,
    )
    # Phase 176 R3R39: source-screened, six existing equality inferences.
    from phase176_r3r39_public_equality_transport.source import (
        build_public_right_hopf_transport_provider,
    )
    public_right_hopf_transport = build_public_right_hopf_transport_provider(
        tuple(available),
    )
    # Phase 176 R3R41: audited source-screened quadruple connection.
    from phase176_r3r41_public_quadruple_connection.source import (
        build_public_quadruple_connection_provider,
    )
    public_quadruple_connection = build_public_quadruple_connection_provider(
        tuple(available),
    )
    if not isinstance(prior_conclusions, tuple):
        raise TypeError("prior_conclusions must be a tuple")
    # Phase 176 R3R44: bind five open obligations to the existing isolated rule.
    from phase176_r3r44_public_subgroup_lift.provider import (
        build_public_subgroup_lift_provider,
    )
    public_subgroup_lift = build_public_subgroup_lift_provider(
        tuple(available), prior_conclusions,
        bridge=bridge, proof_target=proof_target,
    )

    # Phase 175 R4R5R3: reusable finite-cyclic summand order-to-zero rule.
    # All proof steps are resolved by the ordinary citation/DB-prior gate.
    from phase175_r4r5r3_public_order_zero.provider import (
        build_public_order_zero_provider,
    )
    extra_providers = (
        build_public_order_zero_provider(
            bridge=bridge, proof_target=proof_target,
            prior_conclusions=prior_conclusions,
        ),
    ) + tuple(extra_providers)

    from phase165_r57_r7_stable_expansion import (
        expand_registered_toda45_finite_cyclic_goal,
    )
    from phase165_r57_r8_eta_specialization import (
        expand_registered_eta_specialization,
    )

    from phase165_r57_r11_proof_order_gate import retain_ordered_root_expansions
    from phase165_r57_r19_delta_image_backward import expand_registered_delta_image_goal
    from phase165_r57_r20_general_specialization import expand_cited_general_specialization
    from phase165_r57_r26_generic_search_connection import (
        build_generic_backward_expansion_provider,
        merge_backward_expansions,
    )

    unified_registry, _unified_report = build_unified_backward_rule_registry()
    unified_rules = unified_registry.rules()
    generic_provider = build_generic_backward_expansion_provider(unified_rules)

    # R6-2 R4: cited source anchors bind otherwise unknown premise variables.
    from phase165_r6_2_r4_seeded_goals import generate_seeded_backward_goals
    seeded_rules = unified_rules
    seeded_steps = tuple(
        link.step for link in bridge.proof_links
        if link.step is not None
        and link.step.rule is ProofRule.GIVEN
        and bridge.registry.assertion(link.assertion_id).origin is AssertionOrigin.FIXED_STATEMENT
        and link.step.conclusion == bridge.registry.assertion(link.assertion_id).content
    )

    # R6-2 R3: use only cited GIVEN witnesses for verified inverse proposals.
    from phase165_r6_2_r2_verified_inverse import reverse_rules_from_witnesses
    witness_rules = unified_rules
    cited_witnesses = tuple(
        link.step for link in bridge.proof_links
        if link.step is not None
        and link.step.rule is ProofRule.GIVEN
        and bridge.registry.assertion(link.assertion_id).origin is AssertionOrigin.FIXED_STATEMENT
        and link.step.conclusion == bridge.registry.assertion(link.assertion_id).content
    )

    # R3R46R1: reuse admitted prior domains without the stable-family gate.
    # Append after the existing source-specific providers; no new rule.
    from phase176_r3r46r1_prior_group_availability.provider import build_prior_zero_image_provider
    extra_providers = tuple(extra_providers) + (
        build_prior_zero_image_provider(bridge=bridge, proof_target=proof_target),
    )

    # R3R48: finite cyclic Delta kernel from three open proof obligations.
    from phase176_r3r48_cited_finite_delta_kernel.provider import build_finite_delta_kernel_provider
    extra_providers = tuple(extra_providers) + (
        build_finite_delta_kernel_provider(bridge=bridge, proof_target=proof_target),
    )

    # Phase 177 R15: expose existing finite cyclic Delta injectivity and summand order.
    from phase177_r15_finite_cyclic_delta_injective_public.provider import build_public_finite_delta_injective_provider
    extra_providers = tuple(extra_providers) + (
        build_public_finite_delta_injective_provider(bridge=bridge, proof_target=proof_target),
    )

    # Phase 178 R5: expose the unchanged R4 Delta-E surjectivity rule.
    from phase178_r4_delta_surjective_zero_suspension_isolated.rule import (
        expand_delta_surjective_from_zero_suspension,
    )
    extra_providers = tuple(extra_providers) + (
        expand_delta_surjective_from_zero_suspension,
    )

    # Phase 178 R7: expose the unchanged R6 finite group cardinality rule.
    from phase178_r7_finite_group_cardinality_public.provider import (
        build_public_finite_cardinality_provider,
    )
    extra_providers = tuple(extra_providers) + (
        build_public_finite_cardinality_provider(bridge=bridge, proof_target=proof_target),
    )

    # Phase 178 R9: expose the unchanged R8 equal-cardinality injectivity rule.
    from phase178_r9_finite_group_surjective_injective_public.provider import (
        build_public_finite_surjective_injective_provider,
    )
    extra_providers = tuple(extra_providers) + (
        build_public_finite_surjective_injective_provider(bridge=bridge, proof_target=proof_target),
    )

    # Phase 177 R8: screened unsigned Prop 2.5 backward candidates.
    from phase177_r8_unsigned_delta_public.provider import (
        build_public_unsigned_delta_provider,
    )
    public_unsigned_delta = build_public_unsigned_delta_provider(bridge, prior_conclusions)
    # Phase 178 R15R2: use only the already screened (5.12) source claims.
    from phase178_r15_toda512_isolated.provider import build_cited_512_provider
    extra_providers = tuple(extra_providers) + (build_cited_512_provider(bridge),)
    # Phase 178 R17R1: expose the unchanged finite cyclic quotient rule.
    from phase178_r17r1_finite_cyclic_quotient_public.provider import build_public_finite_cyclic_quotient_provider
    extra_providers = tuple(extra_providers) + (
        build_public_finite_cyclic_quotient_provider(bridge=bridge, proof_target=proof_target),
    )
    # Phase 178 R19R1: reuse the independently tested finite cyclic transport provider.
    from phase178_r19_finite_cyclic_suspension_transport_isolated.provider import (
        build_finite_cyclic_suspension_transport_provider,
    )
    finite_cyclic_transport = build_finite_cyclic_suspension_transport_provider(
        bridge=bridge, proof_target=proof_target,
    )
    shared_provider_registry = build_shared_expansion_provider_registry(
        expand_generic_iso_goal=expand_generic_iso_goal,
        expand_generic_ehp_hopf_goal=expand_generic_ehp_hopf_goal,
        expand_delta_zero_from_suspension_iso=expand_delta_zero_from_suspension_iso,
        expand_diagonal_suspension=expand_diagonal_suspension,
        extra_providers=extra_providers,
    )

    context_provider_registry = build_context_expansion_provider_registry(
        available=tuple(available),
        prior_conclusions=prior_conclusions,
        expand_registered_toda45_finite_cyclic_goal=expand_registered_toda45_finite_cyclic_goal,
        expand_registered_eta_specialization=expand_registered_eta_specialization,
        expand_registered_delta_image_goal=expand_registered_delta_image_goal,
        expand_cited_general_specialization=expand_cited_general_specialization,
    )

    def expand(goal: object) -> tuple[GoalExpansion, ...]:
        # R10ET-R5: use the single, replayable Definition for every eligible
        # typed stable GeneratorImage, regardless of the generator's label.
        from phase169_r10eq_r1_universal_stable_definition.definition import (
            expand_defined_stable_element_image,
        )
        defined_options = expand_defined_stable_element_image(goal)
        if defined_options:
            return defined_options
        options = []
        options.extend(public_quadruple_connection(goal))
        from phase174_r3_r7_r30_prop27_public_provider_wiring.provider import (
            expand_public_cited_prop27_goal,
        )
        cited_prop27_options = expand_public_cited_prop27_goal(goal, bridge)
        if cited_prop27_options:
            return cited_prop27_options
        from phase174_r3_r7_r3_ehp_zero_rule.rule import (
            expand_ehp_zero_from_delta_surjectivity,
        )
        # Phase 175 R4R14R6: generic surjective-zero-image root branch.
        # All subgoals remain ordinary source-first proof obligations.
        from phase175_r4r14r6_surjective_zero_codomain.rule import (
            expand_surjective_zero_codomain,
        )
        options.extend(expand_surjective_zero_codomain(goal))
        options.extend(expand_ehp_zero_from_delta_surjectivity(goal))
        from phase166_r3q_hopf_image_relation import expand_hopf_image_relation
        options.extend(expand_hopf_image_relation(goal, tuple(available)))
        from phase171_r2h_prop22_cited_hopf.source import (
            expand_cited_prop22_right_formula,
        )
        options.extend(expand_cited_prop22_right_formula(goal, tuple(available)))
        # Phase 176 R3R31: general Hopf substitution with two open proof obligations.
        from phase176_r3r30_generic_hopf_substitution_isolated.source import (
            expand_generic_hopf_substitution,
        )
        options.extend(expand_generic_hopf_substitution(goal, tuple(available)))
        # Phase 176 R3R35: composite suspension equality; image stays an open goal.
        from phase176_r3r34_composite_suspension_isolated.source import (
            expand_composite_suspension_equality,
        )
        options.extend(expand_composite_suspension_equality(goal))
        # Phase 176 R3R37: source-screened composite-right Hopf candidates.
        from phase176_r3r36_composite_right_hopf_isolated.source import (
            expand_cited_composite_right_hopf,
        )
        options.extend(expand_cited_composite_right_hopf(goal, tuple(available)))
        # All six transport steps stay visible in the ordinary Proof Tree.
        options.extend(public_right_hopf_transport(goal))
        from phase171_r2i_eta_hopf_bridge.source import (
            expand_cited_eta_hopf_power,
        )
        options.extend(expand_cited_eta_hopf_power(goal, tuple(available)))
        from phase171_r2j_r2_cyclic_hopf_surjective.source import (
            expand_cited_cyclic_hopf_surjectivity,
        )
        options.extend(expand_cited_cyclic_hopf_surjectivity(
            goal, tuple(available), proof_target=proof_target,
            bridge=bridge,
        ))
        from phase171_r2j_r3_ehp_exactness.source import (
            expand_cited_ehp_surjectivity_consequences,
        )
        options.extend(expand_cited_ehp_surjectivity_consequences(goal))
        from phase174_r3_r3_injective_delta_zero.rule import expand_delta_zero_from_injection
        options.extend(expand_delta_zero_from_injection(goal))
        from phase174_r3_r5_finite_cyclic_extension.rule import (
            expand_finite_index_two_cyclic_structure, expand_toda48_index_two,
        )
        options.extend(expand_toda48_index_two(goal))
        options.extend(expand_finite_index_two_cyclic_structure(goal))
        from phase174_r3_r6_source_extension.source import expand_cited_toda55_double
        options.extend(expand_cited_toda55_double(goal, tuple(available)))
        options.extend(expand_finite_cyclic_relation(goal))
        from phase171_r2j_r4_r9_r7_public_cyclic_root.source import (
            expand_cited_double_cyclic_root,
        )
        options.extend(expand_cited_double_cyclic_root(goal, tuple(available)))
        from phase171_r2j_r4_r9_r8_public_cardinality.source import (
            expand_cited_ehp_middle_cardinality,
        )
        options.extend(expand_cited_ehp_middle_cardinality(goal, tuple(available)))
        from phase171_r2j_r4_r9_r9_public_cyclic_structure.source import (
            expand_cited_full_order_cyclic_structure,
        )
        options.extend(expand_cited_full_order_cyclic_structure(goal, tuple(available)))
        options.extend(public_subgroup_lift(goal))
        from phase171_r2j_r4_r7_nonzero_nu_order.source import (
            expand_public_order_four_from_nonzero_double,
        )
        options.extend(expand_public_order_four_from_nonzero_double(goal))
        from phase171_r2j_r4_r7_nonzero_nu_order.source import (
            expand_public_injected_generator_nonzero,
        )
        options.extend(expand_public_injected_generator_nonzero(goal, tuple(available)))
        from phase171_r2j_r4_r7_nonzero_nu_order.source import (
            expand_public_nonzero_double_from_cited_source,
        )
        options.extend(expand_public_nonzero_double_from_cited_source(goal, tuple(available)))
        from phase171_r2j_r4_r3_double_image_bridge.source import (
            expand_public_cited_double_image_equality,
        )
        options.extend(expand_public_cited_double_image_equality(goal, tuple(available)))
        from phase171_r2j_r4_r5_short_exact_sequence.source import expand_ehp_short_exact
        options.extend(expand_ehp_short_exact(goal))
        from phase171_r2j_r4_r9_r11_public_eta_symmetry.source import (
            expand_reverse_cited_eta_hopf_equalities,
        )
        directed = expand_reverse_cited_eta_hopf_equalities(goal, tuple(available))
        if directed:
            return directed
        from phase169_r3o_stable_composite_rule import (
            expand_cited_toda45_composite_transport,
        )
        options.extend(expand_cited_toda45_composite_transport(
            goal, tuple(available),
        ))
        from phase169_r5b_pi75_prior_transport.rule import (
            expand_prior_cited_toda45_composite_transport,
        )
        legacy_one_step_options = expand_prior_cited_toda45_composite_transport(
            goal, tuple(available), bridge, proof_target=proof_target,
        )
        options.extend(legacy_one_step_options)
        from phase169_r6a_pi86_two_step_transport.rule import (
            expand_prior_two_step_eta_square_transport,
        )
        legacy_two_step_options = expand_prior_two_step_eta_square_transport(
            goal, tuple(available), bridge, proof_target=proof_target,
        )
        options.extend(legacy_two_step_options)
        # R10E1: one typed entry for zero, cyclic, free and direct-sum groups.
        # Previously verified finite-cyclic derivations retain their R7 adapter.
        # Neither DB results nor candidate generators become GIVEN proof leaves.
        from homotopy_groups import TodaPrimaryGroupZeroStatement
        from phase169_r10e1_general_group_transport.transport import (
            expand_prior_general_group_transport,
        )
        if (not legacy_one_step_options and not legacy_two_step_options
                and ((isinstance(goal, Relation)
                      and isinstance(goal.lhs, TodaPrimaryGroup)
                      and type(goal.lhs.group_dimension) is int
                      and type(goal.lhs.sphere_dimension) is int)
                     or isinstance(goal, TodaPrimaryGroupZeroStatement))):
            options.extend(expand_prior_general_group_transport(
                goal, tuple(available), bridge, proof_target=proof_target,
            ))
        options.extend(expand_registered_ehp_terminal_goal(goal, tuple(available)))
        # R3I: earlier cited GIVEN sources are valid inference premises.
        # Retain the historical inference-only proposal independently.
        options.extend(expand_cited_ehp_terminal_goal(goal, tuple(available)))
        from phase168_r2_toda52_transport import expand_toda52_finite_cyclic_goal
        options.extend(expand_toda52_finite_cyclic_goal(goal, tuple(available)))
        options.extend(expand_cited_toda51_zero(goal, tuple(available)))
        options.extend(expand_cited_eta_definition(goal, tuple(available)))
        eta_generator_options = expand_cited_eta_generator(goal)
        options.extend(eta_generator_options)
        cited_stable_options = expand_cited_stable_family(
            goal, tuple(available),
        )
        options.extend(cited_stable_options)
        from phase174_r3_r7_r12_toda59_annihilator_source.rule import (
            expand_cited_annihilator_specialization,
        )
        options.extend(expand_cited_annihilator_specialization(goal, tuple(available)))
        composite_image_options = ()
        if not eta_generator_options:
            from phase169_r10e5_composite_generator_image.rule import (
                expand_composite_generator_image,
            )
            composite_image_options = expand_composite_generator_image(goal)
            options.extend(composite_image_options)
        from phase174_r3_r6_r2_prop44_lemma54.source import (
            expand_cited_preprop44_splitting,
        )
        legacy_splitting = expand_cited_preprop44_splitting(goal, tuple(available))
        options.extend(legacy_splitting)
        # Phase 179 R3: reuse the isolated, source-linked general splitting rule.
        # Preserve the legacy n=4 route and its Lemma 5.4 priority.
        if not legacy_splitting:
            from phase179_r2_hopf_splitting_injectivity_isolated.rule import (
                expand_splitting_injectivity,
            )
            options.extend(expand_splitting_injectivity(goal, bridge=bridge))
        from phase173_r4_r1_lemma54_source_bridge.source import (
            expand_cited_lemma54_hopf,
        )
        options.extend(expand_cited_lemma54_hopf(goal, tuple(available)))
        from phase169_r4b_prop44_injectivity.rule import expand_cited_prop44_injectivity
        conditional_prop44 = expand_cited_prop44_injectivity(goal, tuple(available))
        if conditional_prop44:
            return conditional_prop44
        from phase169_r4c_pi64_suspension_iso.rule import expand_pi64_suspension_isomorphism
        options.extend(expand_pi64_suspension_isomorphism(goal))
        from phase166_r3ac_stable_notation import expand_stable_eta_notation
        options.extend(expand_stable_eta_notation(goal, tuple(available)))
        from phase166_r3v_generator_transport import expand_generator_transport_normalization
        options.extend(expand_generator_transport_normalization(goal, tuple(available)))
        if (isinstance(goal, Relation)
                and goal.relation_type is RelationType.EQUALITY
                and isinstance(goal.rhs, FreeCyclicGroup)
                and isinstance(goal.lhs, TodaPrimaryGroup)):
            for image in available:
                if not isinstance(image, GeneratorImage):
                    continue
                if (getattr(image.map, "source_group", None) != goal.lhs
                        or image.source_generator != goal.rhs.generator):
                    continue
                options.append(GoalExpansion(
                    reverse_free_cyclic_transport_rule(),
                    (MapIsomorphism(image.map),
                     Relation(image.map.target_group,
                              FreeCyclicGroup(image.target_generator)),
                     image),
                ))
        for provider in context_provider_registry.providers():
            new = provider(goal)
            if not isinstance(new, tuple) or not all(isinstance(x, GoalExpansion) for x in new):
                raise TypeError("expansion provider contract violated")
            options.extend(new)
        for provider in shared_provider_registry.providers():
            new = provider(goal)
            if not isinstance(new, tuple) or not all(isinstance(x, GoalExpansion) for x in new):
                raise TypeError("expansion provider contract violated")
            options.extend(new)
        # R2 returns candidate Goals only; the recursive search still verifies ProofSteps.
        # Exhaustion is not equivalent to proof; preserve the older search proposals.
        try:
            witness_options = reverse_rules_from_witnesses(
                goal, witness_rules, cited_witnesses, max_combinations=2048,
            )
        except ValueError as exc:
            if str(exc) != "generic witness inverse search budget exceeded":
                raise
            witness_options = ()
        merged = merge_backward_expansions(
            merge_backward_expansions(tuple(options), generic_provider(goal)),
            witness_options,
        )
        try:
            seeded_options = generate_seeded_backward_goals(
                goal, seeded_rules, seeded_steps, max_candidates=2048,
            )
        except ValueError as exc:
            if str(exc) != "seeded backward search budget exceeded":
                raise
            seeded_options = ()
        merged = merge_backward_expansions(merged, seeded_options)
        # Phase 177 R6: append general suspension equality proposals.
        from phase177_r6_general_suspension_public.provider import (
            expand_public_suspension_equality,
        )
        merged = merge_backward_expansions(merged, expand_public_suspension_equality(
            goal, tuple(available) + prior_conclusions,
        ))
        # Phase 177 R7R1: existing typed left-composition congruence.
        from phase177_r7r1_left_composition_public.provider import (
            expand_public_left_composition,
        )
        merged = merge_backward_expansions(merged, expand_public_left_composition(goal))
        merged = merge_backward_expansions(merged, public_unsigned_delta(goal))
        # Phase 177 R11: existing typed composition associativity equality.
        from phase177_r10_composition_associativity_isolated.rule import (
            expand_composition_associativity_equality,
        )
        merged = merge_backward_expansions(merged, expand_composition_associativity_equality(goal))
        # Phase 177 R12: typed RHS reassociation via existing transitivity.
        from phase177_r12_reassociation_transitivity_public.provider import (
            expand_public_reassociation_transitivity,
        )
        merged = merge_backward_expansions(merged, expand_public_reassociation_transitivity(goal))
        # Phase 178 R17R2: prefer already screened direct citation readings.
        from phase178_r15_toda512_isolated.provider import RULE_NAME as cited_512_rule_name
        preferred = tuple(o for o in merged if o.rule.name == cited_512_rule_name)
        if preferred:
            merged = preferred + tuple(o for o in merged if o.rule.name != cited_512_rule_name)
        # Append only new obligations; preserve all existing candidate priorities.
        for option in finite_cyclic_transport(goal):
            if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals
                       for old in merged):
                merged += (option,)
        # Phase 178 R20R1: append the verified typed suspension isomorphism bridge.
        from phase178_r20_suspension_isomorphism_bridge_isolated.rule import (
            expand_suspension_isomorphism_bridge,
        )
        for option in expand_suspension_isomorphism_bridge(goal):
            if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals
                       for old in merged):
                merged += (option,)
        # Phase 178 R21R1: append the verified cyclic generator zero-image provider.
        from phase178_r21_finite_cyclic_generator_zero_image_isolated.rule import (
            build_finite_cyclic_delta_zero_provider, valid_delta_zero_goal,
        )
        if valid_delta_zero_goal(goal):
            from phase169_r10e4_ordered_db_prior.db_prior import group_coordinates
            if group_coordinates(proof_target) is not None:
                delta_zero_provider = build_finite_cyclic_delta_zero_provider(
                    bridge=bridge, proof_target=proof_target,
                )
                for option in delta_zero_provider(goal):
                    if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals
                               for old in merged):
                        merged += (option,)
        # Phase 179 R6: append the verified earlier-zero-domain image rule.
        # Retain every existing candidate and its relative priority.
        from phase179_r5_zero_domain_image_isolated.rule import (
            expand_zero_domain_image,
        )
        for option in expand_zero_domain_image(
            goal, proof_target=proof_target, bridge=bridge,
        ):
            if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals
                       for old in merged):
                merged += (option,)
        # Phase 179 R9: reuse the isolated signed-multiple kernel inference.
        # Existing proposals keep their relative order; all premises stay open.
        from phase179_r9_signed_multiple_kernel_public.provider import (
            expand_public_signed_multiple_kernel,
        )
        for option in expand_public_signed_multiple_kernel(
            goal, proof_target=proof_target, bridge=bridge,
        ):
            if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals
                       for old in merged):
                merged += (option,)
        # Phase 179 R15: reuse R14 with the already screened source context.
        # All three premises remain ordinary subgoals; keep existing priority.
        from phase179_r14_cited_short_exact_cardinality_isolated.rule import (
            expand_cited_short_exact_cardinality,
        )
        for option in expand_cited_short_exact_cardinality(
            goal, bridge=bridge, proof_target=proof_target,
        ):
            if not any(old.rule.name == option.rule.name and old.subgoals == option.subgoals
                       for old in merged):
                merged += (option,)
        return retain_ordered_root_expansions(proof_target, goal, merged)
    # Phase 179 R17: prefer the source-linked R16 chain, preserving old candidates.
    from phase179_r17_cited_short_exact_nonzero_public.provider import (
        build_public_cited_nonzero_provider,
    )
    previous = build_public_cited_nonzero_provider(
        expand, bridge=bridge, proof_target=proof_target,
    )
    # Phase 179 R24: append verified full-order obligations; preserve old priority.
    from phase179_r24_finite_cyclic_full_order_public.provider import (
        build_public_full_order_provider,
    )
    previous = build_public_full_order_provider(
        previous, bridge=bridge, proof_target=proof_target,
    )
    # Phase 179 R28: append the reviewed R27 direct-sum obligations.
    from phase179_r28_cited_direct_sum_public.provider import (
        build_public_direct_sum_provider,
    )
    return build_public_direct_sum_provider(
        previous, bridge=bridge, proof_target=proof_target,
    )


def search_shared_group_goal(*, n: int, k: int, group_structure: object,
                              bridge: RegistryBridgeResult | None = None,
                              expansion_provider=None,
                              citing_assertion_id: str | None = None,
                              verified_assertion_ids: tuple[str, ...] = (), completed_internal_proofs: tuple = (), proof_use_order=None,
                              ordered_completed_proofs: tuple = (), target_order: int | None = None,
                              proof_order_catalog=None, recursive_proof_order_catalog=None, context_sink=None,
                              return_common: bool = False):
    """Run canonical search under a screened Reference context.

    Older calls retain their signature. R15 ordering is applied to sources
    outside the explicitly adopted-Tex policy; no IDs are auto-verified.
    """
    from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
    from phase165_r57_r12_ordered_proofs import validate_prior_internal_proofs

    if type(return_common) is not bool:
        raise TypeError("return_common must be a bool")
    result_options = {"return_common": True} if return_common else {}
    goal = Relation(TodaPrimaryGroup(n + k, n), group_structure)
    if proof_order_catalog is not None and recursive_proof_order_catalog is None:
        from phase165_r57_r13_proof_order_catalog import ProofOrderCatalog
        if not isinstance(proof_order_catalog, ProofOrderCatalog):
            raise TypeError("proof_order_catalog must be ProofOrderCatalog")
        if ordered_completed_proofs or completed_internal_proofs or target_order is not None:
            raise ValueError("catalog proof order cannot mix with caller-supplied proofs")
        if any(record.completed is not None for record in proof_order_catalog._records):
            raise ValueError("on-demand mode forbids registered completed proofs")
        recursive_proof_order_catalog = proof_order_catalog
        proof_order_catalog = None
    if recursive_proof_order_catalog is not None:
        from phase165_r57_r14_recursive_search import search_recursively_in_proof_order
        if (proof_order_catalog is not None or ordered_completed_proofs
                or completed_internal_proofs or target_order is not None):
            raise ValueError("recursive proof order cannot mix with saved or caller-supplied proofs")

        def search_one(statement, earlier, order):
            if (not isinstance(statement, Relation)
                    or not isinstance(statement.lhs, TodaPrimaryGroup)
                    or statement.relation_type is not RelationType.EQUALITY):
                raise TypeError("recursive catalog targets must be typed group relations")
            target = statement.lhs
            if (not isinstance(target.group_dimension, int)
                    or not isinstance(target.sphere_dimension, int)
                    or target.sphere_dimension < 2
                    or target.group_dimension < target.sphere_dimension):
                raise ValueError("recursive target must have concrete dimensions")
            return search_shared_group_goal(
                n=target.sphere_dimension,
                k=target.group_dimension - target.sphere_dimension,
                group_structure=statement.rhs,
                bridge=bridge,
                expansion_provider=expansion_provider,
                citing_assertion_id=citing_assertion_id,
                verified_assertion_ids=verified_assertion_ids,
                completed_internal_proofs=(),
                proof_use_order=proof_use_order,
                ordered_completed_proofs=earlier,
                target_order=order,
                context_sink=context_sink if statement == goal else None,
                **result_options,
            )

        return search_recursively_in_proof_order(
            recursive_proof_order_catalog, goal, search_one, **result_options,
        )
    if proof_order_catalog is not None:
        from phase165_r57_r13_proof_order_catalog import ProofOrderCatalog
        if not isinstance(proof_order_catalog, ProofOrderCatalog):
            raise TypeError("proof_order_catalog must be ProofOrderCatalog")
        if ordered_completed_proofs or completed_internal_proofs or target_order is not None:
            raise ValueError("catalog proof order cannot be mixed with caller order")
        prior, target_order = proof_order_catalog.select_prior(goal)
    else:
        prior = validate_prior_internal_proofs(
            ordered_completed_proofs, target_order, completed_internal_proofs
        )
    if bridge is None:
        bridge = build_shared_typed_bridge()
    if n == 4 and k == 3 and expansion_provider is None:
        from phase173_r4_r1_public_connection.route import (
            prepare_pi74_public_connection,
        )
        pi74_connection = prepare_pi74_public_connection(
            bridge=bridge, goal=goal, citing_assertion_id=citing_assertion_id,
            prior_conclusions=tuple(item.root.conclusion for item in prior),
        )
        if pi74_connection is not None:
            bridge, citing_assertion_id, expansion_provider = pi74_connection
    # R3R9: cite the explicit nu-prime consequence of Lemma 5.7.
    if n == 3 and k == 4 and expansion_provider is None:
        from phase175_r3r9_lemma57_explicit_public.route import (
            prepare_pi73_public_connection,
        )
        pi73_connection = prepare_pi73_public_connection(
            bridge=bridge, goal=goal, citing_assertion_id=citing_assertion_id,
            prior_conclusions=tuple(item.root.conclusion for item in prior),
        )
        if pi73_connection is not None:
            bridge, citing_assertion_id, expansion_provider = pi73_connection
    if citing_assertion_id is not None and expansion_provider is None:
        from phase174_r3_r6_r2_prop44_lemma54.source import (
            attach_earlier_verified_lemma54,
        )
        bridge = attach_earlier_verified_lemma54(bridge, citing_assertion_id)
    assertions = tuple(bridge.registry._assertions.values())
    if not assertions:
        raise ValueError("shared typed registry is empty")
    context_id = citing_assertion_id or assertions[0].assertion_id
    if citing_assertion_id is None:
        from phase169_r10e2_unpositioned_citation.source_first import (
            screen_independent_sources_for_derived_goal,
        )
        proof_context = screen_independent_sources_for_derived_goal(
            bridge, goal=goal,
        )
    else:
        proof_context = screen_shared_proof_context(
            bridge, goal=goal, citing_assertion_id=context_id,
            verified_assertion_ids=verified_assertion_ids,
            explicit_publication_target=True,
        )
    from phase165_r12_r11_prop42_unified import prefer_universal_prop42_derivation
    proof_context = prefer_universal_prop42_derivation(proof_context)
    # Phase 173 R4-R8: reuse only the three isolated, source-verified Toda (5.6) roots.
    if n == 4 and k in (4, 5, 6) and expansion_provider is None and citing_assertion_id is None:
        from phase173_r4_r8_public_connection.route import (
            prepare_pi4_higher_public_connection,
        )
        pi4_higher_connection = prepare_pi4_higher_public_connection(
            bridge=bridge, goal=goal,
            prior_conclusions=tuple(item.root.conclusion for item in prior),
        )
        if pi4_higher_connection is not None:
            proof_context, expansion_provider = pi4_higher_connection
    if context_sink is not None:
        context_sink(proof_context)
    if expansion_provider is None:
        expansion_provider = shared_expansion_provider(
            proof_context, proof_target=goal,
            prior_conclusions=tuple(item.root.conclusion for item in prior),
        )
        # Every ordinary (nonzero) group search needs the same cited R53
        # source-bound kernel candidate already used by the zero-group route.
        # This is a candidate ordering wrapper, not a new premise or GIVEN.
        from phase174_r3_r7_r53_public_source_bound_kernel.provider import (
            build_public_source_bound_kernel_provider,
        )
        expansion_provider = build_public_source_bound_kernel_provider(
            expansion_provider, proof_context,
        )
    return search_registered_partial_proof(
        n=n, k=k, goal=goal, bridge=proof_context,
        citing_assertion_id=context_id,
        expansion_provider=expansion_provider,
        lookup_mode="typed_reference_publication" if citing_assertion_id is not None else "typed_reference",
        structure_status=GroupStructureStatus.UNKNOWN,
        completed_internal_proofs=prior,
        **result_options,
    )
