"""Regression tests for U391-A structural identifiability proof."""
import os
import sys
import unittest
import numpy as np

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(ROOT,"scripts","u391"))
import u391_a_identifiability as u391  # noqa: E402

class U391AIdentifiabilityTests(unittest.TestCase):
    def setUp(self):
        self.C0=np.array([5e-4,8e-4,3e-4])
        self.K2=np.array([2e3,1.2e3,5e2])
        self.K3=np.array([2e4,8e3,1.2e4])
        self.gamma=.85; self.kH=.70; self.phi=1.
        self.LT=[.06,.10,.16,.24,.32,.40]
        self.fixed=[(lt,1.) for lt in self.LT]
        self.crossed=[(lt,a) for a in (.5,1.,2.) for lt in self.LT]
        self.theta8=np.r_[np.log(self.K2),np.log(self.K3),np.log(self.gamma),np.log(self.kH)]
        self.theta7=np.r_[np.log(self.K2),np.log(self.K3),np.log(self.kH)]

    def test_mass_balance_and_unique_root_derivative(self):
        r=u391.solve_condition(.16,self.C0,self.K2,self.K3,phi=self.phi,
            gamma=self.gamma,kH=self.kH,aH=1.)
        self.assertLess(abs(r["ligand_balance_residual_M"])/.16,1e-12)
        self.assertGreaterEqual(r["transformed_balance_derivative"],1.)
        self.assertTrue(all(d>0 for d in r["D"]))

    def test_exact_gamma_beta_scale_gauge(self):
        c=1.3
        alt=np.r_[np.log(self.K2/c**2),np.log(self.K3/c**3),
                  np.log(self.gamma*c),np.log(self.kH)]
        y0=u391.predict_logD(self.theta8,self.crossed,self.C0,self.phi,True)
        y1=u391.predict_logD(alt,self.crossed,self.C0,self.phi,True)
        self.assertLess(np.max(np.abs(y0-y1)),1e-10)

    def test_fixed_acid_kh_scale_gauge(self):
        c=.9; kh_alt=(1+self.kH)/c-1.
        alt=np.r_[np.log(self.K2/c**2),np.log(self.K3/c**3),np.log(kh_alt)]
        y0=u391.predict_logD(self.theta7,self.fixed,self.C0,self.phi,False)
        y1=u391.predict_logD(alt,self.fixed,self.C0,self.phi,False)
        self.assertLess(np.max(np.abs(y0-y1)),1e-10)

    def test_acid_crossing_removes_kh_null_direction_when_gamma_fixed(self):
        jf=u391.numerical_jacobian(self.theta7,self.fixed,self.C0,self.phi,False)
        jc=u391.numerical_jacobian(self.theta7,self.crossed,self.C0,self.phi,False)
        self.assertEqual(u391.rank_summary(jf)["rank"],6)
        self.assertEqual(u391.rank_summary(jc)["rank"],7)

    def test_gamma_remains_unidentified_even_with_acid_crossing(self):
        j=u391.numerical_jacobian(self.theta8,self.crossed,self.C0,self.phi,True)
        r=u391.rank_summary(j)
        self.assertEqual(r["rank"],7); self.assertEqual(r["nullity"],1)

    def test_acid_water_covariation_is_rank_deficient(self):
        col=np.column_stack((np.ones(3),[.5,1.,2.],[.25,.5,1.]))
        ind=np.column_stack((np.ones(3),[.5,1.,2.],[1.,.5,1.5]))
        self.assertEqual(np.linalg.matrix_rank(col),2)
        self.assertEqual(np.linalg.matrix_rank(ind),3)

    def test_single_aggregate_loading_cannot_resolve_three_metal_fractions(self):
        r=u391.solve_condition(.16,self.C0,self.K2,self.K3,phi=self.phi,
            gamma=self.gamma,kH=self.kH,aH=1.)
        w=np.asarray(r["Corg_M"]).reshape(1,-1)
        self.assertEqual(np.linalg.matrix_rank(w),1)
        self.assertEqual(w.shape[1]-np.linalg.matrix_rank(w),2)

    def test_known_other_ligand_sink_is_accounted_for(self):
        other=.005
        r=u391.solve_condition(.16,self.C0,self.K2,self.K3,phi=self.phi,
            gamma=self.gamma,kH=self.kH,aH=1.,L_other=other)
        self.assertAlmostEqual(r["L_other_M"],other)
        self.assertLess(abs(r["ligand_balance_residual_M"])/.16,1e-12)

    def test_randomized_mass_balance_residuals(self):
        rng=np.random.default_rng(39101); worst=0.
        for _ in range(100):
            m=int(rng.integers(1,6))
            c0=10.**rng.uniform(-5,-2,m)
            k2=10.**rng.uniform(1,4,m); k3=10.**rng.uniform(1,4,m)
            lt=float(10.**rng.uniform(-2,np.log10(.4)))
            r=u391.solve_condition(lt,c0,k2,k3,
                phi=float(10.**rng.uniform(-.3,.3)),
                gamma=float(rng.uniform(.5,1.2)),
                kH=float(rng.uniform(0,2)),aH=float(rng.uniform(0,2)),
                kW=float(rng.uniform(0,1)),aW=float(rng.uniform(0,1)))
            worst=max(worst,abs(r["ligand_balance_residual_M"])/lt)
        self.assertLess(worst,1e-10)

if __name__=="__main__":
    unittest.main()
