# Phase 179 R12 変更コード全文

既存ファイルの変更なし。以下は全て新規追加。各ファイルは記載された位置に配置する。採用済み TeX と manifest を照合し、Lemma 5.14 の等式6件を独立登録する。

## `phase179_r12_lemma514_source_isolated/__init__.py`

```python
"""Phase 179 R12: independent source registration for Toda Lemma 5.14."""
```

## `phase179_r12_lemma514_source_isolated/source_contract.py`

```python
"""Verify the full adopted lemma and its recorded publication order."""
REFERENCE_ID = 'toda:Lemma 5.14'
PREVIOUS = r'\begin{equation}\label{eq:5.14}'
LABEL = r'\begin{lemma}\label{lemma:5.14}'
NEXT = r'\begin{equation}\label{eq:5.15}'
END = r'\end{lemma}'
EXPECTED_BLOCK = r"""\begin{lemma}\label{lemma:5.14}
% Lem5.14.\
\(\sigma_{8}\in\pi^{8}_{15}\ , \ \sigma'\in\pi^{7}_{14}\ , \ \sigma''\in\pi^{6}_{13}\)
が存在して, 次を満たす. \\
\(H(\sigma_{8})=\iota_{15} \ ,\qquad 2E\sigma_{8}=E^{2}\sigma',\)\\
\(H(\sigma')=\eta_{13} \ ,\qquad 2\sigma'=E\sigma'',\)\\
\(H(\sigma'')=\eta_{11}^2 \ ,\qquad 2\sigma''=E\sigma''' .\)
\end{lemma}"""


def normalize_block(value):
    return '\n'.join(line.rstrip() for line in value.splitlines())


def verify_clause(chapter):
    """Return the full uniquely positioned lemma, with all six equalities."""
    anchors = (PREVIOUS, LABEL, NEXT)
    if any(chapter.count(anchor) != 1 for anchor in anchors):
        raise ValueError('LEMMA514_ANCHOR_NOT_UNIQUE')
    previous, start, following = (chapter.index(anchor) for anchor in anchors)
    if not previous < start < following:
        raise ValueError('LEMMA514_SOURCE_ORDER_CHANGED')
    end = chapter.find(END, start + len(LABEL), following)
    if end < 0:
        raise ValueError('LEMMA514_END_MISSING')
    block = chapter[start:end + len(END)]
    if normalize_block(block) != EXPECTED_BLOCK:
        raise ValueError('LEMMA514_CLAUSE_CHANGED')
    return chapter[:start].count('\n') + 1, block


def verify_positions(positions, rows, *, line, block):
    """Authenticate the existing manifest row; never invent a source rank."""
    keys = ('toda:Lemma 5.13', 'toda:(5.14)', REFERENCE_ID, 'toda:(5.15)')
    if tuple(positions.get(key) for key in keys) != (10200, 10300, 10400, 10500):
        raise ValueError('LEMMA514_MANIFEST_ORDER_CHANGED')
    selected = rows.get(REFERENCE_ID, ())
    if len(selected) != 1:
        raise ValueError('LEMMA514_MANIFEST_ROW_NOT_UNIQUE')
    expected = {'statement_id': 'toda:tex:ch5:0028', 'reference_id': REFERENCE_ID,
                'locator': 'Lemma 5.14', 'kind': 'lemma', 'chapter': 5,
                'start_line': line, 'source_file': 'Toda_05_2.tex',
                'publication_position': 10400, 'component_position': None}
    row = selected[0]
    if any(row.get(key) != value for key, value in expected.items()):
        raise ValueError('LEMMA514_MANIFEST_IDENTITY_CHANGED')
    source = row.get('source_text')
    if not isinstance(source, str) or normalize_block(source) != normalize_block(block):
        raise ValueError('LEMMA514_MANIFEST_TEXT_CHANGED')
    return positions[REFERENCE_ID]
```

## `phase179_r12_lemma514_source_isolated/source.py`

