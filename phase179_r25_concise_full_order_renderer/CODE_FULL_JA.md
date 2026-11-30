# Phase 179 R25R1 — Common Equality Formatter Correction

R25 は未コミットのため同じパッケージ名で上書きする。共通 Renderer の等式表記を再利用し、変更前の照合に失敗した場合は適用前に停止する。数学規則・出典・探索には変更を加えない。

既存の追跡ファイルの完全な置換コードは DryRun で生成する。以下は配布する全実装ファイルの全文。

## README.md

````markdown
# Phase 179 R25R1 — Common Equality Formatter Correction

This package adds a common narrative-only projection for the verified R20–R22 exact-order chain. It consumes the actual root ancestors, replays existing inference rules, preserves citation ownership, and only rewrites a uniquely matched adjacent five-sentence block. It merges the injection and image-order statements, moves the literal cited equality immediately before the transferred order, and makes the full-order conclusion explicit. It does not modify mathematical rules, registry, search, proof steps, or citation numbering.

The historical R18 partial-display test disables both R16 and the subsequently introduced R24 connection to recreate its original proof frontier. No mathematical assertion is removed.

Run `run.ps1 -DryRun` to verify the pinned Git state and export complete replacement files, then `run.ps1` to apply and audit. The audit compares fresh public search, proof tree, citation metadata, display math multiset and narrative before and after; it checks n=7, n=6, n=5 and both historical incomplete cases. Only the eight focused pytest groups are run. On failure the two reviewed tracked files are restored if their bytes still match the applied changes. Logs and full replacements are written outside the repository under `LOCALAPPDATA/EHPProofTracerAudit`.

No n=8 proof work or full pytest is included.

R25R1 corrects the old equality anchor by using the existing common typed Relation formatter, preserving its spaces around `=`. The pre-apply audit checks the exact original body block and emits observed body lines on mismatch. The original package directory and success gates are retained so the failed, uncommitted R25 package can be overwritten directly.
````

## __init__.py

````python

````

## apply.py

````python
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
````

## audit.py

````python
"""Audit exact narrative-only delta and restore reviewed files on failure."""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from phase179_r25_concise_full_order_renderer.apply import (
    NAMES, ROOT, PACKAGE, blob, normalize, plan, write_full_code,
)

