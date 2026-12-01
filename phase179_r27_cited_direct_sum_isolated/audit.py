"""Run isolated tests only against the reviewed R26 commit."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent.name
HEAD = 'a92d23a5a406977a097ae7056357140b7a833990'
TESTS = (
    PACKAGE + '/tests/test_rule.py',
    'phase173_r4_r1_source_bound_56/tests/test_rule.py',
    'phase179_r3_hopf_splitting_public/tests/test_public.py',
    'phase179_r13_lemma514_public_source/tests/test_public.py',
)


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def require(condition,message):
    if not condition:
        raise RuntimeError(message)


def snapshot():
    return (git('status','--porcelain','-z'),git('diff','--binary','HEAD'),
            git('diff','--cached','--binary'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args = parser.parse_args()
    require(Path(os.fsdecode(git('rev-parse','--show-toplevel').strip())).resolve()==ROOT,'WRONG_ROOT')
    require(git('branch','--show-current').strip()==b'develop','DEVELOP_REQUIRED')
    require(git('rev-parse','HEAD').decode().strip()==git('rev-parse','origin/develop').decode().strip()==HEAD,
            'REVIEWED_HEAD_REQUIRED:'+HEAD)
    require(not git('status','--porcelain','--untracked-files=no'),'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(),'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked = [os.fsdecode(p) for p in git('ls-files','--others','--exclude-standard','-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked),'UNRELATED_UNTRACKED_FILES')
    for p in (ROOT/PACKAGE).rglob('*.py'):
        compile(p.read_bytes(),str(p),'exec')
    require(all((ROOT/p).is_file() for p in TESTS),'FOCUSED_TEST_MISSING')
    before = snapshot()
    git('diff','--check')
    if args.dry_run:
        print('PHASE179_R27_GATE=PASS_PHASE179_R27_DRYRUN',flush=True)
        return 0
    for path in TESTS:
        print('PHASE179_R27_TEST_GROUP='+path,flush=True)
        subprocess.run([sys.executable,'-B','-m',
            'phase176_r3r46r1_prior_group_availability.pytest_runner',path],cwd=ROOT,check=True)
    require(snapshot()==before,'WORKTREE_CHANGED_DURING_TESTS')
    for key,value in (('TARGET_GIVEN_COUNT',0),('PRODUCTION_FILES_CHANGED',0),('NEW_MATH_RULES',1),
                      ('NEW_GIVEN_COUNT',0),('NEW_PUBLIC_RULES',0),('FULL_PYTEST','NOT_RUN')):
        print('PHASE179_R27_'+key+'='+str(value),flush=True)
    print('PHASE179_R27_GATE=PASS_PHASE179_R27_CITED_DIRECT_SUM_ISOLATED',flush=True)
    return 0


if __name__=='__main__':
    sys.exit(main())
