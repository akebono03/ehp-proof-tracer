# Phase 179 R14 実装コード全文

新規パッケージ `phase179_r14_cited_short_exact_cardinality_isolated/` に以下を追加する。既存ファイルの置換はない。

採用済み TeX (5.14) の短完全列のみを GIVEN とする。有限群の位数の計算には既存の `cardinality_from_short_exact` を再利用し、認証済み出典を受理する独立経路を検査する。共有 Registry・Provider・Renderer は未接続。群構造・位数の直接 GIVEN は追加しない。

## __init__.py

```python
"""Phase 179 R14: isolated source and authenticated cardinality route."""
```

## source_contract.py

```python
"""Authenticate both adopted short exact sequences in Toda (5.14)."""
from hashlib import sha256

REFERENCE_ID = 'toda:(5.14)'
PREVIOUS = r'\begin{lemma}\label{lemma:5.13}'
LABEL = r'\begin{equation}\label{eq:5.14}'
NEXT = r'\begin{lemma}\label{lemma:5.14}'
END = r'\end{equation}'
EXPECTED_BLOCK = r'''\begin{equation}\label{eq:5.14}
% (5.14).\
0\to \pi^{5}_{12}\xrightarrow{E}\pi^{6}_{13}\xrightarrow{H}\pi^{11}_{13}\to0,
\qquad
0\to \pi^{6}_{13}\xrightarrow{E}\pi^{7}_{14}\xrightarrow{H}\pi^{13}_{14}\to0.
\end{equation}'''
EXPECTED_SHA256 = '1b726613b63c2daa172d80e002923593aeaa822a23fa69924273d438b39c384b'


def normalize_block(value):
    return '\n'.join(line.rstrip() for line in value.splitlines())


def verify_clause(chapter):
    """Return the unique complete equation block and its physical source line."""
    anchors = (PREVIOUS, LABEL, NEXT)
    if any(chapter.count(anchor) != 1 for anchor in anchors):
        raise ValueError('EQUATION514_ANCHOR_NOT_UNIQUE')
    previous, start, following = (chapter.index(anchor) for anchor in anchors)
    if not previous < start < following:
        raise ValueError('EQUATION514_SOURCE_ORDER_CHANGED')
    end = chapter.find(END, start + len(LABEL), following)
    if end < 0:
        raise ValueError('EQUATION514_END_MISSING')
    block = chapter[start:end + len(END)]
    if normalize_block(block) != EXPECTED_BLOCK:
        raise ValueError('EQUATION514_CLAUSE_CHANGED')
    return chapter[:start].count('\n') + 1, block


def verify_positions(positions, rows, *, line, block):
    """Validate the existing manifest row and exact source block."""
    keys = ('toda:Lemma 5.13', REFERENCE_ID, 'toda:Lemma 5.14', 'toda:(5.15)')
    if tuple(positions.get(key) for key in keys) != (10200, 10300, 10400, 10500):
        raise ValueError('EQUATION514_MANIFEST_ORDER_CHANGED')
    selected = rows.get(REFERENCE_ID, ())
    if len(selected) != 1:
        raise ValueError('EQUATION514_MANIFEST_ROW_NOT_UNIQUE')
    expected = {'statement_id':'toda:tex:ch5:0027', 'reference_id':REFERENCE_ID,
                'locator':'(5.14)', 'kind':'equation', 'chapter':5,
                'start_line':1777, 'source_file':'Toda_05_2.tex',
                'publication_position':10300, 'component_position':None,
                'source_sha256':EXPECTED_SHA256}
    row = selected[0]
    if line != 1777 or any(row.get(key) != value for key, value in expected.items()):
        raise ValueError('EQUATION514_MANIFEST_IDENTITY_CHANGED')
    source = row.get('source_text')
    if (not isinstance(source, str) or normalize_block(source) != normalize_block(block)
            or normalize_block(block) != EXPECTED_BLOCK
            or sha256(source.encode('utf-8')).hexdigest() != EXPECTED_SHA256):
        raise ValueError('EQUATION514_MANIFEST_TEXT_CHANGED')
    return positions[REFERENCE_ID]
```

## source.py

