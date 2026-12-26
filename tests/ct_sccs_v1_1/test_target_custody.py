from ct_sccs.recovery import custody_qualified

def test_hash_only_is_not_independent_custody():
    assert not custody_qualified({'sha256':'a'*64})
    assert not custody_qualified({'access_isolation_independently_verified':True})
