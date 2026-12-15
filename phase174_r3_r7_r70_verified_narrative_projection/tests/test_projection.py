"""Minimal fail-closed generic narrative contracts and source patch tests."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import pytest

from phase174_r3_r7_r70_verified_narrative_projection.install import (
    BEFORE, AFTER, REVIEWED_BLOB, TARGET, git_blob_sha, replace_formatter,
    source_guard,
)
from phase174_r3_r7_r70_verified_narrative_projection.projection import (
    _body_index, _step_index, project_verified_general_narrative,
)


def test_patch_updates_only_entire_formatter_and_is_idempotent(tmp_path: Path) -> None:
    import subprocess
    from phase174_r3_r7_r70_verified_narrative_projection.install import (
        REVIEWED_DEPENDENCIES, accepts_sha,
    )

    root = Path(__file__).resolve().parents[2]
    revision = "51636d12c259b20fe4135eb3c1d8f61e0f56cfeb"
    historical_target = "77c7345f8d4c0c0c40c1059fad13de0e85e9910e"
    for relative, expected in {**REVIEWED_DEPENDENCIES, TARGET: historical_target}.items():
        raw = subprocess.check_output(
            ["git", "-C", str(root), "show", f"{revision}:{relative}"]
        )
        assert git_blob_sha(raw) == expected, relative
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    assert set(source_guard(tmp_path)) == set(REVIEWED_DEPENDENCIES)
    raw = (tmp_path / TARGET).read_bytes()
    state, rewritten = replace_formatter(raw)
    assert state == "ALREADY_APPLIED"
    assert rewritten == raw
    normalized = rewritten.replace(b"\r\n", b"\n")
    assert BEFORE.encode() not in normalized
    assert normalized.count(AFTER.encode()) == 1
    eol = b"\r\n" if b"\r\n" in raw else b"\n"
    before = raw.replace(
        AFTER.encode().replace(b"\n", eol),
        BEFORE.encode().replace(b"\n", eol), 1,
    )
    assert accepts_sha(before, REVIEWED_BLOB)
    assert replace_formatter(before) == ("PATCH_REQUIRED", raw)
    assert replace_formatter(raw) == ("ALREADY_APPLIED", raw)
    with pytest.raises(RuntimeError, match="R70_POST_PATCH_SOURCE_MISMATCH"):
        replace_formatter(raw + eol + b"# unknown edit" + eol)
    dependency = next(iter(REVIEWED_DEPENDENCIES))
    path = tmp_path / dependency
    original = path.read_bytes()
    dep_eol = b"\r\n" if b"\r\n" in original else b"\n"
    path.write_bytes(original + dep_eol + b"# unknown edit" + dep_eol)
    with pytest.raises(RuntimeError, match="R70_REVIEWED_DEPENDENCY_CHANGED"):
        source_guard(tmp_path)


def test_line_endings_source_guard_and_patch_idempotence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import phase174_r3_r7_r70_verified_narrative_projection.install as module
    sample = b"# test only\n" + BEFORE.encode("utf-8")
    monkeypatch.setattr(module, "REVIEWED_BLOB", git_blob_sha(sample))
    for content in (sample, sample.replace(b"\n", b"\r\n")):
        state, patched = module.replace_formatter(content)
        assert state == "PATCH_REQUIRED"
        assert b"\r\r\n" not in patched
        assert module.replace_formatter(patched) == ("ALREADY_APPLIED", patched)


def test_source_guard_rejects_unreviewed_change(monkeypatch: pytest.MonkeyPatch) -> None:
    import phase174_r3_r7_r70_verified_narrative_projection.install as module
    monkeypatch.setattr(module, "REVIEWED_BLOB", git_blob_sha(BEFORE.encode()))
    with pytest.raises(RuntimeError, match="R70_SOURCE_GUARD_FAILED"):
        module.replace_formatter(("# extra\n" + BEFORE).encode())


def test_rejects_mixed_eol_and_cr_only() -> None:
    import phase174_r3_r7_r70_verified_narrative_projection.install as module
    with pytest.raises(RuntimeError, match="R70_UNEXPECTED_CR"):
        module.replace_formatter(b"a\rb\n")
    with pytest.raises(RuntimeError, match="R70_MIXED_EOL"):
        module.replace_formatter(b"a\r\nb\n")


def test_body_line_search_does_not_match_reference_text() -> None:
    lines = ["使用する結果", "[R1]より, $x=0$.", "証明", "", "[R1]より, $x=0$."]
    assert _body_index(lines, "$x=0$.", prefix="[R1]より, ") == 4
    assert _body_index(lines, "$x=0$.", prefix="[R2]より, ") is None
    assert _body_index(["証明", "$x=0$.", "$x=0$."], "$x=0$.") is None


def test_step_index_rejects_ambiguous_value_fallback() -> None:
    source = SimpleNamespace(conclusion="x", premises=())
    identical = SimpleNamespace(conclusion="x", premises=())
    model = SimpleNamespace(steps=(source, identical))
    assert _step_index(model, source, frozenset({0, 1})) == 0
    assert _step_index(model, SimpleNamespace(conclusion="x", premises=()),
                       frozenset({0, 1})) is None


def test_incomplete_model_has_no_composed_rewrite() -> None:
    original = ["証明", "", "未完成", ""]
    model = SimpleNamespace(root_index=None)
    assert project_verified_general_narrative(original, model) == original


def test_git_sha_fixture() -> None:
    assert git_blob_sha(b"hello\n") == "ce013625030ba8dba906f756967f9e9ca394464a"


def test_step_index_requires_exact_recorded_identity():
    source = SimpleNamespace(conclusion='x', premises=())
    equal = SimpleNamespace(conclusion='x', premises=())
    model = SimpleNamespace(steps=(source,))
    assert source == equal and source is not equal
    assert _step_index(model, source, frozenset({0})) == 0
    assert _step_index(model, equal, frozenset({0})) is None
    assert _step_index(model, source, frozenset()) is None
    duplicate = SimpleNamespace(steps=(source, source))
    assert _step_index(duplicate, source, frozenset({0})) is None


def test_general_narrative_invalid_graph_stops_before_nested_projections(monkeypatch):
    from phase165_r52_partial_proof import ProofSearchStatus
    from phase174_r3_r7_r70_verified_narrative_projection import projection

    lines = ['証明', '', '□']
    source = SimpleNamespace(conclusion='x', premises=())
    equal = SimpleNamespace(conclusion='x', premises=())
    root = SimpleNamespace(conclusion='y', premises=(equal,))
    base = dict(steps=(source, root), root_index=1,
                step_citation_numbers=((), ()), status=ProofSearchStatus.COMPLETE,
                open_goals=())

    def forbidden(*args):
        pytest.fail('Invalid model reached a nested projection')

    for name in ('_project_composite_images', '_project_delta_consequence',
                 '_project_zero_root_explanation'):
        monkeypatch.setattr(projection, name, forbidden)
    invalid = (base, {**base, 'root_index': 5},
               {**base, 'steps': (source, source)},
               {**base, 'steps': (source, SimpleNamespace(premises=(source,))),
                'status': ProofSearchStatus.PARTIAL},
               {**base, 'steps': (source, SimpleNamespace(premises=(source,))),
                'open_goals': ('unresolved',)})
    for values in invalid:
        assert projection.project_verified_general_narrative(lines, SimpleNamespace(**values)) is lines


def test_general_narrative_delegates_exact_scope_in_original_order(monkeypatch):
    from phase165_r52_partial_proof import ProofSearchStatus
    from phase174_r3_r7_r70_verified_narrative_projection import projection

    source = SimpleNamespace(premises=())
    unrelated = SimpleNamespace(premises=())
    root = SimpleNamespace(premises=(source,))
    model = SimpleNamespace(steps=(source, unrelated, root), root_index=2,
                            step_citation_numbers=((), (), ()),
                            status=ProofSearchStatus.COMPLETE, open_goals=())
    names = ('_project_composite_images', '_project_delta_consequence',
             '_project_zero_root_explanation')
    calls = []
    lines = ['証明', '', '□']

    def stage(name):
        def record(rows, passed_model, scope):
            assert passed_model is model and scope == frozenset({0, 2})
            calls.append(name)
            return rows + [name]
        return record

    for name in names:
        monkeypatch.setattr(projection, name, stage(name))
    assert projection.project_verified_general_narrative(lines, model) == lines + list(names)
    assert tuple(calls) == names
    assert lines == ['証明', '', '□']