```python
"""Two literal typed short exact sequences, no group-cardinality GIVEN."""
from pathlib import Path

from homotopy_groups import TodaHopfInvariantMap, TodaPrimaryGroup, TodaSuspensionMap
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r5_manifest_bridge import DEFAULT_MANIFEST
from phase166_r3b_publication_order_binding.phase166_r3b_publication_order_binding import (
    _load_manifest_reference_order,
)
from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence, expand_ehp_short_exact
from phase175_r4r10_cited_58_prop25_public.source import CHAPTER_5_BLOB, vetted_source
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ProofStepLink,
    ReferenceKind, UnifiedStatementRegistry,
)
from .source_contract import REFERENCE_ID, verify_clause, verify_positions

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = 'sources/toda/Toda_05_2.tex'
MANIFEST_BLOB = '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457'
LOCATOR = '(5.14)'
ASSERTION_IDS = ('toda:179:r14:equation514:first_short_exact',
                 'toda:179:r14:equation514:second_short_exact')


def canonical_514():
    """Encode the two printed sequences using the existing exact-sequence type."""
    triples = ((TodaPrimaryGroup(12, 5), TodaPrimaryGroup(13, 6), TodaPrimaryGroup(13, 11)),
               (TodaPrimaryGroup(13, 6), TodaPrimaryGroup(14, 7), TodaPrimaryGroup(14, 13)))
    result = tuple(EHPShortExactSequence(a, b, c, TodaSuspensionMap(a, b),
                                        TodaHopfInvariantMap(b, c)) for a, b, c in triples)
    if any(len(expand_ehp_short_exact(seq)) != 1 for seq in result):
        raise ValueError('EQUATION514_TYPED_GEOMETRY_CHANGED')
    return result


def build_cited_514_source(root=ROOT, manifest=DEFAULT_MANIFEST):
    """Authenticate the adopted sources and register exactly two fixed leaves."""
    chapter = vetted_source(Path(root) / CHAPTER, CHAPTER_5_BLOB)
    line, block = verify_clause(chapter)
    vetted_source(Path(manifest), MANIFEST_BLOB)
    positions, rows, _ = _load_manifest_reference_order(Path(manifest))
    position = verify_positions(positions, rows, line=line, block=block)
    registry = UnifiedStatementRegistry()
    registry.add_reference(LiteratureEntry(
        reference_id=REFERENCE_ID, kind=ReferenceKind.EQUATION, locator=LOCATOR,
        publication_position=position,
        source_id=CHAPTER + ' (adopted Japanese TeX; original edition unverified)',
    ))
    links = []
    for assertion_id, claim in zip(ASSERTION_IDS, canonical_514()):
        registry.add_assertion(AssertionEntry(
            assertion_id=assertion_id, reference_id=REFERENCE_ID,
            kind=AssertionKind.STATEMENT, content=claim, origin=AssertionOrigin.FIXED_STATEMENT,
            scope='Printed short exact sequence only; no middle group structure or cardinality',
        ))
        links.append(ProofStepLink(assertion_id, step=ProofStep(
            conclusion=claim, premises=(), rule=ProofRule.GIVEN,
            inference_rule=InferenceRule(
                name='Cited Toda (5.14) short exact sequence',
                literature_reference=LiteratureReference(label='Toda (5.14)', locator=LOCATOR),
            ),
        )))
    return RegistryBridgeResult(registry, (), tuple(links))
```

## rule.py

