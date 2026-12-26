from ct_sccs.recovery import method_eligible

def test_target_agreement_cannot_qualify_method():
    assert not method_eligible({'target_selection_used':True,'discrepancy_kJ':.45})
    r=dict(independent_geometry_benchmark_passed=True,independent_energy_benchmark_passed=True,target_selection_used=True,external_benchmark_evidence_ids=['geometry','energy'])
    assert not method_eligible(r)
    r['target_selection_used']=False
    assert method_eligible(r)
