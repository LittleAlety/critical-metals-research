"""Supersedes B1 numerical report, using audited B2 forward and analytic Jacobian.
Synthetic only. Run python scripts/u388/u388_b1_reanalysis.py.
"""
import itertools as it
import json
import numpy as np
from u388_b2_audited import K, NS, SIG, design, fit, response, truth
SEED=38801

def main():
    rng=np.random.default_rng(SEED)
    broad=design([.0002,.0005,.001,.002])
    narrow=broad[np.isin(broad[:,0],[.10])]
    narrow=np.vstack([narrow,np.column_stack([np.full(len(narrow),.12),narrow[:,1:]])])
    fixed=np.array(list(it.product([.10],[.0002,.0005,.001,.002,.004,.008],[.5,1.,2.])))
    result={'classification':'SYNTHETIC_ONLY','seed':SEED,'designs':{}}
    for name,rows in [('broad',broad),('narrow',narrow),('fixed',fixed)]:
        y0=truth(rows,K,0.); v,ss,fail=fit(rows,y0,0.)
        assert np.max(np.abs(np.exp(v)/K-1))<1e-5
        j=response(rows,np.log(K),0.)[1][:,:3]; s=np.linalg.svd(j,compute_uv=False)
        y=y0+rng.normal(0,SIG,len(rows)); v,ss,nf=fit(rows,y,0.); fail+=nf
        row={'n':len(rows),'condition_at_truth':float(s[0]/s[-1]),'noisy_k':np.exp(v).tolist(),'noisy_rmse':float(np.sqrt(ss/len(rows)))}
        if name=='broad':
            models=[]
            for m in [(2,),(3,),(4,),(2,3),(2,4),(3,4),(2,3,4)]:
                a,r,nf=fit(rows,y,0.,np.array(m)); fail+=nf
                models.append({'species':m,'rmse':float(np.sqrt(r/len(rows))),'bic_known_sigma':r/SIG**2+len(m)*np.log(len(rows))})
            row['models']=models
        est=[]; boundary=0
        for _ in range(20):
            a,r,nf=fit(rows,y0+rng.normal(0,SIG,len(rows)),0.); fail+=nf
            est.append(np.exp(a)); boundary+=int(np.any(a< -24.9) or np.any(a>29.9))
        row.update({'reps':20,'median_k':np.median(est,axis=0).tolist(),'quantiles_k':np.quantile(est,[.025,.975],axis=0).tolist(),'boundary_fits':boundary,'failed_starts':fail})
        result['designs'][name]=row
    print(json.dumps(result,indent=2,allow_nan=False))

if __name__=='__main__': main()
