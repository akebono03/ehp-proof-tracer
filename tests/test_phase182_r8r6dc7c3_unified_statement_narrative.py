"""Both completed proof presentations reach the same bound-sentence call site."""
import sys

from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
import phase169_r3k_narrative_projection as projection
from web_group_proof import build_standard_web_group_proof_view
from web_statement_proof import LEMMA52, build_standard_web_statement_proof_view


def test_complete_group_and_statement_use_same_bound_projection_site(monkeypatch):
    real = projection.project_bound_step_sentence
    calls = []

    def record(step, latex, *, typed_arrow=False):
        caller = sys._getframe(1)
        if caller.f_code is render_model_backed_narrative_markdown.__code__:
            calls.append((caller.f_lineno, typed_arrow))
        return real(step, latex, typed_arrow=typed_arrow)

    monkeypatch.setattr(projection, 'project_bound_step_sentence', record)
    group = build_standard_web_group_proof_view(n=3, k=3)
    assert group.key == 'generic-complete-proof' and group.rendered_lines
    assert calls and all(not mode for _, mode in calls)
    group_sites = {site for site, _ in calls}
    calls.clear()
    statement = build_standard_web_statement_proof_view(LEMMA52)
    assert len(statement.trace) == 95 and statement.rendered_lines
    assert calls and all(mode for _, mode in calls)
    assert len(group_sites) == 1
    assert {site for site, _ in calls} == group_sites
