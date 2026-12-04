import numpy as np
from cpfe.thermo import state_summary, partition_from_states

def test_state_summary():
    ld, mean, var = state_summary(np.log([2.,3.]), np.array([2.,3.]), np.log(.5))
    assert np.isfinite(ld) and 2 <= mean <= 3 and var >= 0

def test_partition():
    assert np.isclose(partition_from_states(np.array([2.,3.]), .5, np.array([1.,2.])), 1.75)
