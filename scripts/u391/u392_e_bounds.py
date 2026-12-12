"""U392-E: synthetic inventory bounds; not experimental.
Run python scripts/u391/u392_e_bounds.py (numpy, scipy).
Candidate columns copied from U391-D2 blob 140b189e333d955fb33e125fd07ebefb60a3066f.
"""
import numpy as np
from scipy.optimize import linprog
NAMES = 'HL H2L HL2 H3L H4L H2L2 LW LW2 ML2W ML2W2 ML3W'.split()
A = np.array([(1,0,1,0),(2,0,1,0),(1,0,2,0),(3,0,1,0),(4,0,1,0),(2,0,2,0),(0,1,1,0),(0,2,1,0),(0,1,2,1),(0,2,2,1),(0,1,3,1)],float).T

def bounds(b, y, matrix=A):
    b=np.asarray(b,float)
    lo=linprog(b,A_eq=matrix,b_eq=y,bounds=(0,None),method='highs')
    hi=linprog(-b,A_eq=matrix,b_eq=y,bounds=(0,None),method='highs')
    if not (lo.success and hi.success): raise ValueError((lo.message,hi.message))
    for sol in (lo,hi):
        np.testing.assert_allclose(matrix@sol.x,y,atol=1e-8)
        assert min(sol.x)>=-1e-8
    return lo.fun,-hi.fun

def main():
    c=np.ones(11); y=A@c
    assert np.linalg.matrix_rank(A)==4
    for row, val in zip(A,y): np.testing.assert_allclose(bounds(row,y),[val,val])
    for name,b in zip(NAMES,np.eye(11)):
        l,h=bounds(b,y); assert l<=1<=h; print(name,l,h)
    b=np.array([0]*8+[1,2,1],float)
    print('metal-associated water',bounds(b,y))
    print('inventory',y)
    for name,row in zip(NAMES,np.eye(11)):
        l,h=bounds(b,np.r_[y,row@c],np.vstack([A,row])); print('observe',name,l,h)
    np.testing.assert_allclose(bounds(b,y),[3,6])
    np.testing.assert_allclose(bounds(b,np.r_[y,1],np.vstack([A,np.eye(11)[9]])),[4,4])
if __name__=='__main__': main()