```python
"""Six literal, typed equalities from Lemma 5.14, not group presentations."""
from pathlib import Path

from expression import (
    Composition, GeneratorSymbol, HomotopyElement, IteratedSuspension,
    MapApplication, Multiple, Suspension,
)
from map_facts import EHP_H_MAP
from phase163_r4_registry_bridge import RegistryBridgeResult
from phase165_r5_manifest_bridge import DEFAULT_MANIFEST
from phase166_r3b_publication_order_binding.phase166_r3b_publication_order_binding import (
    _load_manifest_reference_order,
)
from phase175_r4r10_cited_58_prop25_public.source import CHAPTER_5_BLOB, vetted_source
from phase179_r10_lemma513_hopf_image_isolated.source import canonical_hopf_image
from proof import InferenceRule, LiteratureReference, ProofRule, ProofStep, Relation, RelationType
from unified_statement_registry import (
    AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ProofStepLink,
    ReferenceKind, UnifiedStatementRegistry,
)
from .source_contract import REFERENCE_ID, verify_clause, verify_positions

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = 'sources/toda/Toda_05_2.tex'
MANIFEST_BLOB = '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457'
LOCATOR = 'Lemma 5.14'
ASSERTION_IDS = tuple('toda:179:r12:lemma514:' + key for key in (
    'hopf_sigma8', 'double_suspended_sigma8',
    'hopf_sigma_prime', 'double_sigma_prime',
    'hopf_sigma_double_prime', 'double_sigma_double_prime',
))


def canonical_lemma514():
    """Literal orientations and existing typed generator conventions."""
    sigma8 = HomotopyElement('σ₈', 8, 15, 8, GeneratorSymbol('σ', index=8))
    sigma_prime = HomotopyElement("σ'", 7, 14, 7, GeneratorSymbol(r"\sigma'"))
    sigma_double = HomotopyElement("σ''", 6, 13, 6, GeneratorSymbol(r"\sigma''"))
    sigma_triple = canonical_hopf_image().lhs.expression
    eta11 = HomotopyElement('η₁₁', 11, 12, 11, GeneratorSymbol('η', index=11))
    eta12 = HomotopyElement('η₁₂', 12, 13, 12, GeneratorSymbol('η', index=12))
    eta13 = HomotopyElement('η_13', 13, 14, 13, GeneratorSymbol('η', index=13))
    iota15 = HomotopyElement('ι_15', 15, 15, 15, GeneratorSymbol('ι', index=15))
    pairs = (
        (MapApplication(EHP_H_MAP, sigma8), iota15),
        (Multiple(2, Suspension(sigma8)), IteratedSuspension(sigma_prime, 2)),
        (MapApplication(EHP_H_MAP, sigma_prime), eta13),
        (Multiple(2, sigma_prime), Suspension(sigma_double)),
        (MapApplication(EHP_H_MAP, sigma_double), Composition(eta11, eta12)),
        (Multiple(2, sigma_double), Suspension(sigma_triple)),
    )
    return tuple(Relation(lhs, rhs, RelationType.EQUALITY) for lhs, rhs in pairs)


def build_cited_lemma514_source(root=ROOT, manifest=DEFAULT_MANIFEST):
    """Authenticate adopted TeX and manifest, then build only six fixed leaves."""
    chapter = vetted_source(Path(root) / CHAPTER, CHAPTER_5_BLOB)
    line, block = verify_clause(chapter)
    vetted_source(Path(manifest), MANIFEST_BLOB)
    positions, rows, _ = _load_manifest_reference_order(Path(manifest))
    position = verify_positions(positions, rows, line=line, block=block)
    registry = UnifiedStatementRegistry()
    registry.add_reference(LiteratureEntry(
        reference_id=REFERENCE_ID, kind=ReferenceKind.LEMMA, locator=LOCATOR,
        publication_position=position,
        source_id=CHAPTER + ' (adopted Japanese TeX; original edition unverified)',
    ))
    links = []
    for assertion_id, claim in zip(ASSERTION_IDS, canonical_lemma514()):
        registry.add_assertion(AssertionEntry(
            assertion_id=assertion_id, reference_id=REFERENCE_ID,
            kind=AssertionKind.STATEMENT, content=claim,
            origin=AssertionOrigin.FIXED_STATEMENT,
            scope='Literal equality only; no group presentation, order, exact sequence or map property',
        ))
        links.append(ProofStepLink(assertion_id, step=ProofStep(
            conclusion=claim, premises=(), rule=ProofRule.GIVEN,
            inference_rule=InferenceRule(
                name='Cited Toda Lemma 5.14',
                literature_reference=LiteratureReference(label='Toda Lemma 5.14', locator=LOCATOR),
            ),
        )))
    return RegistryBridgeResult(registry, (), tuple(links))
```

