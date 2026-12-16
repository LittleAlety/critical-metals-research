import unittest
import numpy as np
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts' / 'u391'))
from u392_g_selectivity_bounds import (
    A, NAMES, fractional_bounds, distribution_selectivity_bounds, synthetic_demo
)

class U392GTests(unittest.TestCase):
    def setUp(self):
        rng=np.random.default_rng(17)
        self.c=rng.uniform(.3,1.4,len(NAMES))
        self.y=A@self.c
        self.delta=.02*self.y
        self.num=np.zeros(len(NAMES)); self.num[8:11]=1
        self.den=np.zeros(len(NAMES)); self.den[11:14]=1

    def test_fractional_interval_contains_generating_ratio(self):
        r=fractional_bounds(A,self.y,self.delta,self.num,self.den)
        truth=float(self.num@self.c/(self.den@self.c))
        self.assertEqual(r["status"],"BOUNDED")
        self.assertLessEqual(r["lower"],truth+1e-8)
        self.assertGreaterEqual(r["upper"],truth-1e-8)
        self.assertGreater(r["minimum_denominator"],0)

    def test_distribution_factor_includes_generating_value(self):
        aqn=(.08,.084); aqb=(.095,.101)
        r=distribution_selectivity_bounds(A,self.y,self.delta,self.num,self.den,aqn,aqb)
        truth=(self.num@self.c/.082)/(self.den@self.c/.098)
        self.assertEqual(r["status"],"BOUNDED")
        self.assertLessEqual(r["alpha_interval"][0],truth+1e-8)
        self.assertGreaterEqual(r["alpha_interval"][1],truth-1e-8)

    def test_zero_denominator_is_not_reported_as_finite(self):
        d=self.delta.copy(); d[4]=self.y[4]
        r=fractional_bounds(A,self.y,d,self.num,self.den)
        self.assertEqual(r["status"],"DENOMINATOR_NOT_STRICTLY_POSITIVE")

    def test_infeasible_observation_intervals_detected(self):
        y=self.y.copy(); y[0]+=100
        d=np.zeros_like(y)
        r=fractional_bounds(A,y,d,self.num,self.den)
        self.assertEqual(r["status"],"INFEASIBLE")

    def test_invalid_aqueous_interval_rejected(self):
        with self.assertRaises(ValueError):
            distribution_selectivity_bounds(A,self.y,self.delta,self.num,self.den,(0,.1),(.1,.2))

    def test_reproducible_demo_and_model_scope(self):
        r=synthetic_demo()
        self.assertEqual(r["classification"],"SYNTHETIC_TWO_METAL_LINEAR_FRACTIONAL_BOUND")
        self.assertIn("No experimental D values are fitted.",r["limitations"])

if __name__=="__main__": unittest.main()
