import numpy as np
from ct_sccs.recovery import interaction_variance

def test_common_mode_cancels():
    assert interaction_variance(np.ones((4,4)))==0
    assert interaction_variance(np.eye(4))==4