```python
"""Reuse the existing cardinality theorem with a strictly authenticated cited sequence.

This isolated admission route does not replace the historical INFERENCE-only rule.
No new mathematical theorem, target group GIVEN, or public wiring is introduced.
"""
from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import GoalExpansion
from phase169_r10e4_ordered_db_prior.db_prior import group_coordinates, verified_db_step
from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence, expand_ehp_short_exact
from phase171_r2j_r4_r6_middle_cardinality.source import (
    FiniteGroupCardinality, cardinality_from_short_exact,
)
from phase174_r3_r7_r35_isolated_cyclic_delta_kernel.rule import expression_coordinates
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase177_r15_finite_cyclic_delta_injective_public.provider import presentation_candidates
from proof import InferenceRule, PremisePattern, ProofRule, ProofStep, Relation, RelationType

RULE_NAME = 'finite middle-group cardinality from verified cited short exact sequence'


def conditional_inputs(goal, left, sequence, right):
    """Use the existing product theorem after checking typed EHP geometry."""
    if (type(goal) is not FiniteGroupCardinality or type(goal.group) is not TodaPrimaryGroup
            or type(goal.order) is not int or goal.order < 1
            or type(sequence) is not EHPShortExactSequence):
        return None
    for group in (sequence.source_group, sequence.middle_group, sequence.target_group):
        if (type(group) is not TodaPrimaryGroup or type(group.group_dimension) is not int
                or type(group.sphere_dimension) is not int
                or group.group_dimension < group.sphere_dimension or group.sphere_dimension < 2):
            return None
    if len(expand_ehp_short_exact(sequence)) != 1:
        return None
    for relation, group in ((left, sequence.source_group), (right, sequence.target_group)):
        if (type(relation) is not Relation or relation.relation_type is not RelationType.EQUALITY
                or relation.lhs != group or type(relation.rhs) is not FiniteCyclicGroup
                or type(relation.rhs.order) is not int or relation.rhs.order < 1
                or expression_coordinates(relation.rhs.generator) !=
                (group.group_dimension, group.sphere_dimension)):
            return None
    if cardinality_from_short_exact(left, sequence, right) != goal:
        return None
    return left, sequence, right


def cited_short_exact_cardinality_rule(goal, left, sequence, right, *, bridge, proof_target):
    """Require an exact linked source and independently supported end groups."""
    required = conditional_inputs(goal, left, sequence, right)
    if (required is None or not isinstance(bridge, RegistryBridgeResult)
            or group_coordinates(proof_target) is None):
        raise ValueError('invalid cited short-exact cardinality context')

    def group_verified(step):
        if group_coordinates(step.conclusion) == group_coordinates(proof_target):
            return False
        if step.rule is ProofRule.INFERENCE:
            return bool(step.premises) and step.inference_rule is not None
        if verified_db_step(step, proof_target=proof_target, bridge=bridge):
            return True
        linked = linked_cited_steps(bridge, step.conclusion)
        return len(linked) == 1 and step == linked[0]

    def guard(premises, bindings):
        if (len(premises) != 3 or tuple(p.conclusion for p in premises) != required
                or conditional_inputs(goal, *(p.conclusion for p in premises)) != required):
            return False
        cited = linked_cited_steps(bridge, sequence)
        return (len(cited) == 1 and premises[1] == cited[0]
                and group_verified(premises[0]) and group_verified(premises[2]))

    return InferenceRule(
        name=RULE_NAME,
        description='Apply the existing finite middle-group cardinality theorem to an authenticated cited short exact sequence and independently verified finite cyclic end groups.',
        premise_patterns=(
            PremisePattern(statement_type=Relation, statement_pattern=left),
            PremisePattern(statement_type=EHPShortExactSequence, statement_pattern=sequence,
                           proof_rule=ProofRule.GIVEN),
            PremisePattern(statement_type=Relation, statement_pattern=right),
        ),
        conclusion_pattern=goal, match_guard=guard,
    )


def expand_cited_short_exact_cardinality(goal, *, bridge, proof_target):
    """Propose typed subgoals only; prefer existing screened sources over ordered DB candidates."""
    if (type(goal) is not FiniteGroupCardinality or not isinstance(bridge, RegistryBridgeResult)
            or group_coordinates(proof_target) is None):
        return ()
    options = []
    for link in bridge.proof_links:
        step = link.step
        seq = step.conclusion if isinstance(step, ProofStep) else None
        if type(seq) is not EHPShortExactSequence or seq.middle_group != goal.group:
            continue
        cited = linked_cited_steps(bridge, seq)
        if len(cited) != 1 or step != cited[0]:
            continue
        for left in presentation_candidates(seq.source_group, bridge=bridge, proof_target=proof_target):
            for right in presentation_candidates(seq.target_group, bridge=bridge, proof_target=proof_target):
                required = conditional_inputs(goal, left, seq, right)
                if (required is None or group_coordinates(left) == group_coordinates(proof_target)
                        or group_coordinates(right) == group_coordinates(proof_target)):
                    continue
                if any(old.subgoals == required for old in options):
                    continue
                rule = cited_short_exact_cardinality_rule(goal, left, seq, right,
                                                           bridge=bridge, proof_target=proof_target)
                options.append(GoalExpansion(rule, required))
    return tuple(options)
```

## audit.py

