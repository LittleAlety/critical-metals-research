import sys, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'reference'))
from u32_reference import minors2,ligand_moments,cpfe_jacobian,differential_sigma,information_gain

class ReferenceTests(unittest.TestCase):
    def test_nonzero_direct_term_no_rank_increase(self):
        a=np.outer([1,2],[1,1]); j=a+a
        self.assertEqual(np.linalg.matrix_rank(j),1)
        np.testing.assert_allclose(minors2(j),0)
    def test_rank_two(self):
        np.testing.assert_allclose(minors2(np.eye(2)),[1])
    def test_ligand_limit(self):
        m,v,r=ligand_moments([0,3],[1-1e-8,1e-8]); self.assertAlmostEqual(r,3,places=6)
        self.assertLessEqual(r,3-m+1e-12)
    def test_zero_mean(self):
        self.assertEqual(ligand_moments([0,3],[1,0]),(0,0,None))
    def test_moment_bound_random(self):
        rng=np.random.default_rng(13)
        for _ in range(100):
            n=rng.uniform(0,5,4); w=rng.dirichlet(np.ones(4)); m,v,r=ligand_moments(n,w)
            self.assertGreaterEqual(r,0); self.assertLessEqual(r,max(n)-m+1e-12)
    def test_cpfe_against_independent_solve(self):
        # Two metals with multiple states and nonzero acid inventory, theta != 1.
        nu=np.array([[1.,3.],[2.,4.]]); k=np.array([[2.,50.],[4.,100.]])
        theta=1.7; lt=.3; c=np.array([.08,.12]); h=.2; ka=3.
        def solve(c):
            def state(l):
                terms=k*l**nu; d=terms.sum(1); w=terms/d[:,None]; m=(w*nu).sum(1)
                v=(w*(nu-m[:,None])**2).sum(1); f=theta*d/(1+theta*d)
                acid=h*ka*l/(1+ka*l)
                return d,m,v,f,l+acid+np.dot(c,f*m)/theta-lt
            lo,hi=0.,lt
            for _ in range(80):
                mid=(lo+hi)/2
                if state(mid)[-1]>0: hi=mid
                else: lo=mid
            l=(lo+hi)/2
            return l,state(l)
        l,(d,m,v,f,_)=solve(c)
        j=cpfe_jacobian(l,c,f,m,v,theta,h*ka*l/(1+ka*l)**2)
        fd=[]
        for e in np.eye(2):
            step=1e-5
            fd.append((np.log(solve(c*np.exp(step*e))[1][0])-np.log(solve(c*np.exp(-step*e))[1][0]))/(2*step))
        np.testing.assert_allclose(j,np.array(fd).T,rtol=1e-7,atol=1e-9)
    def test_difference_error(self):
        self.assertAlmostEqual(differential_sigma(7.9,7.9,1),0)
        self.assertAlmostEqual(differential_sigma(7.9,7.9,0),7.9*np.sqrt(2))
    def test_information_gain_rank_change(self):
        self.assertGreater(information_gain(np.eye(2),np.diag([100.,0]),np.diag([0.,.00001])),0)
    def test_information_gain_no_increment(self):
        self.assertAlmostEqual(information_gain(np.eye(2),np.eye(2),np.zeros((2,2))),0)
    def test_invalid_inputs(self):
        with self.assertRaises(ValueError): ligand_moments([-1,2],[.5,.5])
        with self.assertRaises(ValueError): differential_sigma(1,1,2)
        with self.assertRaises(ValueError): information_gain(np.eye(2),np.eye(2),-np.eye(2))

if __name__=='__main__': unittest.main()
