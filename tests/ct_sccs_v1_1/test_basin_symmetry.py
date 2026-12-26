import pytest
from ct_sccs.recovery import unique_basins

def test_search_count_not_degeneracy():
    r={'symmetry_basin_id':'a','G_kJ':0.}
    assert len(unique_basins([r,r,r]))==1
    with pytest.raises(ValueError): unique_basins([r,dict(r,G_kJ=1.)])
