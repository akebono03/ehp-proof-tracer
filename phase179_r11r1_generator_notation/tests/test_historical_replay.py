"""Test replay-evidence validation; these fixtures do not certify real history."""
import pytest

from phase179_r11r1_generator_notation.historical_replay import EXPECTED, read_cases, verify_results


def test_exact_failure_equivalence_and_historical_pass_required():
    all_pass = {name: ('pass', '') for name in EXPECTED}
    current = (1, dict(EXPECTED))
    historical = (0, all_pass)
    verify_results(current, current, historical)
    with pytest.raises(RuntimeError, match='R11_BASELINE_NOT_EQUIVALENT'):
        verify_results(current, historical, historical)
    with pytest.raises(RuntimeError, match='R60R2_HISTORICAL_REPLAY_NOT_PASS'):
        verify_results(current, current, current)
    changed = dict(EXPECTED)
    changed['test_prior_stage_is_preserved'] = ('failure', 'ValueError: other')
    with pytest.raises(RuntimeError, match='CURRENT_FAILURE_SIGNATURE_CHANGED'):
        verify_results((1, changed), current, historical)


def test_junit_inventory_rejects_skip_error_and_duplicate(tmp_path):
    import xml.etree.ElementTree as ET

    path = tmp_path / 'junit.xml'
    root = ET.Element('testsuite')
    for name, (status, message) in EXPECTED.items():
        node = ET.SubElement(root, 'testcase', name=name)
        if status == 'failure':
            ET.SubElement(node, 'failure', message=message)
    ET.ElementTree(root).write(path, encoding='utf-8')
    assert read_cases(path) == EXPECTED
    for tag in ('skipped', 'error'):
        node = ET.SubElement(root[0], tag)
        ET.ElementTree(root).write(path, encoding='utf-8')
        with pytest.raises(RuntimeError, match='HISTORICAL_SKIP_OR_ERROR'):
            read_cases(path)
        root[0].remove(node)
    node = ET.SubElement(root, 'testcase', name=root[0].attrib['name'])
    ET.ElementTree(root).write(path, encoding='utf-8')
    with pytest.raises(RuntimeError, match='DUPLICATE_HISTORICAL_CASE'):
        read_cases(path)
    root.remove(node)
    root.remove(root[0])
    ET.ElementTree(root).write(path, encoding='utf-8')
    with pytest.raises(RuntimeError, match='HISTORICAL_TEST_INVENTORY_CHANGED'):
        read_cases(path)
