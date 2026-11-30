"""Apply two complete reviewed function replacements, preserving all other bytes."""
from pathlib import Path
import ast
import hashlib
import os
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(__file__).resolve().parent
HEAD = '791f1929e6c5dd8afec2a4d40d3402e994229d06'
CHANGES = {
    'phase165_r52_r9_shared_math.py': ('f4035cf50919cd034237f049a87bfa20b9f8d74b', 'build_shared_typed_bridge'),
    'phase179_r12_lemma514_source_isolated/tests/test_source.py': ('5abdcd76089fa4187a19332440b12d71ecfae242', 'test_explicit_merge_and_default_bridge_boundary'),
}
PINS = {
    'phase179_r12_lemma514_source_isolated/source.py': '474bc8e3a23b3fa7b1bd3a8843a9f86549b6748c',
    'phase179_r12_lemma514_source_isolated/source_contract.py': '2c740b034be09f0def970560a6871a0a7cb3ac04',
    'phase179_r12_lemma514_source_isolated/tests/test_source_contract.py': 'd2640399cc3357f7fa97b8b3f74d9cc8453732d4',
    'phase179_r11_lemma513_public_completion/tests/test_public.py': 'f147907c27e4c96042a8cf11719a80baf77cb764',
    'phase179_r1_source_first_audit/audit.py': '8bc6a616e466803836623fd20b5a5a9f4b9ae201',
    'phase178_r1_k6_source_first_audit/audit.py': '4990d6ab37de46860a375d4d7a17207ed2daeb05',
    'phase165_r52_r12_component_bridge.py': '0b1ae4f9f2efb687d499870e740ab29d63d0e46a',
    'phase166_r3l_reference_order.py': 'faefcf0620f92bdf7f6222814467375a075cccf6',
    'phase166_r3p_position_binding.py': '45d28e26e7664cd0d32c1d47098e658dc18eab05',
    'phase176_r3r46r1_prior_group_availability/pytest_runner.py': 'd1837d266f4a288dacc7ccbfa70671f537600b76',
    'sources/toda/Toda_05_2.tex': '579661138928499ba04a51327f686d9b971b5314',
    'phase163_r4_r94_output/manifest.json': '8f6fc9bdcb28e7eb038d2a01cedcbbbcc2bc2457',
    'data/sphere.csv': 'b7e98a4469e0dcf2c5ea16691a7225951fd36395',
    'data/HyoujiGen.csv': '26f33db0c83ba7f151433583fe861598399cbe6a',
}


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def gt(*args):
    return os.fsdecode(git(*args)).strip()


def blob(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()


def normalize(raw):
    eol = '\r\n' if b'\r\n' in raw else '\n'
    lf = raw.replace(b'\r\n', b'\n')
    require(b'\r' not in lf and (eol == '\n' or b'\n' not in raw.replace(b'\r\n', b'')), 'MIXED_LINE_ENDINGS')
    return lf.decode('utf-8'), eol


def template(name, version):
    return (PACKAGE / 'full' / (name + '_' + version + '.py.txt')).read_text(encoding='utf-8').rstrip('\n')


def function_text(source, name):
    nodes = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
    require(len(nodes) == 1, 'FUNCTION_NOT_UNIQUE:' + name)
    return ast.get_source_segment(source, nodes[0])


def updated_source(raw, committed, pin, name):
    require(blob(committed) == pin, 'COMMITTED_BLOB_CHANGED:' + name)
    base, _ = normalize(committed)
    text, eol = normalize(raw)
    old, new = template(name, 'BEFORE'), template(name, 'FULL')
    require(function_text(base, name) == old and base.count(old) == 1, 'BASE_FUNCTION_CHANGED:' + name)
    changed = base.replace(old, new, 1)
    require(function_text(changed, name) == new, 'NEW_FUNCTION_MISMATCH:' + name)
    require(text in (base, changed), 'UNREVIEWED_WORKTREE_BYTES:' + name)
    return changed.replace('\n', eol).encode('utf-8')


def planned_changes():
    require(Path(gt('rev-parse','--show-toplevel')).resolve() == ROOT, 'WRONG_ROOT')
    require(gt('branch','--show-current') == 'develop', 'DEVELOP_REQUIRED')
    require(gt('rev-parse','HEAD') == gt('rev-parse','origin/develop') == HEAD, 'REVIEWED_HEAD_REQUIRED:' + HEAD)
    require(not git('diff','--cached','--name-only'), 'STAGED_CHANGES_REQUIRE_REVIEW')
    changed = set(os.fsdecode(git('diff','--name-only','-z','HEAD')).split('\0')) - {''}
    require(changed <= set(CHANGES), 'UNRELATED_TRACKED_CHANGES:' + repr(sorted(changed)))
    untracked = set(os.fsdecode(git('ls-files','--others','--exclude-standard','-z')).split('\0')) - {''}
    require(all(p.startswith(PACKAGE.name+'/') for p in untracked), 'UNRELATED_UNTRACKED_FILES')
    require(not os.environ.get('PYTEST_ADDOPTS','').strip(), 'PYTEST_ADDOPTS_REQUIRES_REVIEW')
    for path, pin in PINS.items():
        raw = (ROOT/path).read_bytes()
        lf = raw.replace(b'\r\n',b'\n')
        require(gt('rev-parse','HEAD:'+path) == pin and pin in {blob(v) for v in (raw,lf,lf.replace(b'\n',b'\r\n'))}, 'SOURCE_PIN_CHANGED:'+path)
    result = {}
    for path,(pin,name) in CHANGES.items():
        raw = (ROOT/path).read_bytes()
        result[path] = (raw, updated_source(raw,git('show','HEAD:'+path),pin,name))
    git('diff','--check')
    return result


def apply_changes(changes):
    require(all((ROOT/p).read_bytes() == old for p,(old,new) in changes.items()), 'SOURCE_CHANGED_DURING_PREFLIGHT')
    for path,(old,new) in changes.items():
        if old != new:
            (ROOT/path).write_bytes(new)
    require(all(old == new for old,new in planned_changes().values()), 'PATCH_NOT_IDEMPOTENT')
