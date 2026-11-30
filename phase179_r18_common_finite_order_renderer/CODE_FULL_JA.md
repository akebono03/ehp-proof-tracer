# Phase 179 R18R1 — 実装コード全文

R18 の修正版。既存3関数の全文と import は DryRun で照合済み Git Blob から生成する。今回の追加修正は部分証明の表示優先順位のみ。

## __init__.py

```python
"""Phase 179 R18: common finite-order display projection."""
```

## apply.py

```python
"""Patch only the three reviewed common display functions; emit full files."""
import ast
from pathlib import Path

from phase179_r17_cited_short_exact_nonzero_public.apply import (
    blob, function_span, git, gt, normalize, replace_anchor, require,
)

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = 'd6bfc61f18fd801cb5ab2a802ee415c0cdda0a61'
COMMON = 'web_group_proof_common.py'
TYPED = 'phase168_r3_27_typed_statement_projection.py'
MODEL = 'phase168_r3_5_model_renderer.py'
PINS = {
    COMMON: '6d42e2d5d74e009bc4f8c903f0f4014ba6a9c863',
    TYPED: '1a9793d74c9c2ecbe311e6d1bed95e3920e5b123',
    MODEL: '8e402644df3cef677522fc2c444abbcd881f8020',
    'phase168_r3_37c_reference_projection.py': '8461522daac6d4e31e8d6f3e4fbbff191b39f00a',
    'phase168_r3_3_proof_narrative_model.py': '6a298aae5f7cbc8ec1be5b02a931b6b7a72e9d52',
    'phase168_r3_12_body_binding.py': 'ad8797c141216e410e81bafae284507f7797c3e4',
    'phase168_r3_29_order_projection.py': 'b0eaf673fa0d36a31a6831b1297679b48453d8a8',
    'toda_human_readable_renderer.py': 'cebe266300f31ce50abba8065235a6646915088d',
    'toda_proof_narrative_renderer.py': 'fbbb4f664093466d0098f12b6ca97e9a6ab615bf',
    'phase171_r20r12_verified_cyclic_narrative/projection.py': '73babd53daf6ec088e12b723a905ba40523f8120',
    'phase171_r20r12_verified_cyclic_narrative/tests/test_projection.py': '512e67c66f5a36a30b40b06d974f537fd08ca6f7',
    'phase171_r20r13_eta_sentence_layout/projection.py': '58768a115c7a89cb524a07f5f441178b9fc10154',
    'phase171_r2j_r4_r5_short_exact_sequence/source.py': '6d3fea495910e836568d76309dcc91dc463ee001',
    'phase171_r2j_r4_r6_middle_cardinality/source.py': '5df4d3e247d1e3f9a578dd4fc9e7434c3d3f62eb',
    'phase171_r2j_r4_r7_nonzero_nu_order/source.py': '5862ffaa1cc4a6c1046bc153eb8893a75ced3e7a',
    'phase179_r14_cited_short_exact_cardinality_isolated/rule.py': '3dbac2561dcd449dc52da47287820dc4bb194725',
    'phase179_r16_cited_short_exact_nonzero_isolated/rule.py': '1f180c2ed7e77265a919007e9d4cf6d22b12a1d9',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py': 'aa9d2033606a8224639218eb56620170ed58c4f0',
    'phase179_r17_cited_short_exact_nonzero_public/apply.py': 'e514d2cdd07a5d12b58a1aed1d09f9a92b8ae16e',
    'phase179_r17_cited_short_exact_nonzero_public/provider.py': '61b6b176498740b0e95150139240c7416a4837e5',
    'phase179_r17_cited_short_exact_nonzero_public/historical.py': 'd3ac9d38be2ba5ff676b39eaf87df6476235119d',
    'phase179_r11_lemma513_public_completion/tests/test_public.py': 'f147907c27e4c96042a8cf11719a80baf77cb764',
    'phase179_r6r1_common_renderer_refinement/tests/test_display.py': '4b410b4ea6cd4459e979f968dfb082d7e702d9f7',
    'phase179_r6r1_common_renderer_refinement/projection.py': '6a2837989850459fa02ef8817ddb136ed4238732',
    'phase179_r3r1_hopf_reference_display/tests/test_display.py': '45434bffec72ad2b86c727d439c301a09c3c73bd',
    'phase165_r52_r9_shared_math.py': 'e4e18dacbea18a91dfc744a40aa5964f9c68beb9',
    'phase165_r52_r3_web_adapter.py': 'dda215780c0468cf421592aff86c79b1f5482eed',
    'phase165_r3_recursive_search.py': '34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'phase168_r3_41p13_trust_boundary/verification.py': '547464846ce574d227092a4aacb895d2e2dfefca',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase178_r1_k6_source_first_audit/audit.py': '4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py': 'd1837d266f4a288dacc7ccbfa70671f537600b76',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json': '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'data/HyoujiGen.csv': '26f33db0c83ba7f151433583fe861598399cbe6a',
}
NAMES = {
    COMMON: '_group_proof_statement_latex',
    TYPED: 'typed_sentence',
    MODEL: 'render_model_backed_narrative_markdown',
}
COMMON_ANCHOR = '  from map_property_rules import ImageZeroStatement\n\n  if isinstance(statement, ImageZeroStatement):'
COMMON_REPLACEMENT = '''  from map_property_rules import ImageZeroStatement

  # Phase 179 R18: common finite-order statement display, including open goals.
  from phase179_r18_common_finite_order_renderer.projection import finite_statement_latex
  finite_latex = finite_statement_latex(statement)
  if finite_latex is not None:
    return finite_latex, None

  if isinstance(statement, ImageZeroStatement):'''
TYPED_ANCHOR = '''def typed_sentence(statement, step):
    from phase178_r17r3_common_renderer.projection import finite_cyclic_quotient_reason'''
TYPED_REPLACEMENT = '''def typed_sentence(statement, step):
    from phase179_r18_common_finite_order_renderer.projection import finite_statement_sentence
    finite_sentence = finite_statement_sentence(statement, step)
    if finite_sentence is not None:
        return finite_sentence
    from phase178_r17r3_common_renderer.projection import finite_cyclic_quotient_reason'''
MODEL_ANCHOR = '    order_summary = verified_order_four_summary(model) if not incomplete else None'
MODEL_REPLACEMENT = '''    order_summary = verified_order_four_summary(model) if not incomplete else None
    from phase179_r18_common_finite_order_renderer.projection import (
        legacy_summary_covered_ids, finite_statement_sentence,
    )
    covered_order_steps = legacy_summary_covered_ids(model, order_summary)'''
BODY_ANCHOR = '''        step = model.steps[index]
        statement = step.conclusion
        if not incomplete:'''
BODY_REPLACEMENT = '''        step = model.steps[index]
        statement = step.conclusion
        # The existing verified Phase 171 summary covers these exact nodes.
        if id(step) in covered_order_steps:
            continue
        if not incomplete:'''

PARTIAL_ANCHOR = '''        if incomplete:
            body_line = body_by_step.get(index)
            if isinstance(statement, str):
                statement_text = statement
            elif body_line is not None:
                statement_text = f"${body_line.statement_latex}$"'''
PARTIAL_REPLACEMENT = '''        if incomplete:
            body_line = body_by_step.get(index)
            # R18R1: prefer the checked finite-order sentence for accepted
            # steps. Other statements retain the existing display priority.
            finite_sentence = finite_statement_sentence(statement, step)
            if isinstance(statement, str):
                statement_text = statement
            elif finite_sentence is not None:
                statement_text = finite_sentence
            elif body_line is not None:
                statement_text = f"${body_line.statement_latex}$"'''


def planned_text(path, source):
    if path not in NAMES:
        raise ValueError('UNEXPECTED_REPLACEMENT_PATH:'+path)
    begin, end = function_span(source, NAMES[path])
    require('phase179_r18_common_finite_order_renderer.projection' not in source[begin:end],
            'DISPLAY_HOOK_ALREADY_PRESENT:'+path)
    if path == COMMON:
        updated = replace_anchor(source, NAMES[path], COMMON_ANCHOR, COMMON_REPLACEMENT)
    elif path == TYPED:
        updated = replace_anchor(source, NAMES[path], TYPED_ANCHOR, TYPED_REPLACEMENT)
    elif path == MODEL:
        updated = replace_anchor(source, NAMES[path], MODEL_ANCHOR, MODEL_REPLACEMENT)
        updated = replace_anchor(updated, NAMES[path], BODY_ANCHOR, BODY_REPLACEMENT)
        updated = replace_anchor(updated, NAMES[path], PARTIAL_ANCHOR, PARTIAL_REPLACEMENT)
    else:
        raise ValueError('UNEXPECTED_REPLACEMENT_PATH:'+path)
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
        require(blob(committed) == PINS[path], 'COMMITTED_BLOB_CHANGED:'+path)
        require(normalize(raw) == normalize(committed), 'UNREVIEWED_WORKTREE_BYTES:'+path)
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
    sections = ['# Phase 179 R18 — 完全な置換コード\n']
    for path, (_, raw) in changes.items():
        output = full/path
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(raw)
        source = normalize(raw).decode('utf-8')
        imports = [ast.get_source_segment(source,n) for n in ast.parse(source).body
                   if isinstance(n, (ast.Import, ast.ImportFrom))]
        sections.append('## '+path+' — import 全文\n\n```python\n'+'\n'.join(imports)+'\n```\n')
        begin, end = function_span(source, NAMES[path])
        sections.append('## '+NAMES[path]+'\n\n```python\n'+source[begin:end].rstrip('\n')+'\n```\n')
    for path in sorted((ROOT/PACKAGE).rglob('*.py')):
        sections.append('## '+path.relative_to(ROOT).as_posix()+'\n\n```python\n'+path.read_text(encoding='utf-8').rstrip('\n')+'\n```\n')
    (folder/'CODE_FULL_JA.md').write_text('\n'.join(sections), encoding='utf-8')
```

