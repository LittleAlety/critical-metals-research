"""Small deterministic regression tests for U388-B1."""
import unittest
import math
import numpy as np
from scipy.optimize import brentq, least_squares

from scripts.u388.u388_b0_forward import solve


class U388B1Tests(unittest.TestCase):
    def test_independent_generator_and_forward_solver_agree(self):
        L, C, phi = 0.16, 0.001, 1.0
        ks = {2: 2.0e3, 3: 2.0e4, 4: 1.0e5}
        def state(x):
            terms = {n: k*x**n for n,k in ks.items()}
            D = sum(terms.values())
            N = sum(n*v for n,v in terms.items())
            return D, x + C*N/(1+phi*D)-L
        x = brentq(lambda v: state(v)[1], 0.0, L, xtol=1e-14)
        d_independent = state(x)[0]
        _, d_repo, residual = solve(L, C, phi, list(ks.items()))
        self.assertTrue(math.isclose(d_independent, d_repo, rel_tol=1e-11, abs_tol=1e-12))
        self.assertLess(abs(residual), 1e-10)

    def test_broad_ligand_span_recovers_noiseless_coefficients(self):
        ks = {2: 2.0e3, 3: 2.0e4, 4: 1.0e5}
        rows = [(L,C,phi) for L in (0.06,0.10,0.16,0.24,0.32,0.40)
                for C in (0.0002,0.001,0.002) for phi in (0.5,1.0,2.0)]
        def independent(row):
            L,C,phi=row
            def state(x):
                terms={n:k*x**n for n,k in ks.items()}
                d=sum(terms.values())
                return d, x+C*sum(n*v for n,v in terms.items())/(1+phi*d)-L
            x=brentq(lambda v: state(v)[1],0.0,L,xtol=1e-14)
            return state(x)[0]
        y=np.array([independent(row) for row in rows])
        def residual(logk):
            pred=np.array([solve(*row,[(n,float(np.exp(v))) for n,v in zip((2,3,4),logk)])[1] for row in rows])
            return np.log(pred)-np.log(y)
        fit=least_squares(residual,np.full(3,np.log(1e4)),max_nfev=1000)
        self.assertTrue(fit.success, fit.message)
        recovered=np.exp(fit.x)
        for actual,expected in zip(recovered,(ks[2],ks[3],ks[4])):
            self.assertLess(abs(actual/expected-1.0),1e-5)


if __name__ == "__main__":
    unittest.main()
