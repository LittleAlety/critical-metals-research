"""U3.2 mathematical reference utilities. Synthetic examples only, not production models."""
import numpy as np


def minors2(j):
    """All 2x2 minors of a real local response matrix; no ratio division."""
    j = np.asarray(j, dtype=float)
    if j.ndim != 2 or not np.isfinite(j).all():
        raise ValueError('finite 2-D matrix required')
    return np.array([j[i,a]*j[k,b]-j[i,b]*j[k,a]
                     for i in range(j.shape[0]) for k in range(i+1,j.shape[0])
                     for a in range(j.shape[1]) for b in range(a+1,j.shape[1])])


def ligand_moments(nu, weights):
    """Nonnegative bounded species ligand counts; zero mean yields no ratio."""
    n, w = np.asarray(nu,float), np.asarray(weights,float)
    if n.ndim != 1 or n.size == 0 or n.shape != w.shape or not np.isfinite(n).all() or not np.isfinite(w).all() or (n<0).any() or (w<0).any() or not np.isclose(w.sum(),1):
        raise ValueError('valid species and normalized nonnegative weights required')
    w = w/w.sum()
    m = np.dot(w,n)
    v = np.dot(w,(n-m)**2)
    return m,v,(v/m if m>0 else None)


def cpfe_jacobian(l, c0, f, mean, var, theta=1., inventory_derivative=0.):
    """J at solved state; derivative of total acid/other inventory w.r.t. ln(l)."""
    c,f,m,v = map(lambda x: np.asarray(x,float), (c0,f,mean,var))
    if c.ndim != 1 or not(c.shape == f.shape == m.shape == v.shape) or not all(np.isfinite(x).all() for x in (c,f,m,v)) or not np.isfinite([l,theta,inventory_derivative]).all() or l<=0 or theta<=0 or (c<0).any() or ((f<0)|(f>1)).any() or (m<0).any() or (v<0).any():
        raise ValueError('invalid state')
    fu = l + inventory_derivative + np.sum(c*f*((1-f)*m*m+v))/theta
    if fu<=0: raise ValueError('positive stable balance derivative required')
    return -np.outer(m,c*f*m/theta)/fu


def differential_sigma(sigma_i,sigma_j,rho):
    """Standard deviation of difference, not a bound or RMSE conversion."""
    if not np.isfinite([sigma_i,sigma_j,rho]).all() or min(sigma_i,sigma_j)<0 or not -1<=rho<=1:
        raise ValueError('invalid standard deviations or correlation')
    return np.sqrt(max(0.,sigma_i**2+sigma_j**2-2*rho*sigma_i*sigma_j))


def information_gain(prior,fisher,increment):
    """Fixed positive-definite prior, nested PSD information increment."""
    p,f,d=map(lambda x:np.asarray(x,float),(prior,fisher,increment))
    if p.ndim!=2 or p.shape[0]!=p.shape[1] or not(p.shape==f.shape==d.shape):
        raise ValueError('same square parameter coordinate required')
    for x in (p,f,d):
        if not np.isfinite(x).all() or not np.allclose(x,x.T): raise ValueError('finite symmetric matrices required')
    np.linalg.cholesky(p)
    for x in (f,d):
        if np.linalg.eigvalsh(x).min() < -1e-10*max(1.,np.linalg.norm(x,2)):
            raise ValueError('Fisher information must be PSD')
    l0=np.linalg.cholesky(p+f); l1=np.linalg.cholesky(p+f+d)
    return np.log(np.diag(l1)).sum()-np.log(np.diag(l0)).sum()