## audit.py

```python
"""Apply only R18 display hooks; compare real public search before/after."""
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
    'phase171_r20r12_verified_cyclic_narrative/tests/test_projection.py',
    'phase179_r3r1_hopf_reference_display/tests/test_display.py',
    'phase179_r6r1_common_renderer_refinement/tests/test_display.py',
    'phase179_r11_lemma513_public_completion/tests/test_public.py',
    'phase179_r17_cited_short_exact_nonzero_public/tests/test_public.py',
)
CASES = ('n6_complete', 'n6_historical_partial', 'n5_regression')


def emit(key, value):
    print('PHASE179_R18_'+key+'='+str(value), flush=True)


def store(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def preflight():
    require(Path(gt('rev-parse', '--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch','--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD') == gt('rev-parse','origin/develop') == HEAD,
            'REVIEWED_R17_HEAD_REQUIRED:'+HEAD)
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
    from .tests.test_display import capture_model, citation_identity, math_values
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
        # Trace statements may gain TeX; the number, roles and rules may not change.
        require(len(old['view_steps'])==len(new['view_steps']), 'VIEW_STEP_COUNT_CHANGED:'+case)
        for prior, current in zip(old['view_steps'],new['view_steps']):
            require(prior[0]==current[0] and prior[3:]==current[3:], 'VIEW_STEP_ROLE_CHANGED:'+case)
            if prior[2] not in ('EHPShortExactSequence','FiniteGroupCardinality','NonZeroGroupElement','FiniteElementOrder'):
                require(prior==current,'UNRELATED_VIEW_STEP_CHANGED:'+case)
        if case == 'n5_regression':
            require(old==new,'R11_RENDERER_REGRESSION')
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
    report={'gate':'FAIL_PHASE179_R18','dry_run':args.dry_run,'head':HEAD,'full_pytest':'NOT_RUN'}
    changes={}
    applied=[]
    try:
        preflight()
        changes=plan()
        write_full_code(changes,folder)
        emit('FULL_CODE',folder/'CODE_FULL_JA.md')
        emit('FULL_REPLACEMENTS',folder/'full')
        if args.dry_run:
            report['gate']='PASS_PHASE179_R18_DRYRUN'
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
            report['gate']='PASS_PHASE179_R18_COMMON_FINITE_ORDER_RENDERER'
            emit('SHORT_EXACT_REFERENCE_AND_BODY','VERIFIED')
            emit('CARDINALITY_NONZERO_ORDER_DISPLAY','VERIFIED')
            emit('PARTIAL_GOAL_MATH','VERIFIED')
            emit('NEW_MATH_RULES',0)
            emit('NEW_GIVEN_COUNT',0)
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R18',error=repr(exc),traceback=traceback.format_exc())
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
"""Render typed finite-order claims and checked reasons without changing proofs.

Formatting a statement does not certify it. The common Model distinguishes
GIVEN, INFERENCE and unresolved goals. Explanatory reasons only consume the
actual parents of an existing replayable inference; no provider is called.
"""
from expression import Expression, HomotopyElement, MapApplication, Suspension
from homotopy_groups import TodaPrimaryGroup, TodaSuspensionMap, TodaHopfInvariantMap
from map_facts import EHP_E_MAP
from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence
from phase171_r2j_r4_r6_middle_cardinality.source import (
    FiniteGroupCardinality, cardinality_from_short_exact,
)
from phase171_r2j_r4_r7_nonzero_nu_order.source import (
    FiniteElementOrder, NonZeroGroupElement, nonzero_cyclic_generator_image,
    nonzero_double_from_equality, order_four_from_nonzero_double,
)
from phase179_r14_cited_short_exact_cardinality_isolated.rule import RULE_NAME as CITED_CARDINALITY
from phase179_r16_cited_short_exact_nonzero_isolated.rule import (
    DOUBLE_RULE, IMAGE_RULE, image_from_equality, valid_image,
)
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule
from toda_human_readable_renderer import render_toda_expression_latex

CARDINALITY_RULES = (
    'finite middle-group cardinality from short exact sequence', CITED_CARDINALITY,
)
IMAGE_RULES = ('injective map preserves nonzero finite-cyclic generator', IMAGE_RULE)
DOUBLE_RULES = ('typed equality transfers nonzeroness to double', DOUBLE_RULE)
ORDER_RULE = 'finite order-four group and nonzero double imply order-four element'


def finite_group_tex(group):
    """Use the common typed group formatter, not presentation names."""
    from phase168_r3_27_typed_statement_projection import group_tex

    if (type(group) is not TodaPrimaryGroup or type(group.group_dimension) is not int
            or type(group.sphere_dimension) is not int or group.sphere_dimension < 1
            or group.group_dimension < 1):
        return None
    return group_tex(group)


def finite_element_tex(element):
    """Use the common expression formatter; E(x) and Ex share display notation
    for atomic typed generators only. Keep parentheses for composite images.
    """
    if not isinstance(element, Expression):
        return None
    if (type(element) is MapApplication and element.map == EHP_E_MAP
            and type(element.expression) is HomotopyElement):
        element = Suspension(element.expression)
    try:
        return render_toda_expression_latex(element) or None
    except (TypeError, ValueError, AttributeError):
        return None


def short_exact_latex(statement):
    """Render the literal five terms and the two typed maps, not a new claim."""
    if type(statement) is not EHPShortExactSequence:
        return None
    a, b, c = statement.source_group, statement.middle_group, statement.target_group
    left, middle, right = (finite_group_tex(group) for group in (a, b, c))
    if any(value is None for value in (left, middle, right)):
        return None
    if (type(statement.injection) is not TodaSuspensionMap
            or type(statement.projection) is not TodaHopfInvariantMap
            or statement.injection != TodaSuspensionMap(a, b)
            or statement.projection != TodaHopfInvariantMap(b, c)
            or a.sphere_dimension < 2
            or b != TodaPrimaryGroup(a.group_dimension + 1, a.sphere_dimension + 1)
            or c != TodaPrimaryGroup(b.group_dimension, 2 * b.sphere_dimension - 1)):
        return None
    return (rf'0\longrightarrow {left}\xrightarrow{{E}}{middle}'
            rf'\xrightarrow{{H}}{right}\longrightarrow 0')


def finite_statement_latex(statement):
    """One shared formatter for Reference, ProofStep and open-goal displays."""
    if type(statement) is EHPShortExactSequence:
        return short_exact_latex(statement)
    if type(statement) not in (FiniteGroupCardinality, NonZeroGroupElement, FiniteElementOrder):
        return None
    group = finite_group_tex(statement.group)
    if group is None:
        return None
    if type(statement) in (FiniteGroupCardinality, FiniteElementOrder):
        if type(statement.order) is not int or statement.order < 1:
            return None
    if type(statement) is FiniteGroupCardinality:
        return f'|{group}|={statement.order}'
    element = finite_element_tex(statement.element)
    if element is None:
        return None
    if type(statement) is NonZeroGroupElement:
        return rf'{element}\neq0'
    return rf'\operatorname{{ord}}({element})={statement.order}'


def replayable_inference(statement, step):
    """Check that the actual premise tuple replays the named inference.

    This is a local display guard, not a replacement for the Web trust gate.
    """
    if (not isinstance(step, ProofStep) or step.rule is not ProofRule.INFERENCE
            or step.conclusion != statement or step.inference_rule is None
            or not step.premises
            or any(not isinstance(parent, ProofStep) for parent in step.premises)):
        return False
    try:
        return any(
            len(match.premises) == len(step.premises)
            and all(a is b for a, b in zip(match.premises, step.premises))
            and apply_inference_match(match).conclusion == statement
            for match in find_inference_matches_for_rule(step.inference_rule, step.premises)
        )
    except (TypeError, ValueError, AttributeError, IndexError, KeyError):
        return False


def finite_statement_sentence(statement, step):
    """Project known claim types; enrich only from their real checked parents."""
    latex = finite_statement_latex(statement)
    if latex is None:
        return None
    if type(statement) is EHPShortExactSequence:
        return f'${latex}$ は短完全列.'
    plain = f'${latex}$.'
    if not replayable_inference(statement, step):
        return plain
    name = step.inference_rule.name
    parents = tuple(parent.conclusion for parent in step.premises)
    if (type(statement) is FiniteGroupCardinality and name in CARDINALITY_RULES
            and len(parents) == 3 and cardinality_from_short_exact(*parents) == statement):
        left, sequence, right = parents
        if short_exact_latex(sequence) is not None:
            group = finite_group_tex(statement.group)
            return (rf'短完全列より, $|{group}|={left.rhs.order}'
                    rf'\cdot{right.rhs.order}={statement.order}$.')
    if type(statement) is NonZeroGroupElement and len(parents) == 2:
        first, second = parents
        if name in IMAGE_RULES:
            valid = (valid_image(statement, first, second) if name == IMAGE_RULE
                     else nonzero_cyclic_generator_image(first, second, statement.element) == statement)
            if valid:
                return f'生成元は非零であり, 単射性より, ${latex}$.'
        if name in DOUBLE_RULES and type(second) is NonZeroGroupElement:
            valid = (image_from_equality(statement, first) == second
                     if name == DOUBLE_RULE else nonzero_double_from_equality(first, second) == statement)
            if valid:
                lhs = finite_element_tex(statement.element)
                rhs = finite_element_tex(second.element)
                if lhs is not None and rhs is not None:
                    return rf'これより, ${lhs}={rhs}\neq0$.'
    if (type(statement) is FiniteElementOrder and name == ORDER_RULE
            and len(parents) == 2 and order_four_from_nonzero_double(*parents) == statement):
        return (f'元の位数は群の位数を割り, 二倍元が非零なので, ${latex}$.')
    return plain


def legacy_summary_covered_ids(model, order_summary):
    """The old verified summary already covers these exact ancestor objects.

    Only use the legacy summary after its original full-chain checker returned
    a paragraph. Unrelated nodes of the same types must not be hidden.
    """
    if order_summary is None:
        return frozenset()
    root = model.steps[model.root_index]
    structure = root.premises[0] if len(root.premises) == 1 else root
    cardinality, order = structure.premises
    sequence = cardinality.premises[1]
    double = order.premises[1]
    image = double.premises[1]
    return frozenset(id(step) for step in (cardinality, sequence, order, double, image))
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
    $arguments = @('-B', '-m', 'phase179_r18_common_finite_order_renderer.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```

