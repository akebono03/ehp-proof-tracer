"""Run the legacy semantic tests with the real production module preloaded."""
from __future__ import annotations

import argparse
import importlib
import importlib.util
from pathlib import Path
import sys

from phase179_r11r1_generator_notation.apply import ROOT, blob, normalize, reviewed_sources

MODULE = 'phase165_r12_r34_r2_semantic_narrative'
TEST = MODULE + '/test_r12_r34_r2.py'
TEST_BLOB = '03a77776546b5482aa19489b411f99728f8c8714'


def require_canonical_module(name, expected):
    """Load the exact source file, never the similarly named test namespace."""
    expected = expected.resolve()
    spec = importlib.util.find_spec(name)
    if spec is None or spec.origin is None or Path(spec.origin).resolve() != expected:
        raise RuntimeError('NONCANONICAL_SEMANTIC_MODULE:' + name)
    module = importlib.import_module(name)
    origin = getattr(module, '__file__', None)
    if origin is None or Path(origin).resolve() != expected:
        raise RuntimeError('NONCANONICAL_LOADED_SEMANTIC_MODULE:' + name)
    return module


def preflight():
    if Path.cwd().resolve() != ROOT.resolve():
        raise RuntimeError('REPOSITORY_ROOT_REQUIRED')
    target = ROOT / (MODULE + '.py')
    raw = target.read_bytes()
    _, after = reviewed_sources(MODULE + '.py', raw)
    if raw != after:
        raise RuntimeError('R11R1_SEMANTIC_RENDERER_NOT_APPLIED')
    test_text, _ = normalize((ROOT / TEST).read_bytes())
    if TEST_BLOB not in (blob(test_text.encode('utf-8')),
                         blob(test_text.replace('\n', '\r\n').encode('utf-8'))):
        raise RuntimeError('UNREVIEWED_SEMANTIC_TEST_SOURCE')
    from phase176_r3r46r1_prior_group_availability.pytest_runner import canonical_hopf_modules
    canonical_hopf_modules()
    module = require_canonical_module(MODULE, target)
    for name in ('_element', '_group', 'semantic_completed_lines'):
        if not callable(getattr(module, name, None)):
            raise RuntimeError('SEMANTIC_CALLABLE_MISSING:' + name)
    print('PHASE179_R11R1R3_CANONICAL_SEMANTIC_MODULE=' + str(target.resolve()), flush=True)
    return module


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check-only', action='store_true')
    args = parser.parse_args()
    module = preflight()
    if args.check_only:
        return 0
    import pytest

    # importlib mode may overwrite the preloaded module while importing
    # the same-named test directory. Only this legacy suite uses prepend.
    code = int(pytest.main(['-q', '-p', 'no:cacheprovider', '--import-mode=prepend',
                            str(ROOT / TEST)]))
    if sys.modules.get(MODULE) is not module:
        raise RuntimeError('SEMANTIC_MODULE_IDENTITY_CHANGED_DURING_PYTEST')
    return code


if __name__ == '__main__':
    raise SystemExit(main())
