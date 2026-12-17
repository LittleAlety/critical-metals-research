"""U388-B0: fixed independently specified acid-bound ligand; concentrations in M, c°=1 M."""
import math
def solve(L, C, phi, ks, A=0.0):
    if not all(math.isfinite(v) for v in (L,C,phi,A)) or not (L>A>=0 and C>=0 and phi>0):
        raise ValueError("invalid concentrations or phase ratio")
    if not ks or any(not isinstance(n,int) or n<1 or not math.isfinite(k) or k<=0 for n,k in ks):
        raise ValueError("invalid species")
    def calc(x):
        terms=[(n,k*x**n) for n,k in ks]
        D=sum(d for n,d in terms)
        N=sum(n*d for n,d in terms)
        return D,x+A+C*N/(1+phi*D)-L
    lo,hi=0.,L-A
    for _ in range(100):
        mid=(lo+hi)/2
        if calc(mid)[1]>0: hi=mid
        else: lo=mid
    x=(lo+hi)/2
    D,res=calc(x)
    if abs(res)>1e-10*L: raise ArithmeticError("mass balance")
    return x,D,res

if __name__=="__main__":
    from itertools import product
    count=0
    worst=0.
    for phi,L,C,k,f in product((.2,.5,1,2,5),(.01,.06,.1,.4),(0,.001,.005,.05,.2),(1,100,10000,1e6),(0,.2)):
        A=L*f
        x,D,res=solve(L,C,phi,[(3,k),(4,k*10)],A)
        q=C*D/(1+phi*D)
        assert L-A-4*q-1e-12<=x<=L-A-3*q+1e-12
        worst=max(worst,abs(res))
        count+=1
    print(count,worst)
