"""Phase 166 R3-P: preserve reviewed positions on canonical and component facts."""

from phase180_publication_order_domain import TODA_ADOPTED_ORDER_DOMAIN, bind_publication_position
from dataclasses import replace

from phase163_r4_registry_bridge import RegistryBridgeResult
from unified_statement_registry import UnifiedStatementRegistry

SUSPENSION_REF = "shared:1:adopted:ref:3"
ETA_REF = "shared:7:adopted:reference:toda5:eta_family_definition"
ETA_ASSERTION = "shared:7:adopted:assertion:toda5:eta_family_definition"
PROP51_REF = "shared:2:adopted:toda:adopted:prop5.1:finite_dimensional"
PROP51_POSITION_MAP = {
    "eta2_hopf_relation": 100,
    "pi3_2_group_relation": 200,
    "delta_iota5_relation": 400,
    "pi4_3": 500,
    "higher_eta_group_relation": 600,
}


def place_r3p_reference_positions(bridge: RegistryBridgeResult) -> RegistryBridgeResult:
    """Keep cited component positions identical to reviewed independent claims.

    A child gets a position only when an independently registered canonical
    assertion at that position has identical typed mathematical content.
    A composite parent has no single position and is not repositioned.
    """
    if not isinstance(bridge, RegistryBridgeResult):
        raise TypeError("bridge must be RegistryBridgeResult")
    for ref_id, expected in ((SUSPENSION_REF, "Foundational: suspension identity"),
                             (ETA_REF, "Chapter V, i)"),
                             (PROP51_REF, "Proposition 5.1")):
        ref = bridge.registry.reference(ref_id)
        if expected not in ref.locator:
            raise ValueError(f"unexpected R3-P source: {ref_id}")
    if bridge.registry.reference(PROP51_REF).publication_position != 7800:
        raise ValueError("Proposition 5.1 must already be at publication_position=7800")
    reference_updates = {SUSPENSION_REF: 7701, ETA_REF: 7800}
    order_domain = bridge.registry.reference(PROP51_REF).publication_order_domain
    if order_domain != TODA_ADOPTED_ORDER_DOMAIN:
        order_domain = None
    assertion_updates = {ETA_ASSERTION: 300}
    for key, position in PROP51_POSITION_MAP.items():
        assertion_id = "shared:2:toda:adopted:prop5.1:" + key
        assertion = bridge.registry.assertion(assertion_id)
        prior = 100 if key == "eta2_hopf_relation" else (
            200 if key == "pi3_2_group_relation" else (
                300 if key == "delta_iota5_relation" else (
                    400 if key == "pi4_3" else 500)))
        if assertion.component_position not in (prior, position):
            raise ValueError(f"unexpected existing component position: {assertion_id}")
        assertion_updates[assertion_id] = position
    eta = bridge.registry.assertion(ETA_ASSERTION)
    if eta.reference_id != ETA_REF or eta.component_position not in (None, 300):
        raise ValueError("eta-family statement identity or order changed")

    parent_id = "shared:2:toda:adopted:prop5.1:finite_dimensional"
    parent = bridge.registry.assertion(parent_id)
    if parent.reference_id != PROP51_REF or parent.component_position is not None:
        raise ValueError("Proposition 5.1 composite parent must be unpositioned")
    for key, position in PROP51_POSITION_MAP.items():
        child_id = parent_id + ":component:" + key
        child = bridge.registry._assertions.get(child_id)
        if child is None:
            if key == "pi4_3":
                continue  # Not one of the four fields in the cited composite.
            raise ValueError(f"missing cited component: {child_id}")
        canonical = bridge.registry.assertion("shared:2:toda:adopted:prop5.1:" + key)
        if (child.reference_id != PROP51_REF
                or child.dependencies != (parent_id,)
                or type(child.content) is not type(canonical.content)
                or child.content != canonical.content):
            raise ValueError(f"component does not match canonical position: {child_id}")
        if child.component_position not in (None, position):
            raise ValueError(f"conflicting component position: {child_id}")
        assertion_updates[child_id] = position

    # One cited Hopf-image source; use the established Proposition 5.1 position.
    from phase165_r14_r33_final_group import hopf_eta2_image_step
    image_id = "shared:1:adopted:assertion:5"
    image = bridge.registry.assertion(image_id)
    hopf_id = "shared:2:toda:adopted:prop5.1:eta2_hopf_relation"
    hopf = bridge.registry.assertion(hopf_id)
    if bridge.registry.reference(image.reference_id).locator != "Proposition 5.1":
        raise ValueError("unexpected Hopf image literature locator")
    if image.content != hopf_eta2_image_step().conclusion:
        raise ValueError("Hopf image content mismatch")
    if hopf.component_position not in (100,):
        raise ValueError("Hopf source position mismatch")
    if image.component_position not in (None, 100):
        raise ValueError("conflicting Hopf image position")
    assertion_updates[image_id] = 100
    result = UnifiedStatementRegistry()
    for reference in bridge.registry._references.values():
        position = reference_updates.get(reference.reference_id)
        result.add_reference(bind_publication_position(reference, position, order_domain) if position is not None else reference)
    for assertion in bridge.registry._assertions.values():
        position = assertion_updates.get(assertion.assertion_id)
        result.add_assertion(replace(assertion, component_position=position) if position is not None else assertion)
    return RegistryBridgeResult(result, bridge.records, bridge.proof_links)
