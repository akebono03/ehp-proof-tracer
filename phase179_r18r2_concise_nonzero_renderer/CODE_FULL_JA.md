# Phase 179 R18R2 — 実装コード全文

既存の大きな共通 Renderer 関数は DryRun で照合済み Git Blob から全文を出力する。既存テストの置換後の全文と新規ファイルは以下。

## phase179_r18_common_finite_order_renderer/tests/test_display.py — import 全文

```python
from dataclasses import replace
from unittest.mock import patch
import pytest
from phase168_r3_27_typed_statement_projection import typed_sentence
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase171_r2j_r4_r6_middle_cardinality.source import FiniteGroupCardinality
from phase171_r2j_r4_r7_nonzero_nu_order.source import FiniteElementOrder, NonZeroGroupElement
from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME as CARD_RULE
from phase179_r16_cited_short_exact_nonzero_isolated.rule import IMAGE_RULE, DOUBLE_RULE
from phase179_r16_cited_short_exact_nonzero_isolated.tests.test_rule import case, public, replay
from phase179_r17_cited_short_exact_nonzero_public.historical import without_r16_public_connection
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import (
    capture_public_result, verify_completed_ancestry, ORDER_RULE,
)
from phase179_r18_common_finite_order_renderer.projection import (
    finite_statement_latex, finite_statement_sentence, finite_element_tex,
    legacy_summary_covered_ids, replayable_inference, short_exact_latex,
)
from proof import ProofRule, ProofStep
from web_group_proof_common import _group_proof_statement_latex
```

## test_actual_complete_web_math_and_citations

```python
def test_actual_complete_web_math_and_citations(completed):
    row, context, result, model, view = completed
    counts = verify_completed_ancestry(row, context, result)
    assert counts['root_ancestry_count'] == 11
    assert counts['given_count'] == 4 and counts['inference_count'] == 7
    assert len(model.steps) == 11 and len(model.citations) == 4
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    reference, body = proof_regions(view)
    ref_math, body_math = math_values(reference), math_values(body)

    def actual(name):
        step, = [s for s in steps if s.rule is ProofRule.INFERENCE and s.inference_rule.name == name]
        return step

    card, image, double, order = (actual(name) for name in (CARD_RULE, IMAGE_RULE, DOUBLE_RULE, ORDER_RULE))
    seq = card.premises[1]
    seq_tex = short_exact_latex(seq.conclusion)
    assert seq_tex in ref_math and seq_tex in body_math
    seq_index, = [i for i,s in enumerate(steps) if s is seq]
    number, = numbers[seq_index]
    cited = model.citations[number-1]
    assert cited.reference.locator == '(5.14)' and seq_index in cited.step_indices
    assert any(seq_tex in body for body in cited.statement_bodies)
    assert any(f'[R{number}]' in line.prefix for line in reference)
    expected = []
    for step in (card, image, double, order):
        sentence = finite_statement_sentence(step.conclusion, step)
        assert sentence is not None and sentence.count('$') == 2
        latex = sentence.split('$')[1]
        assert latex in body_math
        assert body_math.count(latex) == 1
        expected.append(latex)
    assert expected[0] == r'|\pi_{13}^{6}|=2\cdot2=4'
    assert expected[1] == r"E\sigma'''\neq0"
    assert expected[2] == r"2\sigma''=E\sigma'''\neq0"
    assert expected[3] == r"\operatorname{ord}(\sigma'')=4"
    positions = [body_math.index(latex) for latex in expected]
    assert positions == sorted(positions)
    root_latex, _ = _group_proof_statement_latex(result.conclusion)
    assert body_math[-1] == root_latex and positions[-1] < len(body_math)-1
    output = render_model_backed_narrative_markdown(result, model)
    assert output.rstrip().endswith('□')
    assert '数式表示未対応' not in output
    assert '短完全列より' in output
    assert f'よって, ${expected[3]}$.' in output
    assert any(' は単射なので, $'+expected[1]+'$.' in line for line in output.splitlines())
    assert '生成元は非零であり' not in output and '二倍元が非零なので' not in output
    assert (model.steps, model.citations, model.step_citation_numbers) == (steps, citations, numbers)
    assert all(a is b for a,b in zip(model.steps, steps))
    print('PHASE179_R18_SHORT_EXACT_REFERENCE_AND_BODY=VERIFIED')
    print('PHASE179_R18_CARDINALITY_NONZERO_ORDER_DISPLAY=VERIFIED')
    print(output)
```

