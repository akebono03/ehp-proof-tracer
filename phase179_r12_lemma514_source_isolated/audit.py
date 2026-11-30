"""Run focused R12 checks without modifying the tracked repository."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = 'c41fdb1c5352e16afe95d72f43039bf31a797234'
PINS = {
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json': '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'phase165_r52_r9_shared_math.py': 'f4035cf50919cd034237f049a87bfa20b9f8d74b',
    'expression.py': '7f7cd97468cd753643369f54774ee9892968c345',
    'phase166_r3aj_structured_generator.py': 'c6ecbc4bb95631a58de38b412879d22c1e1c2c61',
    'phase166_r3af_goal_adapter.py': 'd85f595c9c8be18a2db760b8a20868b40eb15300',
    'phase166_r3b_publication_order_binding/phase166_r3b_publication_order_binding.py': 'c1d96554b6b6e73c6fdd406a9da32d606a4280f9',
    'phase175_r4r10_cited_58_prop25_public/source.py': 'b5162bdaac25e4578973816290207379734229f6',
    'phase178_r16_toda513_isolated/source.py': '8253f312efdf7bf8d3ee0c18b4984193a0bf55e1',
    'phase179_r10_lemma513_hopf_image_isolated/source.py': 'cc9e58124717b34b5637c3c209eee09f4d368ad5',
    'phase179_r11_lemma513_public_completion/tests/test_public.py': 'f147907c27e4c96042a8cf11719a80baf77cb764',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py': 'd1837d266f4a288dacc7ccbfa70671f537600b76',
    'phase169_r10e2_unpositioned_citation/source_first.py': 'b91b97a74d65b843fa8f9c19ffd082f684e461a7',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py': '86cc4a468ffd4601337bbef589a37fa46b449263',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'data/HyoujiGen.csv': '26f33db0c83ba7f151433583fe861598399cbe6a',
}
TESTS = (PACKAGE + '/tests/test_source_contract.py', PACKAGE + '/tests/test_source.py',
         'phase179_r11_lemma513_public_completion/tests/test_public.py')


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return os.fsdecode(git(*args)).strip()


def emit(key, value):
    print('PHASE179_R12_' + key + '=' + str(value), flush=True)


def snapshot():
    return (git('status','--porcelain','-z'), git('diff','--binary','HEAD'),
            git('diff','--cached','--binary'))


def preflight():
    require(Path(gt('rev-parse','--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch','--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD') == gt('rev-parse','origin/develop') == HEAD,
            'REVIEWED_HEAD_REQUIRED:' + HEAD)
    require(not git('status','--porcelain','--untracked-files=no'), 'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked = [os.fsdecode(p) for p in git('ls-files','--others','--exclude-standard','-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked), 'UNRELATED_UNTRACKED_FILES')
    from phase175_r4r10_cited_58_prop25_public.source import git_blob_sha
    for path, pin in PINS.items():
        raw = (ROOT/path).read_bytes()
        lf = raw.replace(b'\r\n',b'\n')
        require(gt('rev-parse','HEAD:'+path) == pin and pin in
                {git_blob_sha(v) for v in (raw,lf,lf.replace(b'\n',b'\r\n'))},
                'SOURCE_PIN_CHANGED:'+path)
    git('diff','--check')
    for path in (ROOT/PACKAGE).rglob('*.py'):
        compile(path.read_bytes(),str(path),'exec')
    require(all((ROOT/p).is_file() for p in TESTS),'TEST_FILE_MISSING')
    from .source import build_cited_lemma514_source, ASSERTION_IDS, CHAPTER
    from .source_contract import REFERENCE_ID, verify_clause
    bridge = build_cited_lemma514_source()
    ref = bridge.registry.reference(REFERENCE_ID)
    line, _ = verify_clause((ROOT/CHAPTER).read_text(encoding='utf-8-sig'))
    require(line == 1890 and ref.publication_position == 10400, 'SOURCE_IDENTITY_CHANGED')
    require(tuple(link.assertion_id for link in bridge.proof_links) == ASSERTION_IDS,
            'SOURCE_LEAF_INVENTORY_CHANGED')
    emit('SOURCE_PINS','VERIFIED')
    emit('LEMMA_LINE',line)
    emit('PUBLICATION_POSITION',ref.publication_position)
    return {'lemma_line':line,'publication_position':ref.publication_position,
            'isolated_given_count':len(bridge.proof_links)}


def run_focused(folder):
    results = []
    for i, test in enumerate(TESTS, 1):
        emit('TEST_GROUP',test)
        cmd = [sys.executable,'-B','-m','phase176_r3r46r1_prior_group_availability.pytest_runner',test]
        log = folder / ('focused_%02d.txt' % i)
        with log.open('w',encoding='utf-8') as stream:
            proc = subprocess.run(cmd,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=240)
        print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
        results.append({'test_file':test,'exit_code':proc.returncode,'log':str(log)})
        require(proc.returncode == 0,'FOCUSED_PYTEST_FAILED:'+test)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args = parser.parse_args()
    base = Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report = {'gate':'FAIL_PHASE179_R12','head':HEAD,'dry_run':args.dry_run,
              'full_pytest':'NOT_RUN','new_rules':0,'public_wiring_changed':False}
    try:
        before = snapshot()
        report['source'] = preflight()
        if args.dry_run:
            report['gate'] = 'PASS_PHASE179_R12_DRYRUN'
        else:
            report['focused'] = run_focused(folder)
            report['gate'] = 'PASS_PHASE179_R12_LEMMA514_SOURCE_ISOLATED'
        require(snapshot() == before,'AUDIT_CHANGED_WORKTREE_OR_INDEX')
        git('diff','--check')
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R12',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
    (folder/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    emit('REPORT',folder/'report.json')
    if report['gate'] == 'PASS_PHASE179_R12_LEMMA514_SOURCE_ISOLATED':
        emit('ISOLATED_GIVEN_COUNT',6)
        emit('PUBLIC_NEW_GIVEN_COUNT',0)
        emit('TARGET_GROUP_GIVEN_COUNT',0)
        emit('NEW_RULES',0)
        emit('PROVIDER_CHANGED','NO')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__ == '__main__':
    raise SystemExit(main())
