"""Finite-difference checks of rank-one competition response and plateau bound."""
import numpy as np
from cpfe_trial import M, SF, ERR, ND, predict
import json
from pathlib import Path
n=np.array([2,3,4]); p=np.array([[.9,1.05,-.1],[1.,-3.,.7],[2.3,-3.,-4.]])
t=.05; pred,free,_=predict(p,n,grid=[t]); l=free[0]
w=10**p*(l/.1)**n; D=w.sum(axis=1); f=D/(1+D); mean=(w*n).sum(axis=1)/D
var=(w*(n-mean[:,None])**2).sum(axis=1)/D
chi=l+np.dot(M, f*var+f*(1-f)*mean**2)
J=-np.outer(mean,f*mean)/chi
def ld(m):
    y=predict(p,n,grid=[t],mass=m)[0][0]; return np.log(10)*np.array([y[0],y[0]+y[1]-y[2],y[0]+y[1]])
eps=1e-7; Jnum=np.column_stack([(ld(M+eps*e)-ld(M-eps*e))/(2*eps) for e in np.eye(3)])
assert np.max(np.abs(J-Jnum))<1e-4
assert np.max(np.abs(J/f[None,:]-(J/f[None,:]).T))<1e-10
S=np.linalg.svd(J,compute_uv=False)
dy_growth=float(ND[-1]-ND[-2]+np.log10(SF[-1,0]/SF[-2,0]))
upper=float(ND[-1]-ND[-2]+.2+np.log10((SF[-1,0]+ERR[-1,0])/(SF[-2,0]-ERR[-2,0])))
bounds={str(s):float(2*np.log10((.4-4*M.sum()*s)/.2)) for s in [.75,1,1.25,2]}
res={'J_analytic_per_M':J.tolist(),'J_fd_per_M':Jnum.tolist(),'max_absolute_difference':float(np.max(np.abs(J-Jnum))),'singular_values':S.tolist(),'Dy_growth_log10_approx':dy_growth,'Dy_growth_upper_visual_sensitivity':upper,'lower_bounds_vs_feed_scale':bounds}
Path(__file__).with_name('response_results.json').write_text(json.dumps(res,indent=2)+'\n'); print(json.dumps(res,indent=2))
