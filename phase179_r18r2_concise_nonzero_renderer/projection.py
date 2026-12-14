"""Condense only a replayed, adjacent cited nonzero/order chain in Narrative."""
from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_3_proof_narrative_model import root_ancestor_step_indices
from phase168_r3_27_typed_statement_projection import map_property_sentence
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    INJECTION_RULE, IMAGE_RULE, DOUBLE_RULE,
)
from phase179_r18_common_finite_order_renderer.projection import (
    ORDER_RULE, finite_statement_latex, finite_statement_sentence,
    replayable_inference,
)
from proof import ProofRule


def project_concise_nonzero_chain(lines, model):
    """Historical exact-line API; production requires retained emission owners."""
    from phase179_r18_common_finite_order_renderer.projection import _project_finite_order_chains

    return _project_finite_order_chains(lines, model, kind='nonzero')
