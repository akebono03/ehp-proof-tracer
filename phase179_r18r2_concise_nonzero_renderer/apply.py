"""Apply exact scoped changes to the reviewed R18 commit."""
import ast
from pathlib import Path

from phase179_r17_cited_short_exact_nonzero_public.apply import (
    blob, function_span, git, gt, normalize, replace_anchor, require,
)

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = 'e484ab91646073d6796cf9b590ec828c92e1bfdf'
MODEL = 'phase168_r3_5_model_renderer.py'
HISTORICAL = 'phase179_r18_common_finite_order_renderer/tests/test_display.py'
NAMES = {MODEL: 'render_model_backed_narrative_markdown',
         HISTORICAL: 'test_actual_complete_web_math_and_citations'}
PINS = {
    MODEL: '902e461983c6a83262a3c2ec36168ea84005347e',
    HISTORICAL: '2294ca221f969439425b1caa51af6e698d2d21de',
    'phase179_r18_common_finite_order_renderer/projection.py': '8c2859ae53084a17035d6a04783a0a93e58e4dd3',
    'phase179_r18_common_finite_order_renderer/audit.py': '8b95026c72c3fba0b9ffff8ad80335ac2cb07e5c',
    'phase168_r3_27_typed_statement_projection.py': 'cd291a43228d2d719e1ed50fa483d3507a8de709',
    'phase168_r3_3_proof_narrative_model.py': '6a298aae5f7cbc8ec1be5b02a931b6b7a72e9d52',
    'phase179_r16_cited_short_exact_nonzero_isolated/rule.py': '1f180c2ed7e77265a919007e9d4cf6d22b12a1d9',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py': 'aa9d2033606a8224639218eb56620170ed58c4f0',
    'phase165_r52_r9_shared_math.py': 'e4e18dacbea18a91dfc744a40aa5964f9c68beb9',
    'phase165_r3_recursive_search.py': '34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'phase168_r3_41p13_trust_boundary/verification.py': '547464846ce574d227092a4aacb895d2e2dfefca',
}
MODEL_ANCHOR = '        lines = project_zero_reason_lines(lines, model, protected_equalities)'
MODEL_REPLACEMENT = MODEL_ANCHOR + '''
        from phase179_r18r2_concise_nonzero_renderer.projection import (
            project_concise_nonzero_chain,
        )
        lines = project_concise_nonzero_chain(lines, model)'''
TEST_ANCHOR = "    assert '短完全列より' in output and '二倍元が非零' in output"
TEST_REPLACEMENT = '''    assert '短完全列より' in output
    assert f'よって, ${expected[3]}$.' in output
    assert any(' は単射なので, $'+expected[1]+'$.' in line for line in output.splitlines())
    assert '生成元は非零であり' not in output and '二倍元が非零なので' not in output'''


def planned_text(path, source):
    if path == MODEL:
        anchor, replacement = MODEL_ANCHOR, MODEL_REPLACEMENT
    elif path == HISTORICAL:
        anchor, replacement = TEST_ANCHOR, TEST_REPLACEMENT
    else:
        raise ValueError('UNEXPECTED_REPLACEMENT_PATH:'+path)
    require(replacement not in source, 'HOOK_ALREADY_PRESENT:'+path)
    updated = replace_anchor(source, NAMES[path], anchor, replacement)
    compile(updated, path, 'exec')
    return updated


def verify_pins():
    for path, pin in PINS.items():
        committed = git('show', 'HEAD:'+path)
        require(blob(committed) == pin, 'COMMITTED_BLOB_CHANGED:'+path)
        require(normalize((ROOT/path).read_bytes()) == normalize(committed), 'WORKTREE_BLOB_CHANGED:'+path)


def plan():
    changes = {}
    for path in NAMES:
        raw = (ROOT/path).read_bytes()
        committed = git('show', 'HEAD:'+path)
        require(blob(committed) == PINS[path] and normalize(raw) == normalize(committed), 'UNREVIEWED_BYTES:'+path)
        eol = '\r\n' if b'\r\n' in raw else '\n'
        require(b'\r' not in normalize(raw), 'UNEXPECTED_LINE_ENDINGS:'+path)
        if eol == '\r\n':
            require(b'\n' not in raw.replace(b'\r\n', b''), 'MIXED_LINE_ENDINGS:'+path)
        updated = planned_text(path, normalize(raw).decode('utf-8'))
        changes[path] = raw, updated.replace('\n', eol).encode('utf-8')
    return changes


def write_full_code(changes, folder):
    full = folder/'full'
    full.mkdir(parents=True, exist_ok=True)
    sections = ['# Phase 179 R18R2 — 完全な置換コード\n']
    for path, (_, raw) in changes.items():
        out = full/path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(raw)
        source = normalize(raw).decode('utf-8')
        imports = [ast.get_source_segment(source,n) for n in ast.parse(source).body
                   if isinstance(n,(ast.Import,ast.ImportFrom))]
        sections.append('## '+path+' — import 全文\n\n```python\n'+'\n'.join(imports)+'\n```\n')
        begin,end = function_span(source,NAMES[path])
        sections.append('## '+NAMES[path]+'\n\n```python\n'+source[begin:end].rstrip('\n')+'\n```\n')
    for path in sorted((ROOT/PACKAGE).rglob('*.py')):
        sections.append('## '+path.relative_to(ROOT).as_posix()+'\n\n```python\n'+path.read_text(encoding='utf-8').rstrip('\n')+'\n```\n')
    (folder/'CODE_FULL_JA.md').write_text('\n'.join(sections),encoding='utf-8')
