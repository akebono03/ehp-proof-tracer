"""Pinned edits to one production function and four historical test functions."""
import ast
from pathlib import Path

from phase179_r17_cited_short_exact_nonzero_public.apply import (
    blob, normalize, function_span, replace_anchor, replace_function,
)

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
SHARED = 'phase165_r52_r9_shared_math.py'
R20 = 'phase179_r20_finite_cyclic_image_order_isolated/tests/test_rule.py'
R21 = 'phase179_r21_element_order_transfer_isolated/tests/test_rule.py'
R22 = 'phase179_r22_double_element_order_isolated/tests/test_rule.py'
R23 = 'phase179_r23_finite_cyclic_full_order_expansion_isolated/tests/test_rule.py'
ANCHOR = '''    return build_public_cited_nonzero_provider(
        expand, bridge=bridge, proof_target=proof_target,
    )'''
REPLACEMENT = '''    previous = build_public_cited_nonzero_provider(
        expand, bridge=bridge, proof_target=proof_target,
    )
    # Phase 179 R24: append verified full-order obligations; preserve old priority.
    from phase179_r24_finite_cyclic_full_order_public.provider import (
        build_public_full_order_provider,
    )
    return build_public_full_order_provider(
        previous, bridge=bridge, proof_target=proof_target,
    )'''
TEST_REPLACEMENTS = {
    R20: '''def test_public_provider_remains_unconnected(actual):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, goal, option, parents, step = actual
    with without_r24_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        assert not any(candidate.rule.name == RULE_NAME for candidate in provider(goal))
        assert not any(candidate.rule.name == RULE_NAME for candidate in provider(target))''',
    R21: '''def test_public_provider_remains_unconnected(transfer):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, image, goal, option, parents, step = transfer
    with without_r24_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        for claim in (goal, image, target):
            assert not any(o.rule.name == RULE_NAME for o in provider(claim))''',
    R22: '''def test_public_provider_remains_unconnected(full):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, goal, option, parents, step = full
    with without_r24_public_connection():
        provider = shared_expansion_provider(active, proof_target=target)
        for claim in (goal, target, *option.subgoals):
            assert not any(o.rule.name == RULE_NAME for o in provider(claim))''',
    R23: '''def test_historical_order_four_boundary_and_public_provider(cyclic):
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    active, target, seq, eq, structure, parents, routes = cyclic
    old_root = expand_cited_double_cyclic_root(target, (eq.conclusion,))
    old_structure = expand_cited_full_order_cyclic_structure(structure, (eq.conclusion,))
    if target.rhs.order == 4:
        assert old_root and old_structure
        assert old_root[0].subgoals == old_structure[0].subgoals == routes[0][0].subgoals
    else:
        assert not old_root and not old_structure
        with without_r24_public_connection():
            provider = shared_expansion_provider(active, proof_target=target)
            for option, step in routes:
                assert not any(o.rule.name == option.rule.name and o.subgoals == option.subgoals
                               for o in provider(step.conclusion))''',
}
NAMES = {SHARED: 'shared_expansion_provider', R20: 'test_public_provider_remains_unconnected',
         R21: 'test_public_provider_remains_unconnected', R22: 'test_public_provider_remains_unconnected',
         R23: 'test_historical_order_four_boundary_and_public_provider'}


def plan():
    """Preserve all other source bytes, including the local newline convention."""
    changes = {}
    for path, name in NAMES.items():
        original = (ROOT / path).read_bytes()
        source = normalize(original).decode('utf-8')
        if '\r' in source or (b'\r\n' in original and b'\n' in original.replace(b'\r\n', b'')):
            raise ValueError('MIXED_LINE_ENDINGS:' + path)
        if path == SHARED:
            updated = replace_anchor(source, name, ANCHOR, REPLACEMENT)
        else:
            updated = replace_function(source, name, TEST_REPLACEMENTS[path])
        compile(updated, path, 'exec')
        eol = '\r\n' if b'\r\n' in original else '\n'
        changes[path] = (original, updated.replace('\n', eol).encode('utf-8'))
    return changes


def write_full_code(changes, folder):
    """Export complete changed files plus all imports and complete changed functions."""
    full = folder / 'full'
    full.mkdir(parents=True, exist_ok=True)
    sections = ['# Phase 179 R24 — 完全な置換コード\n']
    for path, (_, raw) in changes.items():
        out = full / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(raw)
        source = normalize(raw).decode('utf-8')
        imports = [ast.get_source_segment(source, node) for node in ast.parse(source).body
                   if isinstance(node, (ast.Import, ast.ImportFrom))]
        start, end = function_span(source, NAMES[path])
        sections.append('## ' + path + ' — import 全文\n\n```python\n' + '\n'.join(imports) + '\n```\n')
        sections.append('## ' + NAMES[path] + '\n\n```python\n' + source[start:end].rstrip('\n') + '\n```\n')
    for path in sorted((ROOT / PACKAGE).rglob('*.py')):
        sections.append('## ' + path.relative_to(ROOT).as_posix() + '\n\n```python\n' +
                        path.read_text(encoding='utf-8').rstrip('\n') + '\n```\n')
    (folder / 'CODE_FULL_JA.md').write_text('\n'.join(sections), encoding='utf-8')
