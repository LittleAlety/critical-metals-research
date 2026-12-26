import numpy as np
from ct_sccs.recovery import four_state,multispecies_response,missing_partition_interval

def test_mixed_stoichiometry_slope_and_convexity():
    for x in np.linspace(-10,10,21):
        _,s,v=multispecies_response([0.,1.],[2,3],x)
        assert 2<=s<=3 and v>=0

def test_conditional_missing_partition_bound_covers_random_omissions():
    states=['La_LI','La_LII','Lu_LI','Lu_LII']
    bound=missing_partition_interval(-2.,dict.fromkeys(states,1.))
    from ct_sccs.ensemble import R_KJ
    rng=np.random.default_rng(716)
    for _ in range(100):
        shifts={s:-R_KJ*298.15*np.log1p(rng.random()) for s in states}
        corrected=-2+four_state(shifts)
        assert bound[0]<=corrected<=bound[1]
