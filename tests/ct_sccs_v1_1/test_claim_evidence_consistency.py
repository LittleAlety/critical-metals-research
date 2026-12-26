from ct_sccs.recovery import claims_supported

def test_missing_evidence_or_unsupported_status_rejected():
    assert not claims_supported([{'status':'SUPPORTED','evidence_ids':['ML3']}],['ML1'])
    assert not claims_supported([{'status':'PROPOSED','evidence_ids':['ML1']}],['ML1'])
