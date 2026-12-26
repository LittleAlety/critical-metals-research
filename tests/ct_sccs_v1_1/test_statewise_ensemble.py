from ct_sccs.recovery import statewise_partition

def test_partial_seed_state_is_retained():
    states={'La_LI':[0.,-10.],'La_LII':[0.],'Lu_LI':[0.],'Lu_LII':[0.]}
    out=statewise_partition(states)
    assert out['La_LI'] < -10 and out['Lu_LI']==0.
