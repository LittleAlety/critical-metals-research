"""Synthetic U388-B2 audit. Python >=3.10, numpy, scipy; no experimental inference."""
import itertools as it
import json
import numpy as np
from scipy.optimize import brentq, least_squares
NS=np.array([2,3,4]); K=np.array([2000.,20000.,100000.]); SEED=38802; SIG=.02

def design(cs):
    return np.array(list(it.product([.06,.1,.16,.24,.32,.4],cs,[.5,1.,2.])))

def response(rows,logk,f,ns=NS):
    """log D and analytic Jacobian wrt logk and f; concentration-form k (M^-n)."""
    L,C,p=rows.T; k=np.exp(logk); lo=np.zeros_like(L); hi=L*(1-f)
    def state(x):
        t=x[:,None]**ns*k; d=t.sum(axis=1); n=t@ns; m=t@(ns**2); q=1+p*d
        return t,d,n,m,q
    for _ in range(48):
        x=(lo+hi)/2; t,d,n,m,q=state(x); mask=x+C*n/q>L*(1-f)
        hi=np.where(mask,x,hi); lo=np.where(mask,lo,x)
    x=(lo+hi)/2; t,d,n,m,q=state(x)
    if np.max(np.abs(x+C*n/q-L*(1-f)))>1e-10 or not np.all(d>0):
        raise ArithmeticError('invalid solution')
    fx=1+C*(m*q-p*n*n)/(x*q*q)
    fk=C[:,None]*t*(q[:,None]*ns-(p*n)[:,None])/q[:,None]**2
    j=t/d[:,None]-(n/(d*x*fx))[:,None]*fk
    g=-L*n/(d*x*fx)
    return np.log(d),np.column_stack([j,g])

def truth(rows,k,f):
    out=[]
    for L,C,p in rows:
        def terms(x):
            t=k*x**NS; return t.sum(),t@NS
        def balance(x):
            d,n=terms(x); return x+C*n/(1+p*d)-L*(1-f)
        x=brentq(balance,0,L*(1-f),xtol=1e-14); out.append(np.log(terms(x)[0]))
    return np.array(out)

def fit(rows,y,f=None,ns=NS):
    n=len(ns); free=f is None
    def calc(v):
        z,j=response(rows,v[:n],v[n] if free else f,ns)
        return z-y,j if free else j[:,:n]
    bounds=([-25.]*n+([0.] if free else []),[30.]*n+([.8] if free else []))
    starts=[np.r_[np.full(n,np.log(1e4)),[a] if free else []] for a in ([.05,.5] if free else [0.])]
    if not free: starts.append(np.full(n,np.log(1e2)))
    fits=[least_squares(lambda v:calc(v)[0],s,jac=lambda v:calc(v)[1],bounds=bounds,max_nfev=300,ftol=1e-10,gtol=1e-10,xtol=1e-10) for s in starts]
    ok=[r for r in fits if r.success and np.all(np.isfinite(r.fun))]
    if not ok: raise RuntimeError('all starts failed')
    r=min(ok,key=lambda a:a.fun@a.fun)
    return r.x,float(r.fun@r.fun),len(fits)-len(ok)

def info(j):
    u,s,_=np.linalg.svd(j[:,:-1],full_matrices=False)
    rank=(s>s[0]*1e-10).sum(); g=j[:,-1]; resid=g-u[:,:rank]@(u[:,:rank].T@g)
    return float(np.linalg.norm(resid))

def audit():
    rows=design([0,.0002,.002,.02]); v=np.r_[np.log(K),.2]
    z,j=response(rows,v[:3],v[3]); h=1e-5
    fd=np.column_stack([(response(rows,(v+np.eye(4)[i]*h)[:3],(v+np.eye(4)[i]*h)[3])[0]-response(rows,(v-np.eye(4)[i]*h)[:3],(v-np.eye(4)[i]*h)[3])[0])/(2*h) for i in range(4)])
    a=float(np.max(np.abs(z-truth(rows,K,.2)))); b=float(np.max(np.abs(j-fd)))
    assert a<1e-9 and b<1e-7
    zero=design([0]); z0=response(zero,np.log(K),.2)[0]; z1=response(zero,np.log(K*.8**NS),0)[0]
    assert np.max(abs(z0-z1))<1e-12
    return {'independent_root_max_logD_error':a,'analytic_jacobian_max_error':b,'zero_load_gauge_max_error':float(np.max(abs(z0-z1)))}