```python
"""Read-only R14 preflight, isolated tests, and unchanged public frontier audit."""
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
HEAD = '8beada5fcdf4336a9a5745e0bedd261743a6afb5'
PINS = {
    'sources/toda/Toda_05_2.tex':'579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json':'8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'phase165_r52_r9_shared_math.py':'d8777b8462a6cf94ec8f3eb6b468c183fc7a246d',
    'phase165_r3_recursive_search.py':'34c63d520eb102d0d1e6340148f9b7a1dd9eaace',
    'phase171_r2j_r4_r5_short_exact_sequence/source.py':'6d3fea495910e836568d76309dcc91dc463ee001',
    'phase171_r2j_r4_r6_middle_cardinality/source.py':'5df4d3e247d1e3f9a578dd4fc9e7434c3d3f62eb',
    'phase171_r2j_r4_r9_r8_public_cardinality/source.py':'679e871a3fc4a554f55d900621d3849b92645e9e',
    'phase171_r2j_r4_r6_middle_cardinality/tests/test_audit.py':'d9ffa7934e6c13259fbade74812b8c321c9264b4',
    'phase171_r2j_r4_r9_r8_public_cardinality/tests/test_audit.py':'ce889cb80d3e0ed05fdef0b721b56713d7662b84',
    'phase169_r10e4_ordered_db_prior/db_prior.py':'2ff19f92e10608f210fdb5fd3718f9ef9c71d91d',
    'phase169_r10e2_unpositioned_citation/source_first.py':'b91b97a74d65b843fa8f9c19ffd082f684e461a7',
    'phase174_r3_r7_r35_isolated_cyclic_delta_kernel/rule.py':'fac88c852cd4c18e8d013e3dc12ab95ad57d7b03',
    'phase175_r4r10_cited_58_prop25_public/source.py':'b5162bdaac25e4578973816290207379734229f6',
    'phase176_r3r48_cited_finite_delta_kernel/rule.py':'86cc4a468ffd4601337bbef589a37fa46b449263',
    'phase177_r15_finite_cyclic_delta_injective_public/provider.py':'d22833c2ee5ad7c54c7690436e608e225c61a6e0',
    'phase178_r7_finite_group_cardinality_public/provider.py':'51b616d49ffed46d0589406a7e3856fed45c29b4',
    'phase179_r12_lemma514_source_isolated/source.py':'474bc8e3a23b3fa7b1bd3a8843a9f86549b6748c',
    'phase179_r13_lemma514_public_source/tests/test_public.py':'30bc8336a3e62b82c9bc121cd79b356a7968273d',
    'phase179_r11_lemma513_public_completion/tests/test_public.py':'f147907c27e4c96042a8cf11719a80baf77cb764',
    'phase179_r1_source_first_audit/audit.py':'8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase178_r1_k6_source_first_audit/audit.py':'4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py':'d1837d266f4a288dacc7ccbfa70671f537600b76',
    'data/sphere.csv':'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'data/HyoujiGen.csv':'26f33db0c83ba7f151433583fe861598399cbe6a',
}
TESTS = (
    PACKAGE+'/tests/test_source_contract.py',
    PACKAGE+'/tests/test_source_and_rule.py',
    'phase179_r13_lemma514_public_source/tests/test_public.py',
    'phase179_r11_lemma513_public_completion/tests/test_public.py',
)


def require(condition,message):
    if not condition:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)


def gt(*args):
    return os.fsdecode(git(*args)).strip()


def emit(key,value):
    print('PHASE179_R14_'+key+'='+str(value),flush=True)


def snapshot():
    return (git('status','--porcelain','-z'),git('diff','--binary','HEAD'),
            git('diff','--cached','--binary'))


def store(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def preflight():
    require(Path(gt('rev-parse','--show-toplevel')).resolve()==ROOT,'WRONG_ROOT')
    require(gt('branch','--show-current')=='develop','DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD')==gt('rev-parse','origin/develop')==HEAD,'REVIEWED_HEAD_REQUIRED:'+HEAD)
    require(not git('status','--porcelain','--untracked-files=no'),'TRACKED_WORKTREE_NOT_CLEAN')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(),'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    untracked = [os.fsdecode(p) for p in git('ls-files','--others','--exclude-standard','-z').split(b'\0') if p]
    require(all(p.startswith(PACKAGE+'/') for p in untracked),'UNRELATED_UNTRACKED_FILES')
    from phase175_r4r10_cited_58_prop25_public.source import git_blob_sha
    for path,pin in PINS.items():
        raw=(ROOT/path).read_bytes()
        lf=raw.replace(b'\r\n',b'\n')
        require(gt('rev-parse','HEAD:'+path)==pin and pin in
                {git_blob_sha(v) for v in (raw,lf,lf.replace(b'\n',b'\r\n'))},'SOURCE_PIN_CHANGED:'+path)
    for path in (ROOT/PACKAGE).rglob('*.py'):
        compile(path.read_bytes(),str(path),'exec')
    require(all((ROOT/p).is_file() for p in TESTS),'TEST_MISSING')
    git('diff','--check')
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    from .source import ASSERTION_IDS, CHAPTER, build_cited_514_source
    from .source_contract import REFERENCE_ID, verify_clause
    bridge=build_cited_514_source()
    ref=bridge.registry.reference(REFERENCE_ID)
    line,_=verify_clause((ROOT/CHAPTER).read_text(encoding='utf-8-sig'))
    require(line==1777 and ref.publication_position==10300,'SOURCE_IDENTITY_CHANGED')
    require(tuple(l.assertion_id for l in bridge.proof_links)==ASSERTION_IDS,'SOURCE_LEAF_INVENTORY_CHANGED')
    emit('SOURCE_PINS','VERIFIED')
    emit('EQUATION_LINE',line)
    emit('PUBLICATION_POSITION',ref.publication_position)
    return {'equation_line':line,'publication_position':ref.publication_position,'given_count':len(bridge.proof_links)}


def run_focused(folder):
    results=[]
    for i,test in enumerate(TESTS,1):
        emit('TEST_GROUP',test)
        command=[sys.executable,'-B','-m','phase176_r3r46r1_prior_group_availability.pytest_runner',test]
        log=folder/('focused_%02d.txt'%i)
        with log.open('w',encoding='utf-8') as stream:
            proc=subprocess.run(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=240)
        print(log.read_text(encoding='utf-8',errors='replace'),flush=True)
        results.append({'path':test,'exit_code':proc.returncode,'log':str(log)})
        require(proc.returncode==0,'FOCUSED_PYTEST_FAILED:'+test)
    return results


def observe_public(folder):
    """Verify that this isolated package has not changed the R13 Web frontier."""
    from phase179_r1_source_first_audit.audit import observe
    row=observe(6,7)
    store(folder/'n6_k7_public.json',row)
    require(row['status']=='search_failed' and row['web_key']=='generic-partial-proof'
            and row['open_goal_count']==4 and row['proven_step_count']==0
            and row['target_given_count']==0 and not row['trust_verified'],'R13_PUBLIC_FRONTIER_CHANGED')
    frontier=[f for f in row['frontier'] if f['goal']['type']=='FiniteGroupCardinality']
    require(len(frontier)==1 and frontier[0]['observed_options']
            and all(not v['options'] for v in frontier[0]['observed_options']), 'R13_CARDINALITY_FRONTIER_CHANGED')
    emit('PUBLIC_FRONTIER','UNCHANGED')
    return {'status':row['status'],'open_goal_count':row['open_goal_count'],
            'cardinality_options':0,'target_given_count':row['target_given_count']}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    base=Path(os.environ.get('LOCALAPPDATA') or tempfile.gettempdir())/'EHPProofTracerAudit'/PACKAGE
    base.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='attempt_',dir=base))
    report={'gate':'FAIL_PHASE179_R14','head':HEAD,'dry_run':args.dry_run,
            'full_pytest':'NOT_RUN','public_provider_changed':False,'isolated_admission_routes':1}
    try:
        before=snapshot()
        report['source']=preflight()
        if args.dry_run:
            report['gate']='PASS_PHASE179_R14_DRYRUN'
        else:
            report['focused']=run_focused(folder)
            report['public_frontier']=observe_public(folder)
            report['gate']='PASS_PHASE179_R14_CITED_SHORT_EXACT_CARDINALITY_ISOLATED'
        require(snapshot()==before,'AUDIT_CHANGED_REPOSITORY')
        git('diff','--check')
    except Exception as exc:
        report.update(gate='FAIL_PHASE179_R14',error=repr(exc),traceback=traceback.format_exc())
        emit('ERROR',repr(exc))
    store(folder/'report.json',report)
    emit('REPORT',folder/'report.json')
    if report['gate']=='PASS_PHASE179_R14_CITED_SHORT_EXACT_CARDINALITY_ISOLATED':
        emit('ISOLATED_SEQUENCE_GIVEN_COUNT',2)
        emit('ISOLATED_CARDINALITY_N6',4)
        emit('ISOLATED_CARDINALITY_N7',8)
        emit('PUBLIC_NEW_GIVEN_COUNT',0)
        emit('TARGET_GROUP_GIVEN_COUNT',0)
        emit('CARDINALITY_GIVEN_COUNT',0)
        emit('PUBLIC_PROVIDER_CHANGED','NO')
    emit('FULL_PYTEST','NOT_RUN')
    emit('GATE',report['gate'])
    return 0 if report['gate'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
```