## `phase179_r12_lemma514_source_isolated/audit.py`

```python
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
```

## `phase179_r12_lemma514_source_isolated/tests/test_source_contract.py`

```python
"""Source-only checks: all six clauses, membership, and manifest identity."""
from copy import deepcopy

import pytest

from phase179_r12_lemma514_source_isolated.source_contract import (
    EXPECTED_BLOCK, LABEL, NEXT, PREVIOUS, REFERENCE_ID,
    verify_clause, verify_positions,
)


def fixture():
    chapter = '\n'.join((PREVIOUS, EXPECTED_BLOCK, NEXT))
    line, block = verify_clause(chapter)
    positions = {'toda:Lemma 5.13': 10200, 'toda:(5.14)': 10300,
                 REFERENCE_ID: 10400, 'toda:(5.15)': 10500}
    rows = {REFERENCE_ID: ({'statement_id': 'toda:tex:ch5:0028',
        'reference_id': REFERENCE_ID, 'locator': 'Lemma 5.14', 'kind': 'lemma',
        'chapter': 5, 'start_line': line, 'source_file': 'Toda_05_2.tex',
        'publication_position': 10400, 'component_position': None,
        'source_text': block},)}
    return chapter, positions, rows, line, block


def test_literal_block_and_manifest():
    chapter, positions, rows, line, block = fixture()
    assert line == 2
    assert verify_positions(positions, rows, line=line, block=block) == 10400
    assert verify_clause(chapter.replace('\n', '\r\n'))[0] == line


@pytest.mark.parametrize('old,new', [
    (LABEL, LABEL + LABEL), (PREVIOUS, ''), (NEXT, ''),
    (r'\pi^{6}_{13}', r'\pi^{6}_{14}'), ('が存在して', '任意の'),
    (r'H(\sigma_{8})=\iota_{15}', r'H(\sigma_{8})=\iota_{16}'),
    (r'2E\sigma_{8}=E^{2}\sigma', r'4E\sigma_{8}=E^{2}\sigma'),
    (r"H(\sigma')=\eta_{13}", r"H(\sigma')=\eta_{12}"),
    (r"2\sigma'=E\sigma''", r"4\sigma'=E\sigma''"),
    (r"H(\sigma'')=\eta_{11}^2", r"H(\sigma'')=\eta_{11}"),
    (r"2\sigma''=E\sigma'''", r"2\sigma''=\sigma'''"),
])
def test_changed_clause_rejected(old, new):
    chapter, _, _, _, _ = fixture()
    assert old in chapter
    with pytest.raises(ValueError):
        verify_clause(chapter.replace(old, new, 1))


@pytest.mark.parametrize('field,value', [
    ('statement_id', 'wrong'), ('start_line', 999), ('kind', 'equation'),
    ('source_file', 'wrong.tex'), ('publication_position', 10300),
    ('component_position', 1), ('source_text', 'altered'),
])
def test_changed_manifest_row_rejected(field, value):
    _, positions, rows, line, block = fixture()
    changed = deepcopy(rows)
    changed[REFERENCE_ID][0][field] = value
    with pytest.raises(ValueError):
        verify_positions(positions, changed, line=line, block=block)


def test_changed_order_and_duplicate_row_rejected():
    _, positions, rows, line, block = fixture()
    with pytest.raises(ValueError):
        verify_positions(dict(positions, **{REFERENCE_ID: 10300}), rows, line=line, block=block)
    with pytest.raises(ValueError):
        verify_positions(positions, dict(rows, **{REFERENCE_ID: rows[REFERENCE_ID] * 2}),
                         line=line, block=block)
```

