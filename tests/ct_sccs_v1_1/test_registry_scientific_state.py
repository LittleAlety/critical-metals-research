import json
from pathlib import Path

def test_all_legacy_packages_have_separate_scientific_fields():
    p=Path(__file__).resolve().parents[2]/'outputs/ct_sccs_v1_1/CURRENT_STATE_RECONCILED.json'
    rows=json.loads(p.read_text())['work_packages']
    assert len(rows)==80
    assert all(set(('execution','scientific_evidence','prediction_qualification','artifact_completeness','scope')) <= set(r) for r in rows.values())
    assert rows['WP057']['scientific_evidence']=='PROSPECTIVE_BLOCKED'