HEAD = 'e39eea3030bbc6622a2565b35d939ecfbac29e7c'
PINS = {
    'phase168_r3_5_model_renderer.py': '48e1926387a6eaf2dc360110de95ac4a46117dd2',
    'phase168_r3_27_typed_statement_projection.py': 'cd291a43228d2d719e1ed50fa483d3507a8de709',
    'phase168_r3_3_proof_narrative_model.py': '6a298aae5f7cbc8ec1be5b02a931b6b7a72e9d52',
    'web_group_proof_common.py': 'f5fc1ce5b79eaeb30ffdb3b62bf36e94c4a7f5cc',
    'toda_conclusion_latex_renderer.py': 'c76ca7781c0a3b725e8a114ca6dc4f1e1ca2e862',
    'phase168_r3_12_body_binding.py': 'ad8797c141216e410e81bafae284507f7797c3e4',
    'phase179_r18_common_finite_order_renderer/projection.py': '8c2859ae53084a17035d6a04783a0a93e58e4dd3',
    'phase179_r18_common_finite_order_renderer/tests/test_display.py': 'dc719f6753a18298973df4b56b2861f69cb73eef',
    'phase179_r18r2_concise_nonzero_renderer/projection.py': '957d76ab2a269f573dbf170340117a6ca118c797',
    'phase179_r18r2_concise_nonzero_renderer/tests/test_display.py': 'a44e7fa5158f910c253aa6f38ce403dd59ec5872',
    'phase179_r20_finite_cyclic_image_order_isolated/rule.py': 'ebef43463f6d97b44686ce93b29a37b869672552',
    'phase179_r21_element_order_transfer_isolated/rule.py': 'b521fffac4630513a3d543c9caec07d798e28bf1',
    'phase179_r22_double_element_order_isolated/rule.py': '0747aff5588625d089e88159b2d5ce4fa346b75f',
    'phase179_r24_finite_cyclic_full_order_public/tests/test_public.py': '746a412d04e7d7aef8c69fa4c63daf6b25d504df',
    'phase179_r24_finite_cyclic_full_order_public/provider.py': 'c4b9dcbef5d271ccef60b50ceafafc0d4bc30c16',
    'phase179_r24_finite_cyclic_full_order_public/historical.py': 'd49db34eb0d596a73afe6e6a3008b2f0e4b32a4d',
    'phase165_r52_r9_shared_math.py': '96be04c87bb8ff0b12daf57c0b27e855a30a66cd',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py': 'aa9d2033606a8224639218eb56620170ed58c4f0',
    'phase179_r6r1_common_renderer_refinement/tests/test_display.py': '4b410b4ea6cd4459e979f968dfb082d7e702d9f7',
    'phase179_r3r1_hopf_reference_display/tests/test_display.py': '45434bffec72ad2b86c727d439c301a09c3c73bd',
    'phase171_r20r12_verified_cyclic_narrative/tests/test_projection.py': '512e67c66f5a36a30b40b06d974f537fd08ca6f7',
}
TESTS = (
    PACKAGE+'/tests/test_display.py',
    'phase179_r18r2_concise_nonzero_renderer/tests/test_display.py',
    'phase179_r18_common_finite_order_renderer/tests/test_display.py',
    'phase179_r24_finite_cyclic_full_order_public/tests/test_public.py',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py',
    'phase171_r20r12_verified_cyclic_narrative/tests/test_projection.py',
    'phase179_r3r1_hopf_reference_display/tests/test_display.py',
    'phase179_r6r1_common_renderer_refinement/tests/test_display.py',
)
CASES = ('n7_complete', 'n6_complete', 'n5_complete', 'n7_historical', 'n6_historical')


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return git(*args).decode('utf-8').strip()


def emit(key, value):
    print('PHASE179_R25_' + key + '=' + str(value), flush=True)


