import math,pytest
from ct_sccs.recovery import omitted_basin_shift
from ct_sccs.ensemble import R_KJ

def test_equal_missing_basin_and_extreme_energy():
    assert omitted_basin_shift(0,0)==pytest.approx(-R_KJ*298.15*math.log(2))
    assert omitted_basin_shift(0,-1e6)==pytest.approx(-1e6)
