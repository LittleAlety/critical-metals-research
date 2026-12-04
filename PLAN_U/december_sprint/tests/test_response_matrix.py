import numpy as np
from cpfe.response_matrix import svd_diagnostics, second_order_minors

def test_rank_one():
    J = np.outer(np.array([1.,2.,3.]), np.array([2.,-1.,.5]))
    assert svd_diagnostics(J)["numerical_rank"] == 1
    assert max(abs(x[-1]) for x in second_order_minors(J)) < 1e-12
