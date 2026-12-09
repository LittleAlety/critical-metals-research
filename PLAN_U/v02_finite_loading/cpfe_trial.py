"""Exploratory Gergoric 2017, DOI 10.1007/s40831-017-0122-8.
Table 2 exact SF; Fig 3a visual Nd reading (toluene); Table 1 powder proxy feed.
Run python cpfe_trial.py; requires numpy, scipy. Not confirmatory evidence.
"""
import numpy as np
from scipy.optimize import brentq, least_squares
from scipy.special import expit, logsumexp
import json
from pathlib import Path
L=np.array([.01,.05,.1,.2,.4])
M=4*np.array([.2538,.0262,.0108])/np.array([144.242,140.90766,162.5]) # Nd, Pr, Dy
SF=np.array([[14.,13.2],[18.4,20.],[14.2,15.8],[7.4,7.7],[2.2,2.3]])
ERR=np.array([[.7,.4],[.3,.8],[.2,.6],[.4,.1],[.2,.6]])
ND=np.array([-1.225,.225,1.15,2.225,2.75]) # visual estimates, not exact
Y=np.column_stack([ND,np.log10(SF)])
LN10=np.log(10.)
def predict(par,n,grid=L,mass=M,acid=0.):
    par=np.asarray(par).reshape(3,len(n)); n=np.asarray(n); k=10**par
    def state(l):
        w=k*(l/.1)**n
        d=w.sum(axis=1); f=d/(1+d); mean=(w*n).sum(axis=1)/d
        return d,f,mean
    ans=[]; balances=[]; free=[]
    for t in grid:
        def balance(l):
            _,f,mean=state(l)
            return (1+acid)*l+np.dot(mass,f*mean)-t
        l=brentq(balance,1e-15,t,xtol=1e-14)
        d,f,mean=state(l); d=np.log10(d)
        ans.append([d[0],d[2]-d[0],d[2]-d[1]])
        balances.append(abs(balance(l)));free.append(l)
        assert np.allclose(mass*(1-f)+mass*f,mass,atol=1e-14)
    return np.array(ans),np.array(free),max(balances)
def fit(n,idx,starts=4):
    rng=np.random.default_rng(421)
    def residual(p):return (predict(p,n)[0][idx]-Y[idx]).ravel()
    fits=[least_squares(residual,rng.uniform(-2,3,3*len(n)),bounds=(-12,12),max_nfev=250) for _ in range(starts)]
    best=min(fits,key=lambda z:np.dot(z.fun,z.fun))
    pred,free,bal=predict(best.x,n)
    return dict(exponents=n,parameters_log10=best.x.tolist(),train_rmse=float(np.sqrt(np.mean((pred[idx]-Y[idx])**2))),all_rmse=float(np.sqrt(np.mean((pred-Y)**2))),held_high_rmse=float(np.sqrt(np.mean((pred[3:]-Y[3:])**2))),pred=pred.tolist(),free=free.tolist(),balance_residual=bal,converged=bool(best.success),jacobian_singular_values=np.linalg.svd(best.jac,compute_uv=False).tolist())
def main():
    out={'feed_proxy_M':M.tolist(),'ligand_to_full_extraction_3':(L/(3*M.sum())).tolist(),'observed_Nd_logD_approx_and_logSF':Y.tolist(),'toluene_SF':SF.tolist(),'toluene_SF_reported_sd':ERR.tolist(),'fits':{},'high_ligand_bound_nmin2_nmax4':float(2*np.log10((.4-4*M.sum())/.2))}
    out['peak_margin_vs_left']=(SF[1]-ERR[1]-SF[0]-ERR[0]).tolist();out['peak_margin_vs_right']=(SF[1]-ERR[1]-SF[2]-ERR[2]).tolist()
    for n in ([2],[2,3],[2,3,4]):
        out['fits'][str(n)]={'all':fit(n,np.arange(5)),'early':fit(n,np.arange(3))}
    for n in ([2],[2,3]):
        p=np.arange(3*len(n)).reshape(3,len(n))*.2
        pred,free,bal=predict(p,n,grid=np.geomspace(.001,.4,100))
        assert (np.diff(free)>0).all() and bal<1e-10
        for sf in pred[:,1:].T:
            assert (np.diff(sf)>=-1e-10).all() or (np.diff(sf)<=1e-10).all()
    Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2)+'\n')
    print('M mM',1000*M,'min high growth',out['high_ligand_bound_nmin2_nmax4'],'peak margins',out['peak_margin_vs_left'],out['peak_margin_vs_right'])
    for n,a in out['fits'].items():
        print(n, 'all',a['all']['all_rmse'],'early',a['early']['train_rmse'],'held high',a['early']['held_high_rmse'],'balance',a['all']['balance_residual'],'converged',a['all']['converged'],a['early']['converged'])
if __name__=='__main__':main()