## __init__.py

```python
"""Phase 179 R18R2: concise verified nonzero-chain display."""
```

## apply.py

```python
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
```

## audit.py

```python
"""Apply only R18R2 display hook; compare real public search before/after."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

from .apply import HEAD, NAMES, PACKAGE, ROOT, git, gt, plan, require, verify_pins, write_full_code

TESTS = (
    PACKAGE+'/tests/test_apply.py',
    PACKAGE+'/tests/test_display.py',
    'phase179_r18_common_finite_order_renderer/tests/test_display.py',
    'phase171_r20r12_verified_cyclic_narrative/tests/test_projection.py',
    'phase179_r3r1_hopf_reference_display/tests/test_display.py',
    'phase179_r6r1_common_renderer_refinement/tests/test_display.py',
    'phase179_r11_lemma513_public_completion/tests/test_public.py',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py',
)
CASES = ('n6_complete', 'n6_historical_partial', 'n5_regression')


def emit(key, value):
    print('PHASE179_R18R2_'+key+'='+str(value), flush=True)


def store(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def preflight():
    require(Path(gt('rev-parse', '--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch','--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD') == gt('rev-parse','origin/develop') == HEAD,
            'REVIEWED_R18_HEAD_REQUIRED:'+HEAD)
    require(not git('status','--porcelain','--untracked-files=no'), 'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked = [os.fsdecode(p) for p in git('ls-files','--others','--exclude-standard','-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked), 'UNRELATED_UNTRACKED_FILES')
    verify_pins()
    for path in (ROOT/PACKAGE).rglob('*.py'):
        compile(path.read_bytes(), str(path), 'exec')
    require(all((ROOT/p).is_file() for p in TESTS), 'FOCUSED_TEST_MISSING')
    git('diff','--check')
    emit('HEAD',HEAD)
    emit('SOURCE_PINS','VERIFIED')


def worker(case, output):
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from phase179_r17_cited_short_exact_nonzero_public.historical import without_r16_public_connection
    from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import verify_completed_ancestry
    from phase179_r18_common_finite_order_renderer.tests.test_display import capture_model, citation_identity, math_values
    from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown

    if case == 'n6_historical_partial':
        with without_r16_public_connection():
            row, context, result, model, view = capture_model(6, 7)
        require(row['status']=='partial' and row['open_goal_count']==5
                and row['proven_step_count']==4 and not row['trust_verified'], 'HISTORICAL_FRONTIER_CHANGED')
        counts = None
    else:
        n = 6 if case == 'n6_complete' else 5
        row, context, result, model, view = capture_model(n, 7)
        require(row['status']=='complete' and row['trust_verified'] and row['open_goal_count']==0,
                'COMPLETE_PROOF_CHANGED:'+case)
        counts = verify_completed_ancestry(row, context, result) if n == 6 else None
        if counts is not None:
            require(counts['root_ancestry_count']==11 and counts['given_count']==4
                    and counts['inference_count']==7, 'R17_ROOT_COUNTS_CHANGED')
    require(row['target_given_count']==0,'TARGET_GIVEN_PRESENT')
    data = {
        'search': row, 'root_counts': counts,
        'citation_identity': citation_identity(model),
        'step_citation_numbers': model.step_citation_numbers,
        'citation_bodies': tuple(c.statement_bodies for c in model.citations),
        'markdown': render_model_backed_narrative_markdown(result, model),
        'math_values': math_values(view.rendered_lines),
        'view_conclusion': view.conclusion_latex,
        'view_steps': [(s.depth,s.statement_latex,s.fallback_type_name,s.rule_name,s.role_name)
                       for s in view.steps],
    }
    store(output, data)
    return 0


def observe(folder, label):
    rows = {}
    for case in CASES:
        path = folder/(label+'_'+case+'.json')
        emit('OBSERVE',label+':'+case)
        command = [sys.executable,'-B','-m',PACKAGE+'.audit','--worker',case,'--output',str(path)]
        subprocess.run(command,cwd=ROOT,check=True,timeout=300)
        rows[case] = json.loads(path.read_text(encoding='utf-8'))
    return rows


def verify_delta(before, after):
    for case in CASES:
        old, new = before[case], after[case]
        a, b = old['search'], new['search']
        require(set(a)==set(b),'SEARCH_KEYS_CHANGED:'+case)
        for key in a:
            if key != 'rendered_lines':
                require(a[key]==b[key], 'SEARCH_CHANGED:'+case+':'+key)
        for key in ('root_counts','citation_identity','step_citation_numbers','view_conclusion'):
            require(old[key]==new[key],'MODEL_IDENTITY_CHANGED:'+case+':'+key)
        for key in ('view_steps','citation_bodies','math_values'):
            require(old[key]==new[key], 'DISPLAY_MATH_OR_REFERENCE_CHANGED:'+case+':'+key)
        if case != 'n6_complete':
            require(old==new,'UNRELATED_RENDERER_CHANGED:'+case)
        else:
            require(old['markdown']!=new['markdown'],'EXPECTED_DISPLAY_CHANGE_MISSING:'+case)
    emit('PROOF_TREES_AND_SEARCH_ORDER','UNCHANGED')
    emit('CITATION_IDENTITIES_AND_NUMBERS','UNCHANGED')
    emit('R11_PROOF_AND_RENDERER','UNCHANGED')
    row = after['n6_complete']['search']
    for key in ('status','web_key','trust_verified','open_goal_count','target_given_count',
                'proven_step_count','model_citation_count'):
        emit(key.upper(),row[key])
    for line in row['rendered_lines']:
        emit('WEB_LINE',line)
    print(after['n6_complete']['markdown'],flush=True)
    print(after['n6_historical_partial']['markdown'],flush=True)


def run_focused(folder):
    records=[]
    for index,path in enumerate(TESTS,1):
        emit('TEST_GROUP',path)
        command=[sys.executable,'-B','-m','phase176_r3r46r1_prior_group_availability.pytest_runner',path]
        log=folder/('focused_%02d.txt'%index)
        with log.open('w',encoding='utf-8') as stream:
            proc=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=300)
        print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
        records.append({'test':path,'exit_code':proc.returncode,'log':str(log)})
        require(proc.returncode==0,'FOCUSED_PYTEST_FAILED:'+path)
    return records


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--worker',choices=CASES)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    if args.worker is not None:
        require(args.output is not None,'OUTPUT_REQUIRED')
        return worker(args.worker,args.output)
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'gate':'FAIL_PHASE179_R18R2','dry_run':args.dry_run,'head':HEAD,'full_pytest':'NOT_RUN'}
    changes={}
    applied=[]
    try:
        preflight()
        changes=plan()
        write_full_code(changes,folder)
        emit('FULL_CODE',folder/'CODE_FULL_JA.md')
        emit('FULL_REPLACEMENTS',folder/'full')
        if args.dry_run:
            report['gate']='PASS_PHASE179_R18R2_DRYRUN'
        else:
            before=observe(folder,'before')
            for path,(raw,updated) in changes.items():
                require((ROOT/path).read_bytes()==raw,'WORKTREE_CHANGED_BEFORE_APPLY:'+path)
                applied.append(path)
                (ROOT/path).write_bytes(updated)
            git('diff','--check')
            report['focused']=run_focused(folder)
            after=observe(folder,'after')
            verify_delta(before,after)
            report['search_before']=before
            report['search_after']=after
            require(set(gt('diff','--name-only').splitlines())==set(NAMES),'UNEXPECTED_TRACKED_CHANGE')
            require(not git('diff','--cached','--name-only'),'UNEXPECTED_STAGED_CHANGE')
            require(all((ROOT/path).read_bytes()==updated for path,(_,updated) in changes.items()),'VALIDATION_CHANGED_FILES')
            git('diff','--check')
            report['gate']='PASS_PHASE179_R18R2_CONCISE_NONZERO_RENDERER'
            emit('THREE_SENTENCES','VERIFIED')
            emit('ALL_MATH_AND_REFERENCE_BODIES','UNCHANGED')
            emit('PARTIAL_RENDERER','UNCHANGED')
            emit('NEW_MATH_RULES',0)
            emit('NEW_GIVEN_COUNT',0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R18R2',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
        restored=[]
        for path in reversed(applied):
            raw,updated=changes[path]
            if (ROOT/path).read_bytes()==updated:
                (ROOT/path).write_bytes(raw)
                restored.append(path)
            else:
                emit('MANUAL_REVIEW_REQUIRED',path)
        report['restored']=restored
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
```

