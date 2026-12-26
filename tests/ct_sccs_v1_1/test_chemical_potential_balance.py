import pytest
from ct_sccs.recovery import grand_potential

def test_water_reservoir_cannot_be_omitted():
    with pytest.raises(ValueError): grand_potential(-10,{'water':1},{})
    assert grand_potential(-10,{'water':1},{'water':-10})==0
    assert grand_potential(-20,{'water':2},{'water':-10})==0
