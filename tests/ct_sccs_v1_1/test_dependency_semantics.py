from ct_sccs.recovery import dependency_satisfied

def test_closed_blockage_does_not_unlock_science():
    assert not dependency_satisfied(dict(execution='CLOSED',scientific_evidence='PROSPECTIVE_BLOCKED',artifact_completeness='VERIFIED',dependency_satisfied_for_production=False))
