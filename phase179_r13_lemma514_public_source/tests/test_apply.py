"""Exact reviewed function replacements; no production imports are required."""
import pytest

from phase179_r13_lemma514_public_source.apply import blob, template, updated_source


@pytest.mark.parametrize('name', ['build_shared_typed_bridge', 'test_explicit_merge_and_default_bridge_boundary'])
@pytest.mark.parametrize('eol', ['\n','\r\n'])
def test_complete_function_replacement_and_rejection(name,eol):
    old=template(name,'BEFORE')
    new=template(name,'FULL')
    committed=('\n'+old+'\n\ndef untouched():\n    return 1\n').encode('utf-8')
    raw=committed.decode('utf-8').replace('\n',eol).encode('utf-8')
    expected=('\n'+new+'\n\ndef untouched():\n    return 1\n').replace('\n',eol).encode('utf-8')
    assert updated_source(raw,committed,blob(committed),name)==expected
    assert updated_source(expected,committed,blob(committed),name)==expected
    with pytest.raises(RuntimeError,match='UNREVIEWED_WORKTREE_BYTES'):
        updated_source(raw+('# unreviewed'+eol).encode(),committed,blob(committed),name)
    with pytest.raises(RuntimeError,match='COMMITTED_BLOB_CHANGED'):
        updated_source(raw,committed,'0'*40,name)
