"""Restricted common-exponent positive-channel models; not microscopic speciation."""
import csv, json
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
ROOT=Path(__file__).resolve().parent
C=np.array([.01,.05,.1,.2,.4])
PAIRS=['Dy/Nd','Dy/Pr']
EXPONENTS=[[0],[0,1],[0,1,2],[0,1,2,3],[0,1,2,3,4],[0,1,3],[0,2,4],[0,1,4]]

def load():
    d={}
    with (ROOT/'input_matrix.csv').open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            d.setdefault(r['diluent'],[]).append([float(r[k]) for k in ['c_TODGA_M','SF_Dy_Nd','err_Dy_Nd','SF_Dy_Pr','err_Dy_Pr']])
    for key, rows in d.items():
        rows=np.array(sorted(rows)); assert np.array_equal(rows[:,0],C)
        assert np.all(rows[:,[1,3]]>rows[:,[2,4]]) and np.all(rows[:,[2,4]]>=0)
        d[key]=rows[:,1:]
    assert len(d)==5
    return d

def constraints(data,exps,relax=0,indices=range(5)):
    X=(C[:,None]/C.max())**np.asarray(exps)[None,:]; k=len(exps); A=[]
    for i in indices:
        for p in range(2):
            v,u=data[i,2*p:2*p+2]; lo=(v-u)*np.exp(-relax);hi=(v+u)*np.exp(relax)
            low=np.zeros(3*k);high=low.copy()
            low[:k]=-X[i];low[(p+1)*k:(p+2)*k]=lo*X[i]
            high[:k]=X[i];high[(p+1)*k:(p+2)*k]=-hi*X[i]
            A.extend([low,high])
    A=np.array(A); A/=np.maximum(np.max(abs(A),axis=1,keepdims=True),1e-300)
    return X,A

def feasible(data,exps,relax=0,indices=range(5)):
    X,A=constraints(data,exps,relax,indices); k=len(exps)
    # Minimize maximum normalized linear violation, with coefficient sum fixed to 1.
    res=linprog(np.r_[np.zeros(3*k),1.],A_ub=np.c_[A,-np.ones(len(A))],b_ub=np.zeros(len(A)),A_eq=np.r_[np.ones(3*k),0.][None,:],b_eq=[1],bounds=[(0,None)]*(3*k)+[(None,None)],method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if not res.success:raise RuntimeError(res.message)
    if res.x[-1]>1e-9:return False
    q=X@res.x[:-1].reshape(3,k).T
    if np.min(q)<=0:return False
    pred=q[:,0,None]/q[:,1:]; y=data[:,[0,2]];u=data[:,[1,3]]; ids=list(indices)
    return bool(np.all(pred[ids]>=(y-u)[ids]*np.exp(-relax)*(1-1e-5)) and np.all(pred[ids]<=(y+u)[ids]*np.exp(relax)*(1+1e-5)))

def min_relax(data,exps):
    if feasible(data,exps):return 0.
    a,b=0.,5.; assert feasible(data,exps,b)
    for _ in range(30):
        m=(a+b)/2
        if feasible(data,exps,m):b=m
        else:a=m
    return b

def predict_range(data,exps,hold,pair):
    ids=[i for i in range(5) if i!=hold]
    if not feasible(data,exps,indices=ids):return None
    X,A=constraints(data,exps,indices=ids);k=len(exps)
    obj=np.r_[X[hold],np.zeros(2*k)];eq=np.zeros(3*k);eq[(pair+1)*k:(pair+2)*k]=X[hold];out=[]
    # Homogeneous inequalities allow setting held-out denominator to 1.
    for sign in [1,-1]:
        r=linprog(sign*obj,A_ub=A,b_ub=np.zeros(len(A)),A_eq=eq[None,:],b_eq=[1],bounds=(0,None),method='highs')
        if not r.success:raise RuntimeError(r.message)
        out.append(float(obj@r.x))
    return out

def main():
    data=load(); out={'fit':{},'holdout':{},'interaction':{},'slope_bound':{},'monotone':{}}
    for p,pair in enumerate(PAIRS):
        a,b=data['Solvent 70'][:2],data['Toluene'][:2];j=2*p
        v=np.array([a[0,j],b[1,j],b[0,j],a[1,j]]);u=np.array([a[0,j+1],b[1,j+1],b[0,j+1],a[1,j+1]])
        q=lambda z:z[0]*z[1]/(z[2]*z[3]);lo=q(v+u*np.array([-1,-1,1,1]));hi=q(v+u*np.array([1,1,-1,-1]));r=q(v);out['interaction'][pair]={'ratio':r,'range':[lo,hi],'energy_kJmol':(8.314462618*298.15/1000*np.log([r,lo,hi])).tolist()}
    for name,v in data.items():
        y=v[:,[0,2]];u=v[:,[1,3]];dx=np.diff(np.log(C))[:,None]
        lower=(np.log(y[1:]-u[1:])-np.log(y[:-1]+u[:-1]))/dx;upper=(np.log(y[1:]+u[1:])-np.log(y[:-1]-u[:-1]))/dx
        out['slope_bound'][name]=float(np.max(np.maximum(np.maximum(lower,-upper),0)))
        out['monotone'][name]={pair: {'increase':bool(np.any(lower[:,p]>0)),'decrease':bool(np.any(upper[:,p]<0))} for p,pair in enumerate(PAIRS)}
        out['fit'][name]={','.join(map(str,e)):min_relax(v,e) for e in EXPONENTS}
        hold=2; obs=y[hold];err=u[hold];base=np.sqrt(y[hold-1]*y[hold+1]);o={'observed':obs.tolist(),'printed_pm':err.tolist(),'loglinear_point':base.tolist(),'loglinear_inside':(np.abs(base-obs)<=err).tolist()}
        for e in [[0,1,2],[0,2,4],[0,1,2,3,4]]:
            ranges=[predict_range(v,e,hold,p) for p in range(2)];o[','.join(map(str,e))]={'ranges':ranges,'marginal_overlap':[None if r is None else bool(r[0]<=obs[p]+err[p] and r[1]>=obs[p]-err[p]) for p,r in enumerate(ranges)]}
        out['holdout'][name]=o
    assert all(out['slope_bound'][s]>1 for s in data)
    assert all(out['fit'][s]['0,1,2']>0.05 for s in data)
    print(json.dumps(out,indent=2,ensure_ascii=False))

if __name__=='__main__':main()