## projection.py

```python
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
    """Keep the displayed equations and citation, replacing only four adjacent lines.

    The complete model must contain the exact inference ancestry. No group
    coordinates, generator names or source numbers are hard-coded.
    """
    if (model.status is not ProofSearchStatus.COMPLETE or model.open_goals
            or model.root_index is None or lines.count('証明') != 1):
        return lines
    try:
        scope = root_ancestor_step_indices(model.steps, model.root_index)
    except ValueError:
        return lines
    boundary = lines.index('証明')
    output = list(lines)

    def index_of(step):
        found = [i for i in scope if model.steps[i] is step]
        return found[0] if len(found) == 1 else None

    def checked(step, rule):
        return (index_of(step) is not None and step.rule is ProofRule.INFERENCE
                and step.inference_rule is not None and step.inference_rule.name == rule
                and replayable_inference(step.conclusion, step))

    def unique_body_position(sentence):
        found = [i for i in range(boundary+1, len(output)) if output[i] == sentence]
        return found[0] if len(found) == 1 else None

    for i in sorted(scope):
        order = model.steps[i]
        if (type(order.conclusion) is not FiniteElementOrder
                or not checked(order, ORDER_RULE) or len(order.premises) != 2):
            continue
        card, double = order.premises
        if not checked(double, DOUBLE_RULE) or len(double.premises) != 2:
            continue
        eq, image = double.premises
        if not checked(image, IMAGE_RULE) or len(image.premises) != 2:
            continue
        prior, injection = image.premises
        if not checked(injection, INJECTION_RULE) or len(injection.premises) != 1:
            continue
        seq, = injection.premises
        if any(index_of(s) is None for s in (card, eq, prior, seq)):
            continue
        if (seq.rule is not ProofRule.GIVEN or eq.rule is not ProofRule.GIVEN
                or not replayable_inference(card.conclusion, card)):
            continue
        # Preserve the injection's real direct source attribution.
        seq_index = index_of(seq)
        numbers = model.step_citation_numbers[seq_index]
        if not numbers or any(not any(c.number == n and seq_index in c.step_indices
                                     for c in model.citations) for n in numbers):
            continue
        # Do not discard any separately cited inference.
        if any(model.step_citation_numbers[index_of(s)] for s in (injection, image, double, order)):
            continue
        tags = ', '.join(f'[R{n}]' for n in numbers)
        map_sentence = map_property_sentence(injection.conclusion, injection)
        if map_sentence is None or not map_sentence.endswith(' は単射.'):
            continue
        map_line = tags+'より, '+map_sentence
        image_line = finite_statement_sentence(image.conclusion, image)
        double_line = finite_statement_sentence(double.conclusion, double)
        order_line = finite_statement_sentence(order.conclusion, order)
        card_line = finite_statement_sentence(card.conclusion, card)
        image_tex = finite_statement_latex(image.conclusion)
        order_tex = finite_statement_latex(order.conclusion)
        if any(s is None for s in (image_line, double_line, order_line, card_line, image_tex, order_tex)):
            continue
        old = (map_line, image_line, double_line, order_line)
        positions = tuple(unique_body_position(s) for s in old)
        card_pos = unique_body_position(card_line)
        if any(p is None for p in positions) or card_pos is None:
            continue
        if not card_pos < positions[0] or tuple(sorted(positions)) != positions:
            continue
        if len(set(positions)) != 4 or any(
                output[p] for a,b in zip(positions, positions[1:]) for p in range(a+1,b)):
            continue
        # The entire block remains in its original dependency order. Its two
        # mathematical segments on the merged line are unchanged.
        merged = map_line[:-1] + f'なので, ${image_tex}$.'
        output[positions[0]:positions[-1]+1] = [
            merged, '', double_line, '', f'よって, ${order_tex}$.',
        ]
    return output
```

