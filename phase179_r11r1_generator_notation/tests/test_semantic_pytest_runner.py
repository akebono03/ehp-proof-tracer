"""Regression tests for a file and test directory with the same module name."""
import importlib
import os
from pathlib import Path
import subprocess
import sys
from types import ModuleType

import pytest

from phase179_r11r1_generator_notation.semantic_pytest_runner import require_canonical_module


def test_same_named_namespace_does_not_hide_production_module(tmp_path):
    name = 'semantic_identity_fixture'
    source = tmp_path / (name + '.py')
    source.write_text('def _element():\n    return 42\n', encoding='utf-8')
    suite = tmp_path / name
    suite.mkdir()
    test = suite / 'test_identity.py'
    test.write_text('from semantic_identity_fixture import _element\n\n'
                    'def test_element():\n    assert _element() == 42\n', encoding='utf-8')
    # Run in a fresh process: importing the parent in this pytest session
    # would mask the collection problem under examination.
    script = (
        'import sys\nfrom pathlib import Path\n'
        'from phase179_r11r1_generator_notation.semantic_pytest_runner import require_canonical_module\n'
        'module = require_canonical_module("semantic_identity_fixture", Path(sys.argv[1]))\n'
        'import pytest\n'
        'code = pytest.main(["-q", "-p", "no:cacheprovider", "--import-mode=prepend", sys.argv[2]])\n'
        'assert sys.modules["semantic_identity_fixture"] is module\n'
        'raise SystemExit(code)\n'
    )
    root = Path(__file__).resolve().parents[2]
    env = os.environ.copy()
    env['PYTHONPATH'] = os.pathsep.join((str(tmp_path), str(root)))
    env.pop('PYTEST_ADDOPTS', None)
    env.pop('PYTEST_PLUGINS', None)
    result = subprocess.run([sys.executable, '-B', '-c', script, str(source), str(test)],
                            cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr
    assert '1 passed' in result.stdout


def test_preexisting_namespace_is_rejected(tmp_path, monkeypatch):
    name = 'semantic_wrong_namespace_fixture'
    source = tmp_path / (name + '.py')
    source.write_text('def _element():\n    return 42\n', encoding='utf-8')
    namespace = ModuleType(name)
    namespace.__spec__ = importlib.machinery.ModuleSpec(name, loader=None, is_package=True)
    monkeypatch.setitem(sys.modules, name, namespace)
    with pytest.raises(RuntimeError, match='NONCANONICAL_SEMANTIC_MODULE'):
        require_canonical_module(name, source)
    assert sys.modules[name] is namespace