## tests/test_apply.py

```python
"""Test exact anchor replacement and rejection without importing the math stack."""
import pytest

from phase179_r18_common_finite_order_renderer import apply


@pytest.mark.parametrize('path, source, replacements', (
    (apply.COMMON, 'def _group_proof_statement_latex(statement):\n'+apply.COMMON_ANCHOR+'\n    return None\n  return None\n',
     ((apply.COMMON_ANCHOR, apply.COMMON_REPLACEMENT),)),
    (apply.TYPED, apply.TYPED_ANCHOR+'\n    return None\n',
     ((apply.TYPED_ANCHOR, apply.TYPED_REPLACEMENT),)),
    (apply.MODEL, 'def render_model_backed_narrative_markdown(result, model):\n'+apply.MODEL_ANCHOR+'\n    for index in order:\n'+apply.BODY_ANCHOR+'\n            pass\n'+apply.PARTIAL_ANCHOR+'\n    return None\n',
     ((apply.MODEL_ANCHOR, apply.MODEL_REPLACEMENT), (apply.BODY_ANCHOR, apply.BODY_REPLACEMENT),
      (apply.PARTIAL_ANCHOR, apply.PARTIAL_REPLACEMENT))),
))
def test_exact_scoped_patch(path, source, replacements):
    source = 'import sys\n\n'+source+'\ndef untouched():\n    return 1\n'
    expected = source
    for old,new in replacements:
        expected = expected.replace(old,new)
    assert apply.planned_text(path, source) == expected
    with pytest.raises(RuntimeError):
        apply.planned_text(path, source.replace(replacements[0][0], replacements[0][1]))


def test_reject_unexpected_path():
    with pytest.raises(ValueError):
        apply.planned_text('unrelated.py', 'pass\n')
```