## `phase179_r12_lemma514_source_isolated/tests/test_source.py`

```python
"""Real repository source, typed lookup, source order, and isolation checks."""
from dataclasses import replace

import pytest

from expression import Composition, IteratedSuspension, MapApplication, Multiple, Suspension
from homotopy_groups import DirectSumGroup, FiniteCyclicGroup, FreeCyclicGroup, TodaPrimaryGroup
from map_facts import EHP_H_MAP
from phase165_r3_recursive_search import _typed_reference_steps, reconstruct_registered_goal
from phase165_r52_r9_shared_math import build_shared_typed_bridge
from phase165_r52_r16_web_citation_gate import screen_shared_proof_context
from phase169_r10e2_unpositioned_citation.source_first import screen_independent_sources_for_derived_goal
from phase169_r10e4_ordered_db_prior.db_prior import exact_prior_database_result
from phase176_r3r48_cited_finite_delta_kernel.rule import linked_cited_steps
from phase178_r16_toda513_isolated.source import canonical_513
from phase179_r10_lemma513_hopf_image_isolated.source import canonical_hopf_image
from phase179_r12_lemma514_source_isolated.source import (
    ASSERTION_IDS, CHAPTER, LOCATOR, ROOT, build_cited_lemma514_source, canonical_lemma514,
)
from phase179_r12_lemma514_source_isolated.source_contract import REFERENCE_ID, verify_clause
from proof import ProofRule, Relation, RelationType
from unified_statement_registry import AssertionEntry, AssertionKind, AssertionOrigin, LiteratureEntry, ReferenceKind


@pytest.fixture(scope='module')
def targets():
    return tuple(exact_prior_database_result(n, 7) for n in (5, 6, 7, 8))


@pytest.fixture
def isolated():
    return build_cited_lemma514_source()


def test_literal_types_and_canonical_generators(targets):
    t5, t6, t7, t8 = targets
    assert all(type(t) is Relation for t in targets)
    assert all(type(t.rhs) is FiniteCyclicGroup for t in (t5, t6, t7))
    assert type(t8.rhs) is DirectSumGroup
    free, = [part for part in t8.rhs.summands if type(part) is FreeCyclicGroup]
    s3, s2, s1, s8 = t5.rhs.generator, t6.rhs.generator, t7.rhs.generator, free.generator
    assert s3 == canonical_hopf_image().lhs.expression
    assert [(s.source, s.target) for s in (s3, s2, s1, s8)] == [(12,5),(13,6),(14,7),(15,8)]
    eta_square = canonical_513()[1].source_generator
    eta13 = canonical_513()[2].source_generator
    iota15 = exact_prior_database_result(15, 0).rhs.generator
    assert type(eta_square) is Composition and eta_square.is_type_compatible()
    pairs = ((MapApplication(EHP_H_MAP, s8), iota15),
             (Multiple(2, Suspension(s8)), IteratedSuspension(s1, 2)),
             (MapApplication(EHP_H_MAP, s1), eta13),
             (Multiple(2, s1), Suspension(s2)),
             (MapApplication(EHP_H_MAP, s2), eta_square),
             (Multiple(2, s2), Suspension(s3)))
    assert canonical_lemma514() == tuple(Relation(a,b,RelationType.EQUALITY) for a,b in pairs)
    # Compare both sides of each suspension equality by dimensions, not text.
    for index, expected in ((1,(16,9)), (3,(14,7)), (5,(13,6))):
        relation = canonical_lemma514()[index]
        assert (relation.lhs.expression.source, relation.lhs.expression.target) == expected
        assert (relation.rhs.source, relation.rhs.target) == expected
    print('PHASE179_R12_TYPED_GENERATORS=VERIFIED')


def test_six_exact_source_leaves(isolated, targets):
    assert len(isolated.registry._assertions) == len(isolated.proof_links) == 6
    assert len(isolated.registry._references) == 1
    assert not isolated.records
    ref = isolated.registry.reference(REFERENCE_ID)
    assert ref.locator == LOCATOR and ref.kind is ReferenceKind.LEMMA
    assert ref.publication_position == 10400
    assert verify_clause((ROOT/CHAPTER).read_text(encoding='utf-8-sig'))[0] == 1890
    for key, claim, link in zip(ASSERTION_IDS, canonical_lemma514(), isolated.proof_links):
        entry = isolated.registry.assertion(key)
        assert key == link.assertion_id and entry.reference_id == REFERENCE_ID
        assert entry.content == claim == link.step.conclusion
        assert entry.origin is AssertionOrigin.FIXED_STATEMENT
        assert link.step.rule is ProofRule.GIVEN and not link.step.premises
        assert link.step.inference_rule.literature_reference.locator == LOCATOR
        assert type(claim) is Relation and not isinstance(claim.lhs, TodaPrimaryGroup)
    for target in targets:
        assert not _typed_reference_steps(isolated, target)
    print('PHASE179_R12_ISOLATED_GIVEN_COUNT=6')
    print('PHASE179_R12_TARGET_GROUP_GIVEN_COUNT=0')


def test_screen_and_resolve_all_six(isolated, targets):
    for target in targets[1:]:
        screened = screen_independent_sources_for_derived_goal(isolated, goal=target)
        assert not _typed_reference_steps(screened, target)
        for key, claim in zip(ASSERTION_IDS, canonical_lemma514()):
            step, = linked_cited_steps(screened, claim)
            assert step == reconstruct_registered_goal(claim, screened, key, lambda goal: (),
                                                      lookup_mode='typed_reference')
            reversed_claim = Relation(claim.rhs, claim.lhs, RelationType.EQUALITY)
            assert not _typed_reference_steps(screened, reversed_claim)
            unlinked = replace(screened, proof_links=())
            assert not _typed_reference_steps(unlinked, claim)
    print('PHASE179_R12_SCREENED_EXACT_LOOKUP=VERIFIED')


@pytest.mark.parametrize('position,count', [(10300,0), (10400,0), (10500,6)])
def test_explicit_publication_order(isolated, targets, position, count):
    isolated.registry.add_reference(LiteratureEntry('test:ref', ReferenceKind.PROPOSITION,
        'test boundary', publication_position=position))
    isolated.registry.add_assertion(AssertionEntry('test:marker', 'test:ref', AssertionKind.STATEMENT,
        'test marker', origin=AssertionOrigin.SOURCE_ARCHIVE))
    screened = screen_shared_proof_context(isolated, goal=targets[1], citing_assertion_id='test:marker',
                                           explicit_publication_target=True)
    assert sum(len(_typed_reference_steps(screened,c)) for c in canonical_lemma514()) == count
    assert not _typed_reference_steps(screened, targets[1])


def test_explicit_merge_and_default_bridge_boundary(isolated, targets):
    merged = build_shared_typed_bridge(sources=(isolated,))
    screened = screen_independent_sources_for_derived_goal(merged, goal=targets[1])
    for claim in canonical_lemma514():
        step, = linked_cited_steps(screened, claim)
        assert step.rule is ProofRule.GIVEN
        assert step.inference_rule.literature_reference.locator == LOCATOR
    public = build_shared_typed_bridge()
    assert not any(a.assertion_id.endswith(ASSERTION_IDS) for a in public.registry._assertions.values())
    print('PHASE179_R12_PUBLIC_NEW_GIVEN_COUNT=0')


def test_actual_source_blob_drift_rejected(tmp_path):
    local = tmp_path / CHAPTER
    local.parent.mkdir(parents=True)
    local.write_bytes((ROOT/CHAPTER).read_bytes() + b'\n% unknown edit\n')
    with pytest.raises(ValueError, match='SOURCE_BLOB_DRIFT'):
        build_cited_lemma514_source(root=tmp_path)
```

## `phase179_r12_lemma514_source_isolated/run.ps1`

```powershell
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONUTF8 = '1'
    $env:PYTHONIOENCODING = 'utf-8'
    $env:GIT_PAGER = 'cat'
    $arguments = @('-B', '-m', 'phase179_r12_lemma514_source_isolated.audit')
    if ($DryRun) { $arguments += '--dry-run' }
    & python @arguments
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
```
