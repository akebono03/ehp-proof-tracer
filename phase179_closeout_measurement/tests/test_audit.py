from types import SimpleNamespace
from unittest.mock import patch

import pytest

from phase179_closeout_measurement import audit
from phase179_closeout_measurement.audit import CASES, TARGETS, BOUNDARY, completed, scope, ROOT


def test_registered_scope():
    inventory = scope(ROOT/'data/sphere.csv',lambda n,k:n>=k+2)
    assert inventory['nonstable_7']==TARGETS[:-1]
    assert inventory['stable_base_7']==(9,7)
    assert inventory['stable_base_6']==BOUNDARY
    assert len(CASES)==9
    assert all(n>9 and k==7 for n,k in inventory['higher_registered_stable_7_not_measured'])


def test_complete_gate_requires_every_trust_condition():
    row = dict(status='complete',web_key='generic-complete-proof',trust_verified=True,
               open_goal_count=0,target_given_count=0,typed_root_matches=True,model_citation_count=6)
    assert completed(row)
    for key,value in (('status','partial'),('web_key','generic-partial-proof'),('trust_verified',False),
                      ('open_goal_count',1),('target_given_count',1),('typed_root_matches',False),
                      ('model_citation_count',0)):
        assert not completed(dict(row,**{key:value}))


def test_reviewed_diff_accepts_only_pinned_historical_eof():
    old = SimpleNamespace(returncode=2,
                          stdout=(audit.REVIEWED_WHITESPACE + '\n').encode('utf-8'), stderr=b'')
    clean = SimpleNamespace(returncode=0, stdout=b'', stderr=b'')
    with patch.object(audit, 'gt', return_value=audit.REVIEWED_DOC_BLOB), \
         patch.object(audit.subprocess, 'run', side_effect=(old, clean)) as run:
        audit.check_reviewed_diff()
    assert run.call_count == 2
    assert run.call_args_list[0].args[0][-2:] == [audit.BASE, audit.REVIEWED_HEAD]
    assert run.call_args_list[1].args[0][-1] == audit.REVIEWED_HEAD


def test_reviewed_diff_rejects_other_errors_and_new_whitespace():
    old = SimpleNamespace(returncode=2,
                          stdout=(audit.REVIEWED_WHITESPACE + '\n').encode('utf-8'), stderr=b'')
    other = SimpleNamespace(returncode=2,
                            stdout=b'other.py:1: trailing whitespace.\n', stderr=b'')
    mixed = SimpleNamespace(returncode=2, stdout=old.stdout + other.stdout, stderr=b'')
    with patch.object(audit, 'gt', return_value=audit.REVIEWED_DOC_BLOB):
        for result in (other, mixed):
            with patch.object(audit.subprocess, 'run', return_value=result):
                with pytest.raises(RuntimeError, match='UNREVIEWED_HISTORICAL_DIFF_CHECK'):
                    audit.check_reviewed_diff()
        with patch.object(audit.subprocess, 'run', side_effect=(old, other)):
            with pytest.raises(RuntimeError, match='NEW_DIFF_CHECK_FAILED'):
                audit.check_reviewed_diff()
    with patch.object(audit, 'gt', return_value='wrong'):
        with pytest.raises(RuntimeError, match='REVIEWED_DOCUMENT_BLOB_MISMATCH'):
            audit.check_reviewed_diff()
