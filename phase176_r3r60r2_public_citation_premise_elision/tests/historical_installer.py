"""Run the original installer contracts in their exact historical checkout."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree


REVISION = '471d79109d3054b088c7f910372b5f4f6cd5efa1'
ROOT = Path(__file__).resolve().parents[2]
TESTS = {
    'phase176_r3r56r3_public_cited_source_display/tests/test_connection.py': (
        'c3bae2bbba478fb1e01f89d24f6ae9f724c27e83',
        ('test_two_exact_replacements_are_idempotent',),
    ),
    'phase176_r3r57r1_public_composite_hopf_display/tests/test_connection.py': (
        '2c52fa12f664849370303b5eae9ba45667ea14bf',
        ('test_exact_replacements_are_idempotent_and_reject_unknown_bytes',
         'test_previous_public_source_connection_is_preserved'),
    ),
    'phase176_r3r58r1_public_finite_cyclic_lift_display/tests/test_connection.py': (
        '64d4a9a7964a6d9731c2ceb7e33b4de291cd1366',
        ('test_exact_replacements_and_unknown_bytes', 'test_prior_stage_is_preserved'),
    ),
    'phase176_r3r59r4_public_definitional_suspension_elision/tests/test_connection.py': (
        'c8d8bbf42a90c8797c232ffd4c1951ca255a58d6',
        ('test_exact_replacements_and_unknown_bytes', 'test_prior_stage_is_exact_and_restored'),
    ),
    'phase176_r3r60r2_public_citation_premise_elision/tests/test_connection.py': (
        'e6f416bfb0e9a9693a676428f88acf23bf78fe72',
        ('test_exact_replacements_and_unknown_bytes', 'test_prior_stage_is_exact_and_restored'),
    ),
}


def _git(repo, env, *args):
    return subprocess.check_output(
        ['git', '-C', str(repo), *args], env=env,
        stderr=subprocess.STDOUT,
    ).decode('utf-8', errors='replace').strip()


def _case_key(path, name):
    return path.removesuffix('.py').replace('/', '.') + '::' + name


def _check_checkout(repo, env):
    assert _git(repo, env, 'rev-parse', 'HEAD') == REVISION
    assert _git(repo, env, 'branch', '--show-current') == 'develop'
    assert not _git(repo, env, 'status', '--porcelain', '--untracked-files=all')
    for path, (pin, _) in TESTS.items():
        assert _git(repo, env, 'rev-parse', 'HEAD:' + path) == pin, path


def _read_results(xml, code, output):
    expected = {_case_key(path, name) for path, (_, names) in TESTS.items() for name in names}
    results = {}
    assert code in (0, 1) and xml.is_file(), output
    for case in ElementTree.parse(xml).iter('testcase'):
        key = case.attrib['classname'] + '::' + case.attrib['name']
        assert key in expected and key not in results, key
        bad = [child for child in case if child.tag in ('failure', 'error', 'skipped')]
        assert len(bad) <= 1, key
        results[key] = (bad[0].tag, bad[0].text or bad[0].get('message', '')) if bad else ('passed', '')
    assert set(results) == expected, output
    assert (code == 0) == all(status == 'passed' for status, _ in results.values()), output
    return results


def _replay():
    env = dict(os.environ, GIT_OPTIONAL_LOCKS='0', PYTHONDONTWRITEBYTECODE='1')
    # Do not inherit a caller's index, checkout, or pytest selection.
    for key in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_COMMON_DIR', 'GIT_INDEX_FILE',
                'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES', 'GIT_PREFIX',
                'PYTEST_ADDOPTS', 'PYTEST_CURRENT_TEST', 'PYTEST_PLUGINS'):
        env.pop(key, None)
    assert _git(ROOT, env, 'cat-file', '-t', REVISION) == 'commit'
    with TemporaryDirectory(prefix='ehp_hist_') as folder:
        temp = Path(folder)
        repo = temp / 'r'
        subprocess.run(
            ['git', '-c', 'core.longpaths=true', 'clone', '--shared', '--no-checkout',
             '--no-tags', '--', str(ROOT), str(repo)], env=env, check=True,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        _git(repo, env, 'config', 'core.longpaths', 'true')
        _git(repo, env, 'checkout', '-B', 'develop', REVISION)
        _check_checkout(repo, env)
        artifacts = temp / 'artifacts'
        artifacts.mkdir()
        env.update(PYTHONPATH=str(repo), LOCALAPPDATA=str(artifacts))
        xml = temp / 'historical.xml'
        nodeids = [path + '::' + name for path, (_, names) in TESTS.items() for name in names]
        run = subprocess.run(
            [sys.executable, '-B', '-m', 'pytest', '-q', '--tb=short',
             '-p', 'no:cacheprovider', '--import-mode=importlib',
             '--junitxml', str(xml), *nodeids],
            cwd=repo, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
        output = run.stdout.decode('utf-8', errors='replace')
        _check_checkout(repo, env)
        return _read_results(xml, run.returncode, output)


def assert_historical_installer(request):
    """Replay once per pytest session; report the original test's own outcome."""
    path = Path(request.node.path).resolve().relative_to(ROOT).as_posix()
    key = _case_key(path, request.node.name)
    assert path in TESTS and request.node.name in TESTS[path][1], key
    config = request.config
    cache_key = '_ehp_r60r2_historical_installer_results'
    if not hasattr(config, cache_key):
        try:
            result = _replay()
        except Exception as exc:
            result = exc
        setattr(config, cache_key, result)
    result = getattr(config, cache_key)
    if isinstance(result, Exception):
        raise AssertionError('Historical installer replay failed: ' + repr(result)) from result
    status, detail = result[key]
    assert status == 'passed', key + ': ' + status + '\n' + detail