## tests/test_display.py

```python
"""Exercise common statement display and the actual trusted public Model."""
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


def capture_model(n, k):
    """Capture the exact result/Model/View used by the canonical public path."""
    import phase165_r52_r3_web_adapter as adapter

    captures = []
    real = adapter.build_partial_web_group_proof_view

    def record(result, **kwargs):
        view = real(result, **kwargs)
        captures.append((result, kwargs.get('narrative_model'), view))
        return view

    with patch.object(adapter, 'build_partial_web_group_proof_view', record):
        row, context, result = capture_public_result(n, k)
    assert len(captures) == 1
    view_result, model, view = captures[0]
    assert model is not None
    # The public entry can replace the result to mark its structure known.
    # Its accepted ProofSteps must still be precisely the search's objects.
    assert (view_result.target, view_result.conclusion, view_result.status, view_result.open_goals) == (
        result.target, result.conclusion, result.status, result.open_goals)
    assert len(view_result.proven_steps) == len(result.proven_steps)
    assert all(a is b for a,b in zip(view_result.proven_steps, result.proven_steps))
    return row, context, view_result, model, view


def citation_identity(model):
    return tuple((citation.number, citation.reference.locator, citation.reference.label,
                  citation.step_indices, citation.assertion_ids, citation.reference_ids)
                 for citation in model.citations)


def math_values(lines):
    return tuple(segment.value for line in lines for segment in line.segments
                 if segment.kind in ('inline_math', 'display_math'))


def proof_regions(view):
    index = next(i for i, line in enumerate(view.rendered_lines) if line.kind == 'separator')
    return view.rendered_lines[:index], view.rendered_lines[index+1:]


@pytest.fixture(scope='module')
def completed():
    return capture_model(6, 7)


def test_common_types_and_exact_reason_guards(case):
    active, target, prior, seq, eq, double, image, injection = case
    options, steps = replay(case)
    card = FiniteGroupCardinality(target.lhs, target.rhs.order)
    order = FiniteElementOrder(target.lhs, target.rhs.generator, target.rhs.order)
    for statement in (seq.conclusion, card, order, double, image):
        latex = finite_statement_latex(statement)
        assert latex and _group_proof_statement_latex(statement) == (latex, None)
        assert latex in typed_sentence(statement, None)
    assert short_exact_latex(replace(seq.conclusion, injection=seq.conclusion.projection)) is None
    assert finite_statement_latex(replace(card, order=True)) is None
    assert finite_statement_latex(replace(order, order=0)) is None
    assert finite_statement_latex(replace(double, element=object())) is None
    assert finite_statement_latex(object()) is None
    for step in steps[1:]:
        statement = step.conclusion
        plain = '$'+finite_statement_latex(statement)+'$.'
        assert replayable_inference(statement, step)
        assert finite_statement_sentence(statement, step) != plain
        for forged in (ProofStep(statement, (), ProofRule.INFERENCE),
                       replace(step, rule=ProofRule.GIVEN),
                       replace(step, premises=step.premises[:-1]),
                       replace(step, premises=(replace(step.premises[0], note='forged'),)+step.premises[1:])):
            assert finite_statement_sentence(statement, forged) == plain
    assert legacy_summary_covered_ids(None, None) == frozenset()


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
    assert '短完全列より' in output and '二倍元が非零' in output
    assert (model.steps, model.citations, model.step_citation_numbers) == (steps, citations, numbers)
    assert all(a is b for a,b in zip(model.steps, steps))
    print('PHASE179_R18_SHORT_EXACT_REFERENCE_AND_BODY=VERIFIED')
    print('PHASE179_R18_CARDINALITY_NONZERO_ORDER_DISPLAY=VERIFIED')
    print(output)


def test_historical_partial_shows_math_without_claiming_pending_goals():
    with without_r16_public_connection():
        row, context, result, model, view = capture_model(6, 7)
    assert row['status'] == 'partial' and row['open_goal_count'] == 5
    assert row['proven_step_count'] == 4 and not row['trust_verified']
    output = render_model_backed_narrative_markdown(result, model)
    observed, pending = output.split('## 未解決 Goal', 1)
    assert '部分証明・未完成' in observed
    assert r'|\pi_{13}^{6}|=2\cdot2=4' in observed
    card, = [step for step in model.steps if isinstance(step.conclusion, FiniteGroupCardinality)]
    assert card.rule is ProofRule.INFERENCE and replayable_inference(card.conclusion, card)
    sentence = finite_statement_sentence(card.conclusion, card)
    assert sentence is not None and sentence.startswith('短完全列より, ')
    assert '- 推論: '+sentence in observed
    assert r'|\pi_{13}^{6}|=2\cdot2=4' not in pending
    assert r"2\sigma''\neq0" not in observed
    for goal in result.open_goals:
        if isinstance(goal, (NonZeroGroupElement, FiniteElementOrder)):
            assert finite_statement_latex(goal) in pending
    assert '数式表示未対応' not in pending
    assert '未解決 Goal は証明済みの結論ではありません' in pending
    print('PHASE179_R18_PARTIAL_GOAL_MATH=VERIFIED')


def test_legacy_summary_covers_only_its_actual_ancestors():
    from types import SimpleNamespace
    from phase171_r2j_r4_r8_cyclic_structure.audit import build_cyclic_pi63_proof
    from phase171_r20r12_verified_cyclic_narrative.projection import verified_order_four_summary
    from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence

    root, ancestors, report = build_cyclic_pi63_proof()
    assert report['pi63_cyclic_group_proven'] is True
    model = SimpleNamespace(steps=ancestors, root_index=next(i for i,s in enumerate(ancestors) if s is root))
    summary = verified_order_four_summary(model)
    assert summary is not None
    covered = legacy_summary_covered_ids(model, summary)
    assert len(covered) == 5 and id(root) not in covered
    nodes = [step for step in ancestors if id(step) in covered]
    assert len(nodes) == 5
    types = [type(step.conclusion) for step in nodes]
    assert types.count(EHPShortExactSequence) == types.count(FiniteGroupCardinality) == types.count(FiniteElementOrder) == 1
    assert types.count(NonZeroGroupElement) == 2
    extra = replace(nodes[0], note='other node')
    extended = SimpleNamespace(steps=ancestors+(extra,), root_index=model.root_index)
    assert legacy_summary_covered_ids(extended, summary) == covered
    assert id(extra) not in covered
```