## tests/test_source_contract.py

```python
"""Pure source-text and manifest rejection tests."""
from copy import deepcopy

import pytest

from phase179_r14_cited_short_exact_cardinality_isolated.source_contract import (
    END, EXPECTED_BLOCK, EXPECTED_SHA256, LABEL, NEXT, PREVIOUS, REFERENCE_ID,
    verify_clause, verify_positions,
)


def fixture():
    chapter = PREVIOUS + '\n' * 1776 + EXPECTED_BLOCK + '\n' + NEXT
    positions = {'toda:Lemma 5.13':10200, REFERENCE_ID:10300,
                 'toda:Lemma 5.14':10400, 'toda:(5.15)':10500}
    row = {'statement_id':'toda:tex:ch5:0027', 'reference_id':REFERENCE_ID,
           'locator':'(5.14)', 'kind':'equation', 'chapter':5, 'start_line':1777,
           'source_file':'Toda_05_2.tex', 'publication_position':10300,
           'component_position':None, 'source_sha256':EXPECTED_SHA256,
           'source_text':EXPECTED_BLOCK}
    return chapter, positions, {REFERENCE_ID:(row,)}


def test_full_literal_contract():
    chapter, positions, rows = fixture()
    line, block = verify_clause(chapter)
    assert line == 1777 and block == EXPECTED_BLOCK
    assert verify_positions(positions, rows, line=line, block=block) == 10300
    assert verify_clause(chapter.replace('\n','\r\n'))[0] == 1777


@pytest.mark.parametrize('old,new', [(LABEL,LABEL+LABEL),(NEXT,''),(PREVIOUS,''),
    (END,''),(r'\pi^{5}_{12}',r'\pi^{5}_{13}'),(r'\pi^{11}_{13}',r'\pi^{10}_{13}'),
    (r'\xrightarrow{E}',r'\xrightarrow{H}'),(r'\to0.',r'\to1.')])
def test_changed_source_rejected(old,new):
    chapter, _, _ = fixture()
    with pytest.raises(ValueError):
        verify_clause(chapter.replace(old,new,1))


@pytest.mark.parametrize('key,value', [('statement_id','wrong'),('reference_id','wrong'),
    ('start_line',1778),('publication_position',10400),('component_position',100),
    ('source_sha256','wrong'),('source_text',EXPECTED_BLOCK.replace('13','12',1))])
def test_changed_manifest_row_rejected(key,value):
    chapter, positions, rows = fixture()
    line,block = verify_clause(chapter)
    changed = deepcopy(rows)
    changed[REFERENCE_ID][0][key] = value
    with pytest.raises(ValueError):
        verify_positions(positions,changed,line=line,block=block)


def test_changed_order_or_duplicate_row_rejected():
    chapter, positions, rows = fixture()
    line,block = verify_clause(chapter)
    with pytest.raises(ValueError):
        verify_positions(dict(positions,**{REFERENCE_ID:10400}),rows,line=line,block=block)
    with pytest.raises(ValueError):
        verify_positions(positions,{REFERENCE_ID:rows[REFERENCE_ID]*2},line=line,block=block)
```

