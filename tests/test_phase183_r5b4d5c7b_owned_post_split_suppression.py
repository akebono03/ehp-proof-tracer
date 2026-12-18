"""The post-split ownership contract, independently of production graph search."""
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from phase178_r17r3_common_renderer.projection import MergedEmissionOwner
from phase183_r5b4d5_post_split_suppression import (
    CARDINALITY_REASON, CYCLIC_REASON, PostSplitSuppressionPlan,
    apply_owned_post_split_suppression, project_owned_post_split_suppressions,
)


def example():
    steps = [SimpleNamespace(premises=()) for _ in range(5)]
    steps[1].premises = (steps[0],)
    steps[4].premises = (steps[1], steps[2], steps[3])
    model = SimpleNamespace(steps=steps, root_index=4, root_indices=(4,),
                            hypothesis_indices=(), step_citation_numbers=((),)*5,
                            citations=())
    lines = ["証明", "", "presentation", "", "cardinality", "", "merged", "", "root", "", "□"]
    merged = MergedEmissionOwner(6, lines[6], (2, 3))
    owners = {0: (2, lines[2]), 1: (4, lines[4]), 2: merged, 3: merged, 4: (8, lines[8])}
    plan = PostSplitSuppressionPlan(1, 0, 4, 2, CARDINALITY_REASON)
    return lines, model, owners, plan


def test_exact_removal_retains_other_row_occurrences_and_merged_owner():
    lines, model, owners, plan = example()
    before, saved = list(lines), dict(owners)
    rows, updated, records = apply_owned_post_split_suppression(lines, model, owners, (plan,))
    assert all(a is b for a, b in zip(rows, before[:4]+before[6:]))
    assert len(rows) == len(lines)-2
    assert updated == {0: (2, "presentation"), 2: MergedEmissionOwner(4, "merged", (2, 3)),
                       3: MergedEmissionOwner(4, "merged", (2, 3)), 4: (6, "root")}
    assert records[0].plan == plan and records[0].retained_output_position == 2
    assert lines == before and owners == saved


@pytest.mark.parametrize("invalid", ["wrong_occurrence", "wrong_premise", "missing_owner",
                                      "protected", "cited", "duplicate", "merged", "out_of_range"])
def test_invalid_plan_is_atomic(invalid):
    lines, model, owners, plan = example()
    plans = (plan,)
    if invalid == "wrong_occurrence":
        lines[6] = lines[4]
        merged = MergedEmissionOwner(6, lines[6], (2, 3))
        owners[2] = owners[3] = merged
        plans = (plan._replace(input_position=6),)
    elif invalid == "wrong_premise":
        model.steps[1].premises = (model.steps[2],)
    elif invalid == "missing_owner":
        del owners[0]
    elif invalid == "protected":
        model.hypothesis_indices = (1,)
    elif invalid == "cited":
        model.step_citation_numbers = ((), (1,), (), (), ())
    elif invalid == "duplicate":
        plans = (plan, plan)
    elif invalid == "merged":
        merged = MergedEmissionOwner(4, lines[4], (1, 2))
        owners[1] = owners[2] = merged
        owners[3] = (6, lines[6])
    elif invalid == "out_of_range":
        owners[99] = owners.pop(4)
        owners[4] = (8, lines[8])
    before, saved = list(lines), dict(owners)
    assert apply_owned_post_split_suppression(lines, model, owners, plans) is None
    assert lines == before and owners == saved


def test_cyclic_plan_requires_exact_direct_root_edge():
    lines, model, owners, _ = example()
    model.steps[4].premises = (model.steps[1],)
    plan = PostSplitSuppressionPlan(1, 4, 4, 8, CYCLIC_REASON)
    rows, updated, records = apply_owned_post_split_suppression(lines, model, owners, (plan,))
    assert updated[4] == (6, "root") and records[0].retained_output_position == 6
    model.steps[4].premises = (model.steps[0],)
    assert apply_owned_post_split_suppression(lines, model, owners, (plan,)) is None


def test_second_stage_failure_does_not_publish_partial_deletion():
    from phase179_r18_common_finite_order_renderer import projection as finite
    from phase171_r20r12_verified_cyclic_narrative import projection as cyclic

    lines, model, owners, plan = example()
    saved = dict(owners)
    first = apply_owned_post_split_suppression(lines, model, owners, (plan,))
    with patch.object(finite, "project_owned_redundant_group_order_lines", return_value=first), \
         patch.object(cyclic, "project_owned_redundant_cyclic_conclusion", return_value=None) as second:
        assert project_owned_post_split_suppressions(lines, model, owners) is None
    second.assert_called_once_with(first[0], model, first[1])
    assert owners == saved and lines[4] == "cardinality"


@pytest.mark.parametrize("route,expected", [
    ("/?n=3&k=3", (25, 27, 58)), ("/?n=3&k=6", (1, 3)),
    ("/?n=3&k=7", (1, 3)), ("/?n=2&k=1", ()),
    ("/?n=3&k=5", None), ("/statements?chapter=5&statement=lemma-5-2", None),
])
def test_public_connection_preserves_legacy_output_and_exact_keys(route, expected):
    from web_app import create_app
    import phase183_r5b4d5_post_split_suppression as common
    from phase179_r18_common_finite_order_renderer import projection as finite
    from phase171_r20r12_verified_cyclic_narrative import projection as cyclic

    real = common.project_owned_post_split_suppressions
    received = []

    def observe(lines, model, owners):
        saved, original = dict(owners), tuple(lines)
        result = real(lines, model, owners)
        assert result is not None
        rows, updated, ledger = result
        legacy = cyclic.project_redundant_cyclic_conclusion(
            finite.project_redundant_group_order_lines(lines, model), model)
        assert rows == legacy and owners == saved and tuple(lines) == original
        keys = tuple(r.plan.suppressed_index for r in ledger)
        assert set(updated) | set(keys) == set(owners)
        assert not set(updated) & set(keys)
        assert model.root_index in updated
        received.append(keys)
        return result

    app = create_app()
    app.config.update(TESTING=True)
    with patch.object(common, "project_owned_post_split_suppressions", observe):
        response = app.test_client().get(route)
    assert response.status_code == 200
    assert received == ([] if expected is None else [expected])
