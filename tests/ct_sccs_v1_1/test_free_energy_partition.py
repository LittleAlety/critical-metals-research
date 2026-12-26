import math,pytest
from ct_sccs.recovery import partition
from ct_sccs.ensemble import R_KJ

def test_degeneracy_and_offset():
    g,w=partition([-1e7,-1e7],[1,3])
    assert g==pytest.approx(-1e7-R_KJ*298.15*math.log(4))
    assert w==pytest.approx([.25,.75])
    with pytest.raises(ValueError): partition([0],[0])
