"""Install a single pinned, display-only hook; audit and roll back on failure."""
import argparse
import ast
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = '8206c96ca015c8bffa869b8404c74d23a53a1731'
TARGET = 'phase168_r3_5_model_renderer.py'
PINS = {
    TARGET: 'f622c3d134c2613a286dc126ba970641f9856a68',
    'phase168_r3_27_typed_statement_projection.py': '1a9793d74c9c2ecbe311e6d1bed95e3920e5b123',
    'phase168_r3_3_proof_narrative_model.py': '6a298aae5f7cbc8ec1be5b02a931b6b7a72e9d52',
    'phase178_r12r1_suspension_composition_display/projection.py': '42abfe050641323cd905687185803e881f508f55',
    'phase178_r12r2_zero_composition_elision/projection.py': '07fb67b22cfc1d3dd80f5de9390e10dbba353b53',
    'phase178_r17r3_common_renderer/projection.py': '5a821266655fcf8a0684ee438060730a00b61a77',
    'phase176_r3r10_right_zero_transport_isolated/rule.py': '261501eec8358c0777fba089f1251e56b333bf21',
    'phase175_r3r9_lemma57_explicit_public/rule.py': '7dc500d1ad3125378f7b13be26ca619c69cd46b0',
    'phase176_r3r56_cited_source_display_isolated/projection.py': 'b61d4c7065db97b54efac529e2d9f709b840e01e',
    'phase179_r5_zero_domain_image_isolated/rule.py': 'fe2fcfbf6e01dbe92e6311521df9d31ba7bf5145',
    'phase179_r6_zero_domain_image_public_connection/audit.py': 'abbefccf12ba88f97d6cb498dd125a3e192967d8',
    'phase179_r6_zero_domain_image_public_connection/tests/test_public_connection.py': '57e1a84853b19955f8b56593358572b1bc41b140',
    'phase178_r12r1_suspension_composition_display/tests/test_projection.py': '131b5e2493adedaba99c3ecc696bcd0e6bf0656b',
    'phase178_r12r2_zero_composition_elision/tests/test_projection.py': '59adb34302c5935be37e7b99c8ce1fd1cff325a8',
    'phase178_r23_common_renderer_elision/tests/test_display.py': '31deb821841f3224774112aea1e38879d3bf85f5',
}
ANCHOR = '        lines, _ = project_zero_composition_elision(before_zero_composition, lines, model, protected_equalities)\n'
HOOK = ('        from phase179_r6r1_common_renderer_refinement.projection import project_zero_reason_lines\n'
        '        lines = project_zero_reason_lines(lines, model, protected_equalities)\n')
TESTS = (
    PACKAGE + '/tests/test_display.py',
    'phase178_r12r1_suspension_composition_display/tests/test_projection.py',
    'phase178_r12r2_zero_composition_elision/tests/test_projection.py',
    'phase178_r23_common_renderer_elision/tests/test_display.py',
    'phase179_r6_zero_domain_image_public_connection/tests/test_public_connection.py',
)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def emit(key, value):
    print('PHASE179_R6R1_' + key + '=' + str(value), flush=True)


def updated_source(raw):
    source = raw.decode('utf-8')
    newline = '\r\n' if '\r\n' in source else '\n'
    anchor, hook = (s.replace('\n', newline) for s in (ANCHOR, HOOK))
    require(source.count(anchor) == 1 and hook not in source, 'RENDERER_ANCHOR_MISMATCH')
    node, = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)
             and n.name == 'render_model_backed_narrative_markdown']
    body = ''.join(source.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
    require(body.count(anchor) == 1, 'ANCHOR_OUTSIDE_RENDERER')
    revised = source.replace(anchor, anchor + hook, 1)
    compile(revised, TARGET, 'exec')
    require(revised.replace(anchor + hook, anchor, 1) == source, 'NONMINIMAL_CHANGE')
    return revised.encode('utf-8')


def preflight(common):
    gt = common.git_text
    require(Path(gt('rev-parse','--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch','--show-current') == 'develop', 'DEVELOP_REQUIRED')
    head = gt('rev-parse','HEAD')
    require(head == gt('rev-parse','origin/develop'), 'HEAD_MISMATCH')
    require(gt('merge-base', HEAD, head) == HEAD and not gt('diff','--name-only',HEAD,head), 'REVIEWED_TREE_REQUIRED')
    require(not common.git('status','--porcelain','--untracked-files=no'), 'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    for path, pin in PINS.items():
        require(gt('rev-parse','HEAD:'+path) == pin and common.blob_matches(ROOT/path,pin), 'SOURCE_PIN_CHANGED:'+path)
    for path in TESTS:
        require((ROOT/path).is_file(), 'MISSING_TEST:'+path)
    common.git('diff','--check')
    raw = (ROOT/TARGET).read_bytes()
    return head, raw, updated_source(raw)


def write_preview(folder, updated):
    (folder/TARGET).write_bytes(updated)
    source = updated.decode('utf-8')
    node, = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)
             and n.name == 'render_model_backed_narrative_markdown']
    full = ''.join(source.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
    (folder/'render_model_backed_narrative_markdown.py').write_bytes(full.encode('utf-8'))


def main():
    from phase178_r1_k6_source_first_audit import audit as common
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_', dir=base))
    report = {'gate':'FAIL_PHASE179_R6R1','dry_run':args.dry_run,'full_pytest':'NOT_RUN'}
    applied = False
    try:
        head, raw, updated = preflight(common)
        emit('HEAD',head)
        before = common.snapshot()
        for path in (ROOT/PACKAGE).rglob('*.py'):
            compile(path.read_bytes(), str(path), 'exec')
        write_preview(folder,updated)
        emit('FULL_CODE',folder)
        if args.dry_run:
            require(common.snapshot() == before, 'DRYRUN_CHANGED_WORKTREE')
            report['gate'] = 'PASS_PHASE179_R6R1_DRYRUN'
        else:
            require((ROOT/TARGET).read_bytes() == raw, 'WORKTREE_CHANGED')
            (ROOT/TARGET).write_bytes(updated)
            applied = True
            require(common.git_text('diff','--name-only','HEAD') == TARGET, 'UNEXPECTED_TRACKED_CHANGE')
            common.git('diff','--check')
            after = common.snapshot()
            command = [sys.executable,'-B','-m','pytest','-q','-s','--import-mode=importlib','-p','no:cacheprovider',*TESTS]
            report['focused_command'] = command
            with (folder/'focused_pytest.txt').open('w',encoding='utf-8') as log:
                proc = subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=300)
            print((folder/'focused_pytest.txt').read_text(encoding='utf-8',errors='replace'),flush=True)
            require(proc.returncode == 0,'FOCUSED_PYTEST_FAILED')
            require(common.snapshot() == after,'AUDIT_CHANGED_WORKTREE')
            common.git('diff','--check')
            report['gate'] = 'PASS_PHASE179_R6R1_COMMON_RENDERER_REFINEMENT'
    except Exception as exc:
        report.update(error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
        if applied and (ROOT/TARGET).read_bytes() == updated:
            (ROOT/TARGET).write_bytes(raw)
            emit('RENDERER_ROLLBACK','VERIFIED')
        elif applied:
            emit('RENDERER_ROLLBACK','SKIPPED_UNEXPECTED_CONTENT')
    common.store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('NEW_RULES',0)
    emit('NEW_GIVEN',0)
    emit('PROVIDER_CHANGED','NO')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
