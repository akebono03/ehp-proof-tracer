"""Project the actual cited full-order chain into three narrative sentences."""
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from phase168_r3_27_typed_statement_projection import map_property_sentence
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    INJECTION_RULE, injection_from_sequence,
)
from phase179_r18_common_finite_order_renderer.projection import (
    finite_statement_latex, finite_statement_sentence,
    replayable_inference,
)
from phase179_r20_finite_cyclic_image_order_isolated.rule import (
    RULE_NAME as IMAGE_RULE, finite_cyclic_image_order,
)
from phase179_r21_element_order_transfer_isolated.rule import (
    RULE_NAME as DOUBLE_RULE, element_order_transfer,
)
from phase179_r22_double_element_order_isolated.rule import (
    RULE_NAME as ORDER_RULE, full_order_from_double,
)
from proof import ProofRule, Relation, RelationType
from web_group_proof_common import _group_proof_statement_latex


def project_concise_full_order_chain(lines, model):
    """Historical exact-line API; production requires retained emission owners."""
    from phase179_r18_common_finite_order_renderer.projection import _project_finite_order_chains

    return _project_finite_order_chains(lines, model, kind='full_order')
