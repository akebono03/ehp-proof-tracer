"""Pinned local edits: one display hook and one historical test context."""
import ast
from pathlib import Path

from phase179_r17_cited_short_exact_nonzero_public.apply import (
    blob, normalize, function_span, replace_anchor,
)

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
MODEL = 'phase168_r3_5_model_renderer.py'
HISTORICAL = 'phase179_r18_common_finite_order_renderer/tests/test_display.py'
NAMES = {MODEL: 'render_model_backed_narrative_markdown',
         HISTORICAL: 'test_historical_partial_shows_math_without_claiming_pending_goals'}
MODEL_ANCHOR = '        lines = project_concise_nonzero_chain(lines, model)'
MODEL_REPLACEMENT = MODEL_ANCHOR + '''
        from phase179_r25_concise_full_order_renderer.projection import (
            project_concise_full_order_chain,
        )
        lines = project_concise_full_order_chain(lines, model)'''
TEST_ANCHOR = '    with without_r16_public_connection():\n        row, context, result, model, view = capture_model(6, 7)'
TEST_REPLACEMENT = '''    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection

    with without_r24_public_connection(), without_r16_public_connection():
        row, context, result, model, view = capture_model(6, 7)'''


def plan():
    changes = {}
    for path, name in NAMES.items():
        original = (ROOT/path).read_bytes()
        source = normalize(original).decode('utf-8')
        if '\r' in source or (b'\r\n' in original and b'\n' in original.replace(b'\r\n', b'')):
            raise ValueError('MIXED_LINE_ENDINGS:'+path)
        anchor, replacement = ((MODEL_ANCHOR, MODEL_REPLACEMENT) if path == MODEL
                               else (TEST_ANCHOR, TEST_REPLACEMENT))
        updated = replace_anchor(source, name, anchor, replacement)
        compile(updated, path, 'exec')
        eol = '\r\n' if b'\r\n' in original else '\n'
        changes[path] = original, updated.replace('\n', eol).encode('utf-8')
    return changes


def write_full_code(changes, folder):
    full = folder/'full'
    full.mkdir(parents=True, exist_ok=True)
    sections = ['# Phase 179 R25 — 完全な置換コード\n']
    for path, (_, raw) in changes.items():
        out = full/path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(raw)
        source = normalize(raw).decode('utf-8')
        imports = [ast.get_source_segment(source, n) for n in ast.parse(source).body
                   if isinstance(n, (ast.Import, ast.ImportFrom))]
        start,end = function_span(source, NAMES[path])
        sections.append('## '+path+' — import 全文\n\n```python\n'+'\n'.join(imports)+'\n```\n')
        sections.append('## '+NAMES[path]+'\n\n```python\n'+source[start:end].rstrip('\n')+'\n```\n')
    for path in sorted((ROOT/PACKAGE).rglob('*.py')):
        sections.append('## '+path.relative_to(ROOT).as_posix()+'\n\n```python\n'+path.read_text(encoding='utf-8').rstrip('\n')+'\n```\n')
    (folder/'CODE_FULL_JA.md').write_text('\n'.join(sections),encoding='utf-8')