## tests/test_source_and_rule.py

```python
"""Repository-backed literal registration and isolated proof-matcher verification."""
from dataclasses import replace

import pytest

from homotopy_groups import FiniteCyclicGroup, TodaPrimaryGroup
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r3_recursive_search import _typed_reference_steps, reconstruct_registered_goal
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import (
    admitted_prior_group_step, exact_prior_database_result, verified_db_step,
)
from phase171_r2j_r4_r5_short_exact_sequence.source import EHPShortExactSequence
from phase171_r2j_r4_r6_middle_cardinality.source import (
    FiniteGroupCardinality, finite_cardinality_from_short_exact_rule,
)
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase179_r14_cited_short_exact_cardinality_isolated.rule import (
    RULE_NAME, cited_short_exact_cardinality_rule, conditional_inputs,
    expand_cited_short_exact_cardinality,
)
from phase179_r14_cited_short_exact_cardinality_isolated.source import (
    ASSERTION_IDS, CHAPTER, LOCATOR, ROOT, build_cited_514_source, canonical_514,
)
from phase179_r14_cited_short_exact_cardinality_isolated.source_contract import REFERENCE_ID
from proof import ProofRule, ProofStep, apply_inference_match, find_inference_matches_for_rule
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ReferenceKind,
    UnifiedStatementRegistry,
)


@pytest.fixture
def isolated():
    return build_cited_514_source()


def case(bridge,index):
    seq = canonical_514()[index]
    n = seq.middle_group.sphere_dimension
    target = exact_prior_database_result(n,7)
    assert target.lhs == seq.middle_group and type(target.rhs) is FiniteCyclicGroup
    screened = screen_independent_sources_for_derived_goal(bridge,goal=target)
    a = admitted_prior_group_step(seq.source_group,proof_target=target,bridge=screened)
    c = admitted_prior_group_step(seq.target_group,proof_target=target,bridge=screened)
    assert a is not None and c is not None
    step, = linked_cited_steps(screened,seq)
    goal = FiniteGroupCardinality(seq.middle_group, 4 if index == 0 else 8)
    return screened,target,goal,(a,step,c)


def test_literal_sequences_and_source_identity(isolated):
    expected = (((12,5),(13,6),(13,11)),((13,6),(14,7),(14,13)))
    assert len(isolated.registry._references) == 1
    assert len(isolated.registry._assertions) == len(isolated.proof_links) == 2
    ref = isolated.registry.reference(REFERENCE_ID)
    assert ref.locator == LOCATOR and ref.publication_position == 10300
    assert ref.kind is ReferenceKind.EQUATION
    for key,seq,coordinates,link in zip(ASSERTION_IDS,canonical_514(),expected,isolated.proof_links):
        assert type(seq) is EHPShortExactSequence
        assert tuple((g.group_dimension,g.sphere_dimension) for g in
                     (seq.source_group,seq.middle_group,seq.target_group)) == coordinates
        assert (seq.injection.source_group,seq.injection.target_group) == (seq.source_group,seq.middle_group)
        assert (seq.projection.source_group,seq.projection.target_group) == (seq.middle_group,seq.target_group)
        a = isolated.registry.assertion(key)
        assert a.origin is AssertionOrigin.FIXED_STATEMENT and a.content == seq
        assert a.reference_id == REFERENCE_ID and link.assertion_id == key
        assert link.step.conclusion == seq and link.step.rule is ProofRule.GIVEN and not link.step.premises
        assert link.step.inference_rule.literature_reference.locator == LOCATOR
        assert reconstruct_registered_goal(seq,isolated,key,lambda goal: (),lookup_mode='typed_reference') == link.step
        assert not _typed_reference_steps(isolated,FiniteGroupCardinality(
            seq.middle_group,4 if seq.middle_group.sphere_dimension == 6 else 8))
        assert not _typed_reference_steps(isolated,exact_prior_database_result(seq.middle_group.sphere_dimension,7))


@pytest.mark.parametrize('position,count',[(10200,0),(10300,0),(10400,2)])
def test_publication_order(isolated,position,count):
    isolated.registry.add_reference(LiteratureEntry('test:ref',ReferenceKind.LEMMA,'test',publication_position=position))
    isolated.registry.add_assertion(AssertionEntry('test:marker','test:ref',AssertionKind.STATEMENT,
                                                  'test',origin=AssertionOrigin.SOURCE_ARCHIVE))
    screened = screen_shared_proof_context(isolated,goal=exact_prior_database_result(6,7),
                                           citing_assertion_id='test:marker',explicit_publication_target=True)
    assert sum(len(_typed_reference_steps(screened,s)) for s in canonical_514()) == count


@pytest.mark.parametrize('index',[0,1])
def test_real_ordered_db_and_cited_sequence_infer_cardinality(isolated,index):
    bridge,target,goal,parents = case(isolated,index)
    a,seq,c = (p.conclusion for p in parents)
    assert all(verified_db_step(p,proof_target=target,bridge=bridge) for p in (parents[0],parents[2]))
    assert conditional_inputs(goal,a,seq,c) == (a,seq,c)
    # Same theorem as Phase 171, but its historical rule rejects a GIVEN sequence.
    assert not find_inference_matches_for_rule(finite_cardinality_from_short_exact_rule(goal),parents)
    option, = expand_cited_short_exact_cardinality(goal,bridge=bridge,proof_target=target)
    assert option.rule.name == RULE_NAME and option.subgoals == (a,seq,c)
    match, = find_inference_matches_for_rule(option.rule,parents)
    derived = apply_inference_match(match)
    assert derived.rule is ProofRule.INFERENCE and derived.conclusion == goal and derived.premises == parents
    assert not _typed_reference_steps(bridge,goal) and not _typed_reference_steps(bridge,target)
    print('PHASE179_R14_ISOLATED_CARDINALITY_N'+str(goal.group.sphere_dimension)+'='+str(goal.order))


def test_unlinked_or_forged_sequence_rejected(isolated):
    bridge,target,goal,parents = case(isolated,0)
    a,seq,c = (p.conclusion for p in parents)
    rule = cited_short_exact_cardinality_rule(goal,a,seq,c,bridge=bridge,proof_target=target)
    for forged in (ProofStep(seq,(),ProofRule.GIVEN), replace(parents[1],note='forged'),
                   replace(parents[1],rule=ProofRule.INFERENCE), replace(parents[1],premises=(parents[0],))):
        assert not find_inference_matches_for_rule(rule,(parents[0],forged,parents[2]))
    for altered in (replace(bridge,proof_links=()), replace(bridge,proof_links=bridge.proof_links*2)):
        rule = cited_short_exact_cardinality_rule(goal,a,seq,c,bridge=altered,proof_target=target)
        assert not find_inference_matches_for_rule(rule,parents)
        assert not expand_cited_short_exact_cardinality(goal,bridge=altered,proof_target=target)


def test_forged_db_end_group_or_missing_parent_rejected(isolated):
    bridge,target,goal,parents = case(isolated,0)
    rule = cited_short_exact_cardinality_rule(goal,*(p.conclusion for p in parents),bridge=bridge,proof_target=target)
    for i in (0,2):
        for forged in (ProofStep(parents[i].conclusion,(),ProofRule.GIVEN),
                       replace(parents[i],note='forged'),
                       ProofStep(parents[i].conclusion,(),ProofRule.INFERENCE)):
            modified = list(parents)
            modified[i] = forged
            assert not find_inference_matches_for_rule(rule,tuple(modified))
    for i in range(3):
        assert not find_inference_matches_for_rule(rule,parents[:i]+parents[i+1:])


def test_wrong_cardinality_and_geometry_rejected(isolated):
    bridge,target,goal,parents = case(isolated,0)
    a,seq,c = (p.conclusion for p in parents)
    assert conditional_inputs(replace(goal,order=8),a,seq,c) is None
    assert conditional_inputs(replace(goal,order=True),a,seq,c) is None
    assert conditional_inputs(goal,c,seq,a) is None
    assert conditional_inputs(goal,a,replace(seq,injection=seq.projection),c) is None
    assert conditional_inputs(goal,replace(a,rhs=replace(a.rhs,generator=c.rhs.generator)),seq,c) is None
    assert not expand_cited_short_exact_cardinality(replace(goal,order=8),bridge=bridge,proof_target=target)
    assert not expand_cited_short_exact_cardinality(goal,bridge=bridge,proof_target=object())
    assert not expand_cited_short_exact_cardinality(goal,bridge=bridge,proof_target=a)


def test_isolated_merge_and_default_boundary(isolated):
    merged = build_shared_typed_bridge(sources=(isolated,))
    for seq in canonical_514():
        assert len(linked_cited_steps(merged,seq)) == 1
    public = build_shared_typed_bridge()
    assert not any(a.assertion_id.endswith(ASSERTION_IDS) for a in public.registry._assertions.values())
    # A pre-existing exact typed source would require a duplicate-source review.
    for seq in canonical_514():
        assert not linked_cited_steps(public,seq)
    for i in (0,1):
        bridge,target,goal,_ = case(merged,i)
        assert len(expand_cited_short_exact_cardinality(goal,bridge=bridge,proof_target=target)) == 1
    print('PHASE179_R14_PUBLIC_NEW_GIVEN_COUNT=0')


def test_real_source_blob_drift_rejected(tmp_path):
    local = tmp_path / CHAPTER
    local.parent.mkdir(parents=True)
    local.write_bytes((ROOT/CHAPTER).read_bytes()+b'\n% unknown edit\n')
    with pytest.raises(ValueError,match='SOURCE_BLOB_DRIFT'):
        build_cited_514_source(root=tmp_path)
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
    $arguments = @('-B', '-m', 'phase179_r14_cited_short_exact_cardinality_isolated.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```

