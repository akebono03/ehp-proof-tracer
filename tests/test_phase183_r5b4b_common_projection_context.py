"""Common equality context keeps preambles intact and rejects unknown rows."""
import pytest

from phase176_r3r55_equality_display_isolated import projection as zero
from phase178_r17r3_common_renderer.projection import group_emission_owners
from tests.test_phase183_r5b2_zero_equality_chains import example


def with_preamble(monkeypatch):
    import phase168_r3_26_exactness_projection as exactness_module
    import phase168_r3_27_typed_statement_projection as typed_module
    # Only this synthetic fixture uses stubbed notation/exactness. The live
    # audit exercises the 33 verified group models and all 14 exactness prefixes.
    monkeypatch.setattr(exactness_module, 'project_exactness_chains', lambda model: ())
    monkeypatch.setattr(typed_module, 'group_tex', lambda target: 'G')
    lines, model, owners = example(monkeypatch, prior=True, single=True)
    position = lines.index('証明') + 2
    lines[position:position] = ['$G$の群構造を決定する.', '']
    owners = {i: (p+2 if p >= position else p, text) for i, (p, text) in owners.items()}
    return lines, model, owners, position


def test_verified_prefix_is_preserved_by_owned_merge(monkeypatch):
    lines, model, owners, position = with_preamble(monkeypatch)
    ctx = zero.build_owned_equality_projection_context(lines, model, owners)
    assert ctx is not None and ctx.preamble_positions == {position}
    assert ctx.root_reps == {model.root_index} and ctx.root_reps <= ctx.blocked
    before = (list(lines), dict(owners), model.steps, model.citations)
    output, mapped = zero.project_owned_zero_transfer_chains(lines, model, owners)
    assert output[:position+2] == lines[:position+2]
    assert len(output) == len(lines)-2 and set(mapped) == set(owners)
    assert group_emission_owners(mapped, output)[owners[2][0]][1] == (2,3)
    assert (lines, owners, model.steps, model.citations) == before


@pytest.mark.parametrize('failure', ['prefix', 'interior', 'trailing', 'stale_owner', 'missing_root', 'partial'])
def test_common_context_rejects_unknown_or_invalid_coverage(monkeypatch, failure):
    from dataclasses import replace
    from phase165_r52_partial_proof import ProofSearchStatus
    lines, model, owners, position = with_preamble(monkeypatch)
    if failure == 'prefix':
        lines[position] = 'unverified preamble'
    elif failure == 'interior':
        lines[owners[2][0]+1] = 'unowned interior'
    elif failure == 'trailing':
        lines.append('unowned trailing')
    elif failure == 'stale_owner':
        owners[2] = (owners[2][0], 'wrong')
    elif failure == 'missing_root':
        p, _ = owners.pop(model.root_index)
        lines[p] = ''
    else:
        model = replace(model, status=ProofSearchStatus.PARTIAL)
    assert zero.build_owned_equality_projection_context(lines, model, owners) is None
    for function in (zero.project_owned_zero_transfer_chains, zero.extend_owned_zero_transfer_chains,
                     zero.project_owned_root_equality_chains):
        result, mapping = function(lines, model, owners)
        assert result is lines and mapping is owners


def test_all_owned_projections_share_the_context_gate(monkeypatch):
    lines, model, owners = example(monkeypatch)
    calls = []
    def reject(a, b, c, *, protected):
        calls.append((a, b, c, protected))
        return None
    monkeypatch.setattr(zero, 'build_owned_equality_projection_context', reject)
    for function in (zero.project_owned_zero_transfer_chains, zero.extend_owned_zero_transfer_chains,
                     zero.project_owned_root_equality_chains):
        assert function(lines, model, owners, protected=(2,)) == (lines, owners)
    assert calls == [(lines, model, owners, (2,))] * 3
