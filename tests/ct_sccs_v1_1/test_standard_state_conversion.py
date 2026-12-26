import pytest
from ct_sccs.recovery import standard_state_shift,reaction_standard_state_shift

def test_1atm_to_1M():
    assert standard_state_shift()==pytest.approx(7.92587,abs=.001)
    assert reaction_standard_state_shift([-1,-1,1])==-standard_state_shift()
    assert reaction_standard_state_shift([-1,1])==0
