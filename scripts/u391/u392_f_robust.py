"""Synthetic U392-F: interval inventory and candidate-model sensitivity.
Run alongside u392_e_bounds.py; requires numpy and scipy.
"""
import numpy as np
from scipy.optimize import linprog

def interval_bounds(A, y, delta, b):
    A,y,delta,b=map(lambda x: np.asarray(x,float),(A,y,delta,b))
    if np.any(delta<0) or not all(np.isfinite(x).all() for x in (A,y,delta,b)):
        raise ValueError('invalid interval input')
    C=np.vstack((A,-A)); d=np.r_[y+delta,-y+delta]
    out=[]
    for sign in (1,-1):
        s=linprog(sign*b,A_ub=C,b_ub=d,bounds=(0,None),method='highs')
        if not s.success: raise ValueError(s.message)
        assert np.max(C@s.x-d)<=1e-7 and min(s.x)>=-1e-7
        out.append(float(b@s.x))
    return np.array(out)

def run(A):
    b=np.r_[np.zeros(8),1,2,1]; row=np.eye(11)[9]
    y=A@np.ones(11)
    for p in (0,.01,.03,.05):
        d=p*y
        base=interval_bounds(A,y,d,b)
        obs=interval_bounds(np.vstack((A,row)),np.r_[y,1],np.r_[d,p],b)
        np.testing.assert_allclose(obs,[4-4*p,4+4*p],atol=1e-8)
        print(p,base,obs)
    rng=np.random.default_rng(392); ratios=[]
    for _ in range(100):
        c=rng.uniform(.1,3,11); y=A@c; d=.03*y
        base=interval_bounds(A,y,d,b)
        obs=interval_bounds(np.vstack((A,row)),np.r_[y,c[9]],np.r_[d,.03*c[9]],b)
        assert base[0]-1e-8<=obs[0]<=b@c<=obs[1]<=base[1]+1e-8
        ratios.append(1-np.diff(obs)[0]/np.diff(base)[0])
    print('100 states reduction min/median/max',np.quantile(ratios,[0,.5,1]))
    # Add hypothetical metal species with zero or three associated waters.
    y=A@np.ones(11)
    for w in (0,3):
        ext=np.column_stack((A,[0,w,2,1])); target=np.r_[b,w]
        obs=interval_bounds(np.vstack((ext,np.r_[row,0])),np.r_[y,1],np.zeros(5),target)
        print('extra species water',w,obs)
        assert obs[0]<=4<=obs[1] and np.diff(obs)[0]>0

if __name__=='__main__':
    from u392_e_bounds import A
    run(A)