## tests/test_apply.py

```python
import pytest

from phase179_r18r2_concise_nonzero_renderer import apply


@pytest.mark.parametrize('path, source, anchor, replacement', (
    (apply.MODEL, 'def render_model_backed_narrative_markdown(result, model):\n    if True:\n'+apply.MODEL_ANCHOR+'\n    return lines\n', apply.MODEL_ANCHOR, apply.MODEL_REPLACEMENT),
    (apply.HISTORICAL, 'def test_actual_complete_web_math_and_citations(completed):\n'+apply.TEST_ANCHOR+'\n', apply.TEST_ANCHOR, apply.TEST_REPLACEMENT),
))
def test_scoped_patch(path, source, anchor, replacement):
    source = 'import sys\n\n'+source+'\ndef untouched():\n    return 1\n'
    updated = apply.planned_text(path, source)
    assert updated == source.replace(anchor, replacement)
    with pytest.raises(RuntimeError):
        apply.planned_text(path, updated)
    with pytest.raises(RuntimeError):
        apply.planned_text(path, source.replace(anchor, ' ' * (len(anchor) - len(anchor.lstrip())) + 'pass'))
```

## tests/test_display.py

```python
"""Compare the actual verified model to its R18 rendering, not guessed prose."""
from dataclasses import replace
from unittest.mock import patch

import pytest

from phase165_r52_partial_proof import ProofSearchStatus
from phase168_r3_5_model_renderer import render_model_backed_narrative_markdown
from phase179_r18_common_finite_order_renderer.tests.test_display import capture_model, proof_regions, math_values
from phase179_r17_cited_short_exact_nonzero_public.tests.test_public import verify_completed_ancestry
from phase179_r18r2_concise_nonzero_renderer import projection


@pytest.fixture(scope='module')
def actual():
    row, context, result, model, view = capture_model(6,7)
    verify_completed_ancestry(row,context,result)
    with patch.object(projection,'project_concise_nonzero_chain',side_effect=lambda lines,model:lines):
        old = render_model_backed_narrative_markdown(result,model).splitlines()
    return result,model,view,old


def test_exact_three_lines_and_no_other_changes(actual):
    result,model,view,old = actual
    injection = r'[R2]より, $E: \pi_{12}^{5}\to \pi_{13}^{6}$ は単射.'
    image = r"生成元は非零であり, 単射性より, $E\sigma'''\neq0$."
    double = r"これより, $2\sigma''=E\sigma'''\neq0$."
    order = r"元の位数は群の位数を割り, 二倍元が非零なので, $\operatorname{ord}(\sigma'')=4$."
    merged = r"[R2]より, $E: \pi_{12}^{5}\to \pi_{13}^{6}$ は単射なので, $E\sigma'''\neq0$."
    short_order = r"よって, $\operatorname{ord}(\sigma'')=4$."
    pos = old.index(injection)
    assert old[pos:pos+7] == [injection,'',image,'',double,'',order]
    expected = old[:pos]+[merged,'',double,'',short_order]+old[pos+7:]
    steps, citations, numbers = model.steps, model.citations, model.step_citation_numbers
    output = render_model_backed_narrative_markdown(result,model).splitlines()
    assert output == expected
    assert projection.project_concise_nonzero_chain(output,model) == output
    assert (model.steps,model.citations,model.step_citation_numbers) == (steps,citations,numbers)
    assert all(a is b for a,b in zip(model.steps,steps))
    _,body = proof_regions(view)
    combined, = [line for line in body if 'は単射なので' in str(line.segments)]
    assert math_values((combined,)) == (r'E: \pi_{12}^{5}\to \pi_{13}^{6}',r"E\sigma'''\neq0")
    assert any(line.prefix == 'よって, ' and line.statement_latex == r"\operatorname{ord}(\sigma'')=4" for line in body)
    print('PHASE179_R18R2_THREE_SENTENCES=VERIFIED')


def test_fail_closed_for_missing_duplicate_or_separated_lines(actual):
    _,model,_,old = actual
    project = projection.project_concise_nonzero_chain
    assert project(old,replace(model,status=ProofSearchStatus.PARTIAL)) == old
    assert project(old,replace(model,open_goals=(model.target,))) == old
    pos = next(i for i,s in enumerate(old) if '生成元は非零であり' in s)
    for changed in (old[:pos]+old[pos+1:], old[:pos]+[old[pos],'']+old[pos:],
                    old[:pos]+['別の説明.','']+old[pos:]):
        assert project(changed,model) == changed
    # A missing root ancestor or missing source attribution cannot justify a merge.
    assert project(old,replace(model,root_index=None)) == old
    injection_index, = [i for i,s in enumerate(model.steps) if s.inference_rule is not None
                        and s.inference_rule.name == projection.INJECTION_RULE]
    leaf = model.steps[injection_index].premises[0]
    index, = [i for i,s in enumerate(model.steps) if s is leaf]
    numbers = list(model.step_citation_numbers)
    numbers[index] = ()
    assert project(old,replace(model,step_citation_numbers=tuple(numbers))) == old
```

## run.ps1

```powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $arguments = @('-B', '-m', 'phase179_r18r2_concise_nonzero_renderer.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```