def store(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def snapshot():
    return (git('status', '--porcelain', '-z'), git('diff', '--binary', 'HEAD'),
            git('diff', '--cached', '--binary'))


def preflight():
    require(Path(gt('rev-parse', '--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch', '--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse', 'HEAD') == gt('rev-parse', 'origin/develop') == HEAD,
            'REVIEWED_HEAD_REQUIRED:' + HEAD)
    require(not git('status', '--porcelain', '--untracked-files=no'), 'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS', '').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked = [os.fsdecode(p) for p in git('ls-files', '--others', '--exclude-standard', '-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE + '/') for p in untracked), 'UNRELATED_UNTRACKED_FILES')
    for path, pin in PINS.items():
        committed = git('show', 'HEAD:' + path)
        require(blob(committed) == pin, 'COMMITTED_BLOB_CHANGED:' + path)
        require(normalize((ROOT / path).read_bytes()) == normalize(committed), 'WORKTREE_BLOB_CHANGED:' + path)
    require(all((ROOT / path).is_file() for path in TESTS), 'FOCUSED_TEST_MISSING')
    for path in (ROOT / PACKAGE).rglob('*.py'):
        compile(path.read_bytes(), str(path), 'exec')
    git('diff', '--check')
    emit('HEAD', HEAD)
    emit('SOURCE_PINS', 'VERIFIED')
    emit('REVISION', 'R25R1_COMMON_EQUALITY_FORMATTER')


def run_focused(folder):
    records = []
    for index, path in enumerate(TESTS, 1):
        emit('TEST_GROUP', path)
        log = folder / ('focused_%02d.txt' % index)
        with log.open('w', encoding='utf-8') as stream:
            proc = subprocess.run([sys.executable, '-B', '-m',
                'phase176_r3r46r1_prior_group_availability.pytest_runner', path],
                cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT, timeout=600)
        print(log.read_text(encoding='utf-8', errors='replace'), flush=True)
        records.append({'test': path, 'exit_code': proc.returncode, 'log': str(log)})
        require(proc.returncode == 0, 'FOCUSED_PYTEST_FAILED:' + path)
    return records


def worker(case, output):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase179_r17_cited_short_exact_nonzero_public.historical import without_r16_public_connection
    from phase179_r24_finite_cyclic_full_order_public.historical import without_r24_public_connection
    from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import verify_completed_ancestry
    from phase179_r24_finite_cyclic_full_order_public.tests.test_public import verify_n7_public
    from phase179_r18_common_finite_order_renderer.tests.test_display import capture_model, citation_identity, math_values, proof_regions
    from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown

    counts = None
    if case == 'n7_historical':
        with without_r24_public_connection():
            row, context, result, model, view = capture_model(7,7)
        require(row['status']=='search_failed' and row['open_goal_count']==3
                and row['proven_step_count']==0 and not row['trust_verified'], 'R19_FRONTIER_CHANGED')
    elif case == 'n6_historical':
        with without_r24_public_connection(), without_r16_public_connection():
            row, context, result, model, view = capture_model(6,7)
        require(row['status']=='partial' and row['open_goal_count']==5
                and row['proven_step_count']==4 and not row['trust_verified'], 'R15_FRONTIER_CHANGED')
    else:
        n = int(case[1])
        row, context, result, model, view = capture_model(n,7)
        require(row['status']=='complete' and row['trust_verified'] and row['open_goal_count']==0,
                'COMPLETE_PROOF_CHANGED:'+case)
        if n in (6,7):
            counts = (verify_n7_public if n==7 else verify_completed_ancestry)(row,context,result)
            require(counts['root_ancestry_count']==11 and counts['given_count']==4
                    and counts['inference_count']==7 and row['model_citation_count']==4,
                    'ROOT_COUNTS_CHANGED:'+case)
    require(row['target_given_count']==0,'TARGET_GIVEN_PRESENT')
    data = {
        'search': row, 'root_counts': counts,
        'citation_identity': citation_identity(model),
        'step_citation_numbers': model.step_citation_numbers,
        'citation_bodies': tuple(c.statement_bodies for c in model.citations),
        'markdown': render_model_backed_narrative_markdown(result,model),
        'math_values': math_values(view.rendered_lines),
        'view_conclusion': view.conclusion_latex,
        'view_steps': [(s.depth,s.statement_latex,s.fallback_type_name,s.rule_name,s.role_name)
                       for s in view.steps],
    }
    if case == 'n7_complete':
        reference, body = proof_regions(view)
        data['reference_lines'] = [str(line) for line in reference]
        data['body_math'] = math_values(body)
    store(output,data)
    return 0


def observe(folder,label):
    rows = {}
    for case in CASES:
        path = folder/(label+'_'+case+'.json')
        emit('OBSERVE',label+':'+case)
        subprocess.run([sys.executable,'-B','-m',PACKAGE+'.audit','--worker',case,
                        '--output',str(path)],cwd=ROOT,check=True,timeout=300)
        rows[case] = json.loads(path.read_text(encoding='utf-8'))
    return rows


def checked_old_block(lines, original):
    """Verify the exact body anchor and retain diagnostic text on failure."""
    require(lines.count('証明') == 1, 'OLD_PROOF_BOUNDARY_MISSING')
    boundary = lines.index('証明')
    matches = [i for i in range(boundary+1, len(lines)) if lines[i] == original[0]]
    if len(matches) != 1:
        emit('EXPECTED_EQUALITY_LINE', repr(original[0]))
        for line in lines[boundary+1:]:
            if line:
                emit('OBSERVED_OLD_BODY_LINE', repr(line))
        raise RuntimeError('OLD_EQUALITY_LINE_MISSING_OR_AMBIGUOUS')
    pos = matches[0]
    if lines[pos:pos+len(original)] != original:
        emit('EXPECTED_OLD_BLOCK', repr(original))
        emit('OBSERVED_OLD_BLOCK', repr(lines[pos:pos+len(original)]))
        raise RuntimeError('OLD_BLOCK_CHANGED')
    return pos


def verify_delta(before,after):
    from phase179_r25_concise_full_order_renderer.tests.test_display import expected_block
    for case in CASES:
        old,new = before[case],after[case]
        a,b = old['search'],new['search']
        require(set(a)==set(b),'SEARCH_KEYS_CHANGED:'+case)
        for key in a:
            if key != 'rendered_lines':
                require(a[key]==b[key],'SEARCH_CHANGED:'+case+':'+key)
        for key in ('root_counts','citation_identity','step_citation_numbers','citation_bodies',
                    'view_conclusion','view_steps'):
            require(old[key]==new[key],'MODEL_OR_TREE_CHANGED:'+case+':'+key)
        if case != 'n7_complete':
            require(old==new,'UNRELATED_RENDERER_CHANGED:'+case)
            continue
        require(old['reference_lines']==new['reference_lines'],'REFERENCE_LINES_CHANGED')
        require(Counter(old['math_values'])==Counter(new['math_values'])
                and Counter(old['body_math'])==Counter(new['body_math']), 'MATH_SEGMENTS_CHANGED')
        original,replacement = expected_block()
        lines = old['markdown'].splitlines()
        pos = checked_old_block(lines, original)
        require(new['markdown'].splitlines()==lines[:pos]+replacement+lines[pos+len(original):],
                'UNEXPECTED_NARRATIVE_DELTA')
    emit('PROOF_TREES_AND_SEARCH_ORDER','UNCHANGED')
    emit('CITATION_IDENTITIES_AND_NUMBERS','UNCHANGED')
    emit('MATH_SEGMENTS_MULTISET','UNCHANGED')
    emit('N5_N6_RENDERER','UNCHANGED')
    emit('HISTORICAL_PARTIAL_RENDERER','UNCHANGED')
    emit('N7_THREE_SENTENCES','VERIFIED')
    row = after['n7_complete']['search']
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count','model_citation_count'):
        emit('N7_'+key.upper(),row[key])
    emit('N7_ROOT_STEPS',after['n7_complete']['root_counts']['root_ancestry_count'])
    print(after['n7_complete']['markdown'],flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--worker',choices=CASES)
    parser.add_argument('--output',type=Path)
    args = parser.parse_args()
    if args.worker is not None:
        require(args.output is not None,'OUTPUT_REQUIRED')
        return worker(args.worker,args.output)
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report = {'gate':'FAIL_PHASE179_R25','head':HEAD,'dry_run':args.dry_run,'full_pytest':'NOT_RUN'}
    changes,applied = {},[]
    try:
        initial = snapshot()
        preflight()
        changes = plan()
        require(set(changes)==set(NAMES),'CHANGE_SCOPE_MISMATCH')
        write_full_code(changes,folder)
        emit('FULL_CODE',folder/'CODE_FULL_JA.md')
        if args.dry_run:
            require(snapshot()==initial,'DRYRUN_CHANGED_REPOSITORY')
            report['gate']='PASS_PHASE179_R25_DRYRUN'
        else:
            # Check the actual pre-change n=7 body before editing tracked files.
            before = observe(folder,'before')
            report['before'] = before
            from phase179_r25_concise_full_order_renderer.tests.test_display import expected_block
            original, _ = expected_block()
            checked_old_block(before['n7_complete']['markdown'].splitlines(), original)
            emit('OLD_BLOCK', 'VERIFIED')
            for path,(raw,updated) in changes.items():
                require((ROOT/path).read_bytes()==raw,'WORKTREE_CHANGED_BEFORE_APPLY:'+path)
                applied.append(path)
                (ROOT/path).write_bytes(updated)
            git('diff','--check')
            after = observe(folder,'after')
            report['after'] = after
            verify_delta(before,after)
            report['focused'] = run_focused(folder)
            require(set(gt('diff','--name-only','HEAD').splitlines())==set(NAMES),'UNEXPECTED_TRACKED_CHANGE')
            require(not git('diff','--cached','--binary'),'UNEXPECTED_STAGING')
            require(all((ROOT/p).read_bytes()==new for p,(_,new) in changes.items()),'APPLIED_BYTES_CHANGED')
            git('diff','--check')
            report['gate']='PASS_PHASE179_R25_CONCISE_FULL_ORDER_RENDERER'
        emit('TRACKED_FILES_CHANGED',0 if args.dry_run else len(changes))
        emit('PRODUCTION_FILES_CHANGED',0 if args.dry_run else 1)
        emit('HISTORICAL_TEST_FILES_CHANGED',0 if args.dry_run else 1)
        emit('NEW_MATH_RULES',0)
        emit('NEW_GIVEN_COUNT',0)
        emit('NEW_PUBLIC_RULES',0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R25',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
        restored = []
        for path in reversed(applied):
            raw,updated = changes[path]
            if (ROOT/path).read_bytes()==updated:
                (ROOT/path).write_bytes(raw)
                restored.append(path)
            else:
                emit('MANUAL_REVIEW_REQUIRED',path)
        report['restored']=restored
        emit('ROLLBACK_FILES',len(restored))
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
````

## projection.py

````python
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
    """Only reorder the cited equality within a checked adjacent proof block.

    The actual root ancestry, cited source ownership and replayed premises
    must agree. Neither the search result nor citation metadata is changed.
    """
    if (model.status is not ProofSearchStatus.COMPLETE or model.open_goals
            or model.root_index is None or lines.count('証明') != 1):
        return lines
    try:
        scope = root_ancestor_step_indices(model.steps, model.root_index)
    except (ValueError, IndexError, TypeError):
        return lines
    boundary = lines.index('証明')
    output = list(lines)

    def index_of(step):
        found = [i for i in scope if model.steps[i] is step]
        return found[0] if len(found) == 1 else None

    def checked(step, name, count):
        return (index_of(step) is not None and step.rule is ProofRule.INFERENCE
                and step.inference_rule is not None and step.inference_rule.name == name
                and len(step.premises) == count
                and replayable_inference(step.conclusion, step))

    def source_tags(step):
        index = index_of(step)
        if index is None or step.rule is not ProofRule.GIVEN or step.premises:
            return None
        numbers = model.step_citation_numbers[index]
        if not numbers or any(not any(c.number == n and index in c.step_indices
                                     for c in model.citations) for n in numbers):
            return None
        return ', '.join(f'[R{n}]' for n in numbers)

    def position(sentence):
        found = [i for i in range(boundary+1, len(output)) if output[i] == sentence]
        return found[0] if len(found) == 1 else None

    for i in sorted(scope):
        order = model.steps[i]
        if type(order.conclusion) is not FiniteElementOrder or not checked(order, ORDER_RULE, 2):
            continue
        card, double = order.premises
        if type(double.conclusion) is not FiniteElementOrder or not checked(double, DOUBLE_RULE, 2):
            continue
        eq, image = double.premises
        if type(image.conclusion) is not FiniteElementOrder or not checked(image, IMAGE_RULE, 2):
            continue
        prior, injection = image.premises
        if not checked(injection, INJECTION_RULE, 1):
            continue
        seq, = injection.premises
        if any(index_of(s) is None for s in (card, prior, seq, eq)):
            continue
        if (not replayable_inference(card.conclusion, card) or len(card.premises) != 3
                or card.premises[0] is not prior or card.premises[1] is not seq
                or type(eq.conclusion) is not Relation
                or eq.conclusion.relation_type is not RelationType.EQUALITY
                or injection_from_sequence(seq.conclusion) != injection.conclusion
                or finite_cyclic_image_order(prior.conclusion, injection.conclusion,
                                             image.conclusion.element) != image.conclusion
                or element_order_transfer(eq.conclusion, image.conclusion) != double.conclusion
                or full_order_from_double(card.conclusion, double.conclusion) != order.conclusion):
            continue
        seq_tags, eq_tags = source_tags(seq), source_tags(eq)
        if seq_tags is None or eq_tags is None or source_tags(prior) is None:
            continue
        if any(model.step_citation_numbers[index_of(s)] for s in (injection, image, double, order)):
            continue
        # Moving the equality past the image calculation is safe only if no
        # other accepted inference consumes the equality or the injection.
        if any(any(p is eq for p in model.steps[j].premises) and model.steps[j] is not double
               for j in scope):
            continue
        if any(any(p is injection for p in model.steps[j].premises) and model.steps[j] is not image
               for j in scope):
            continue
        map_sentence = map_property_sentence(injection.conclusion, injection)
        if map_sentence is None or not map_sentence.endswith(' は単射.'):
            continue
        # Use the same typed Relation formatter as NarrativeBodyLine.
        # In particular, preserve the repository formatter's spaces around =.
        equality_tex, fallback = _group_proof_statement_latex(eq.conclusion)
        if fallback is not None or equality_tex is None:
            continue
        image_tex, double_tex, order_tex = (finite_statement_latex(s.conclusion)
                                            for s in (image, double, order))
        card_line = finite_statement_sentence(card.conclusion, card)
        if any(s is None for s in (image_tex, double_tex, order_tex, card_line)):
            continue
        eq_line = f'{eq_tags}より, ${equality_tex}$.'
        map_line = seq_tags+'より, '+map_sentence
        old = (eq_line, map_line, f'${image_tex}$.', f'${double_tex}$.', f'${order_tex}$.')
        positions = tuple(position(s) for s in old)
        card_pos = position(card_line)
        if any(p is None for p in positions) or card_pos is None:
            continue
        if not card_pos < positions[0] or tuple(sorted(positions)) != positions:
            continue
        if len(set(positions)) != 5 or any(output[p] for a,b in zip(positions, positions[1:])
                                            for p in range(a+1,b)):
            continue
        output[positions[0]:positions[-1]+1] = [
            map_line[:-1] + f'なので, ${image_tex}$.', '',
            eq_line[:-1] + f' なので, ${double_tex}$.', '',
            f'よって, ${order_tex}$.',
        ]
    return output
````

## run.ps1

````powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $arguments = @('-B', '-m', 'phase179_r25_concise_full_order_renderer.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
````

## tests/test_display.py

````python
"""Check actual R24 complete proof and exact common renderer projection."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r18_common_finite_order_renderer.tests.test_display import (
    capture_model, citation_identity, math_values, proof_regions,
)
from phase179_r24_finite_cyclic_full_order_public.tests.test_public import verify_n7_public
from phase179_r25_concise_full_order_renderer import projection
from web_group_proof_common import _group_proof_statement_latex


@pytest.fixture(scope='module')
def actual():
    row, context, result, model, view = capture_model(7, 7)
    counts = verify_n7_public(row, context, result)
    assert counts['root_ancestry_count'] == 11 and row['model_citation_count'] == 4
    with patch.object(projection, 'project_concise_full_order_chain', side_effect=lambda lines, model: lines):
        old = render_model_backed_narrative_markdown(result, model).splitlines()
    return result, model, view, old


def expected_block():
    eq = r"[R4]より, $2\sigma' = E\sigma''$."
    injection = r'[R2]より, $E: \pi_{13}^{6}\to \pi_{14}^{7}$ は単射.'
    image = r"$\operatorname{ord}(E\sigma'')=4$."
    double = r"$\operatorname{ord}(2\sigma')=4$."
    order = r"$\operatorname{ord}(\sigma')=8$."
    old = [eq, '', injection, '', image, '', double, '', order]
    new = [injection[:-1] + 'なので, ' + image, '',
           eq[:-1] + ' なので, ' + double, '', 'よって, ' + order]
    return old, new


def test_actual_exact_three_sentences(actual):
    result, model, view, old = actual
    before, after = expected_block()
    order, = [s for s in model.steps if s.inference_rule is not None
              and s.inference_rule.name == projection.ORDER_RULE]
    equality = order.premises[1].premises[0]
    assert _group_proof_statement_latex(equality.conclusion) == (r"2\sigma' = E\sigma''", None)
    pos = old.index(before[0])
    assert old[pos:pos+len(before)] == before
    expected = old[:pos]+after+old[pos+len(before):]
    steps, numbers, citations = model.steps, model.step_citation_numbers, citation_identity(model)
    output = render_model_backed_narrative_markdown(result, model).splitlines()
    assert output == expected
    assert projection.project_concise_full_order_chain(output, model) == output
    assert (model.steps, model.step_citation_numbers, citation_identity(model)) == (steps, numbers, citations)
    assert all(a is b for a,b in zip(model.steps, steps))
    ref, body = proof_regions(view)
    merged, = [line for line in body if 'は単射なので' in str(line.segments)]
    assert math_values((merged,)) == (r'E: \pi_{13}^{6}\to \pi_{14}^{7}', r"\operatorname{ord}(E\sigma'')=4")
    transferred, = [line for line in body if r"\operatorname{ord}(2\sigma')=4" in math_values((line,))]
    assert math_values((transferred,)) == (r"2\sigma' = E\sigma''", r"\operatorname{ord}(2\sigma')=4")
    assert any(line.prefix == 'よって, ' and line.statement_latex == r"\operatorname{ord}(\sigma')=8" for line in body)
    print('PHASE179_R25_THREE_SENTENCES=VERIFIED')


def test_missing_duplicate_separated_or_reordered_lines_fail_closed(actual):
    _, model, _, old = actual
    before, _ = expected_block()
    project = projection.project_concise_full_order_chain
    pos = old.index(before[0])
    for i in (0,2,4,6,8):
        at = pos+i
        for modified in (old[:at]+old[at+1:], old[:at]+[old[at],'']+old[at:],
                         old[:at+1]+['別の説明.','']+old[at+1:] if i != 8 else old[:at]+['別の説明.','']+old[at:]):
            assert project(modified, model) == modified
    compact = old[:pos]+[before[0].replace(" = ", "=")]+old[pos+1:]
    assert project(compact, model) == compact
    reordered = old[:pos]+before[2:4]+before[:2]+before[4:]+old[pos+len(before):]
    assert project(reordered, model) == reordered


def test_incomplete_root_and_citation_guards(actual):
    _, model, _, old = actual
    project = projection.project_concise_full_order_chain
    for changed in (replace(model, status=ProofSearchStatus.PARTIAL),
                    replace(model, open_goals=(model.target,)), replace(model, root_index=None)):
        assert project(old, changed) == old
    order, = [s for s in model.steps if s.inference_rule is not None
              and s.inference_rule.name == projection.ORDER_RULE]
    _, double = order.premises
    eq, image = double.premises
    prior, injection = image.premises
    seq, = injection.premises
    for leaf in (seq, eq, prior):
        index, = [i for i,s in enumerate(model.steps) if s is leaf]
        numbers = list(model.step_citation_numbers)
        numbers[index] = ()
        assert project(old, replace(model, step_citation_numbers=tuple(numbers))) == old
    for inferred in (injection, image, double, order):
        index, = [i for i,s in enumerate(model.steps) if s is inferred]
        numbers = list(model.step_citation_numbers)
        numbers[index] = (1,)
        assert project(old, replace(model, step_citation_numbers=tuple(numbers))) == old


def test_n6_existing_renderer_unchanged():
    _, _, result, model, view = capture_model(6, 7)
    output = render_model_backed_narrative_markdown(result, model).splitlines()
    assert projection.project_concise_full_order_chain(output, model) == output
    assert any('は単射なので' in line for line in output)
    assert any(r"\operatorname{ord}(\sigma'')=4" in line for line in output)
````