def main():
    result={'classification':'SYNTHETIC_ONLY','seed':SEED,'checks':audit()}; rng=np.random.default_rng(SEED)
    designs={'zero':design([0]),'low':design([.0002,.0005,.001,.002]),'wide':design([.0002,.001,.005,.02])}
    result['profiles']={}
    for name,rows in designs.items():
        y=truth(rows,K,.2)+rng.normal(0,SIG,len(rows)); v,rss,fail=fit(rows,y)
        entries=[]
        for a in np.linspace(0,.6,31):
            _,ss,nfail=fit(rows,y,float(a)); entries.append([float(a),ss]); fail+=nfail
        best=min(rss,min(t[1] for t in entries)); delta=[(a,(ss-best)/SIG**2) for a,ss in entries]
        accepted=[a for a,d in delta if d<=3.841459]
        wrong,ws,nfail=fit(rows,y,0.); fail+=nfail
        result['profiles'][name]={'n':len(rows),'fit_f':float(v[-1]),'free_RMSE':float(np.sqrt(rss/len(rows))),'grid_accepted':accepted,'grid_delta_chi2':delta,'wrong_f0_RMSE':float(np.sqrt(ws/len(rows))),'wrong_f0_k':np.exp(wrong).tolist(),'failed_starts':fail}
    rows=designs['wide']; scenarios=[K,K*np.array([1,.01,1]),K*np.array([1,1,.01])]; result['stress']=[]
    for i,k in enumerate(scenarios):
        y0=truth(rows,k,.2)
        for sig in [.005,.01,.02,.05,.1]:
            errors=[]; fails=0; boundary=0
            for _ in range(5):
                v,_,nf=fit(rows,y0+rng.normal(0,sig,len(rows))); fails+=nf
                errors.append(np.abs(np.exp(v[:3])/k-1)); boundary+=int(np.any(v[:3]<-24.9) or np.any(v[:3]>29.9) or v[-1]<1e-6 or v[-1]>.799999)
            result['stress'].append({'scenario':i,'sigma':sig,'reps':5,'median_abs_relative_error':np.median(errors,axis=0).tolist(),'boundary_fits':boundary,'failed_starts':fails})
    y=truth(rows,K,.2)+rng.normal(0,SIG,len(rows)); result['models']=[]
    for m in [(2,),(3,),(4,),(2,3),(2,4),(3,4),(2,3,4)]:
        v,rss,nf=fit(rows,y,None,np.array(m)); result['models'].append({'species':m,'rmse':float(np.sqrt(rss/len(rows))),'bic_known_sigma':rss/SIG**2+len(v)*np.log(len(rows)),'failed_starts':nf})
    j=response(rows,np.log(K),.2)[1]; chosen=[]; M=np.eye(4)*1e-8; result['designs']=[]
    for _ in range(24):
        scores=np.einsum('ij,jk,ik->i',j,np.linalg.inv(M),j); scores[chosen]=-np.inf
        idx=int(np.argmax(scores)); chosen.append(idx); M+=np.outer(j[idx],j[idx])
        if len(chosen) in [12,18,24]:
            sub=rows[chosen]; ratios=[info(response(sub,np.log(k),.2)[1])**2/info(response(rows,np.log(k),.2)[1])**2 for k in scenarios]
            result['designs'].append({'n':len(chosen),'rows':sub.tolist(),'relative_profile_information':ratios})
    print(json.dumps(result,indent=2,allow_nan=False))

if __name__=='__main__': main()
