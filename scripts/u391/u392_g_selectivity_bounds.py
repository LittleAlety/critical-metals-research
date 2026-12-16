"""U392-G: rigorous linear-fractional bounds for a two-metal loading surrogate.

This is a synthetic, source-independent design calculation. It does NOT fit
experimental distribution ratios. The ratio is the organic metal-loading ratio
multiplied by independently measured aqueous-concentration factors.

Run:
  python scripts/u391/u392_g_selectivity_bounds.py
Requires numpy and scipy.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

NAMES = [
    "HL", "H2L", "HL2", "H3L", "H4L", "H2L2", "LW", "LW2",
    "A_L2W", "A_L2W2", "A_L3W", "B_L2W", "B_L2W2", "B_L3W",
]

def build_two_metal_matrix():
    """Rows: organic H, organic W, TODGA bound, metal A, metal B."""
    cols = [
        (1,0,1,0,0), (2,0,1,0,0), (1,0,2,0,0),
        (3,0,1,0,0), (4,0,1,0,0), (2,0,2,0,0),
        (0,1,1,0,0), (0,2,1,0,0),
        (0,1,2,1,0), (0,2,2,1,0), (0,1,3,1,0),
        (0,1,2,0,1), (0,2,2,0,1), (0,1,3,0,1),
    ]
    return np.asarray(cols, dtype=float).T

A = build_two_metal_matrix()

def _validate(A, y, delta, numerator, denominator):
    A=np.asarray(A,float); y=np.asarray(y,float); delta=np.asarray(delta,float)
    numerator=np.asarray(numerator,float); denominator=np.asarray(denominator,float)
    if A.ndim!=2 or y.shape!=(A.shape[0],) or delta.shape!=y.shape:
        raise ValueError("incompatible A/y/delta dimensions")
    if numerator.shape!=(A.shape[1],) or denominator.shape!=(A.shape[1],):
        raise ValueError("target vectors must match the species dimension")
    if not all(np.isfinite(v).all() for v in (A,y,delta,numerator,denominator)):
        raise ValueError("all inputs must be finite")
    if np.any(delta<0) or np.any(numerator<0) or np.any(denominator<0):
        raise ValueError("delta and target vectors must be nonnegative")
    if not np.any(denominator>0):
        raise ValueError("denominator target is identically zero")
    return A,y,delta,numerator,denominator

def _feasible_constraints(A,y,delta):
    return np.vstack((A,-A)), np.r_[y+delta,-y+delta]

def fractional_bounds(A, y, delta, numerator, denominator, tol=1e-9):
    """Exact LP bounds for (numerator @ c)/(denominator @ c), c>=0.

    Charnes-Cooper is applied only after proving that the denominator has a
    strictly positive minimum over the original feasible polytope. If zero is
    feasible/approachable, this routine refuses to return a misleading finite
    interval; a problem-specific limiting analysis is then required.
    """
    A,y,delta,numerator,denominator=_validate(A,y,delta,numerator,denominator)
    C,d=_feasible_constraints(A,y,delta)
    feas=linprog(np.zeros(A.shape[1]),A_ub=C,b_ub=d,bounds=(0,None),method="highs")
    if not feas.success:
        return {"status":"INFEASIBLE","message":feas.message}
    dmin=linprog(denominator,A_ub=C,b_ub=d,bounds=(0,None),method="highs")
    if not dmin.success:
        return {"status":"DENOMINATOR_MINIMIZATION_FAILED","message":dmin.message}
    min_den=float(denominator@dmin.x)
    if min_den<=tol:
        return {"status":"DENOMINATOR_NOT_STRICTLY_POSITIVE","minimum_denominator":min_den,
                "message":"Finite ratio bounds are not certified; analyze zero-denominator limits."}

    # Let z=t*c and t=1/(denominator.c). Scale every interval constraint by t.
    m=A.shape[0]
    Ccc=np.block([
        [A, -(y+delta)[:,None]],
        [-A, (y-delta)[:,None]],
    ])
    dcc=np.zeros(2*m)
    eq=np.r_[denominator,0.0][None,:]
    beq=np.array([1.0])
    bounds=[(0,None)]*(A.shape[1]+1)
    out=[]
    for sign in (1.0,-1.0):
        objective=np.r_[sign*numerator,0.0]
        sol=linprog(objective,A_ub=Ccc,b_ub=dcc,A_eq=eq,b_eq=beq,bounds=bounds,method="highs")
        if not sol.success:
            return {"status":"TRANSFORMED_LP_FAILED","message":sol.message,
                    "minimum_denominator":min_den}
        z=sol.x[:-1]; t=float(sol.x[-1])
        if t<=0:
            return {"status":"INVALID_TRANSFORM_SCALE","minimum_denominator":min_den}
        c=z/t
        if np.max(C@c-d)>1e-7 or np.min(c)<-1e-8:
            raise AssertionError("recovered point violates original feasible constraints")
        out.append(float(numerator@z))
    return {"status":"BOUNDED","lower":out[0],"upper":out[1],
            "minimum_denominator":min_den,"method":"Charnes-Cooper + HiGHS LP"}

def distribution_selectivity_bounds(A,y,delta,num_org,den_org,
                                    aq_num_interval,aq_den_interval):
    """Bound alpha=(Corg_num/Caq_num)/(Corg_den/Caq_den).

    Aqueous concentrations are independent, strictly-positive measured
    intervals. Their ratio multiplies the organic loading ratio.
    """
    for name, interval in (("aq_num",aq_num_interval),("aq_den",aq_den_interval)):
        if len(interval)!=2 or not (0<interval[0]<=interval[1]):
            raise ValueError(f"{name} interval must be strictly positive and ordered")
    organic=fractional_bounds(A,y,delta,num_org,den_org)
    if organic["status"]!="BOUNDED":
        return {"status":organic["status"],"organic_ratio":organic}
    scale_lo=aq_den_interval[0]/aq_num_interval[1]
    scale_hi=aq_den_interval[1]/aq_num_interval[0]
    return {
        "status":"BOUNDED",
        "organic_loading_ratio":[organic["lower"],organic["upper"]],
        "aqueous_factor_interval":[scale_lo,scale_hi],
        "alpha_interval":[scale_lo*organic["lower"],scale_hi*organic["upper"]],
        "minimum_organic_denominator":organic["minimum_denominator"],
        "interpretation":"synthetic mass-balance selectivity bound; not an experimental D_i/D_j fit"
    }

def synthetic_demo(seed=39207):
    rng=np.random.default_rng(seed)
    c=rng.uniform(.25,1.5,len(NAMES))
    y=A@c
    delta=.02*y
    num=np.zeros(len(NAMES)); den=np.zeros(len(NAMES))
    num[8:11]=1.0; den[11:14]=1.0
    aq_num=(.080,.084); aq_den=(.095,.101)
    result=distribution_selectivity_bounds(A,y,delta,num,den,aq_num,aq_den)
    if result["status"]!="BOUNDED":
        raise AssertionError(result)
    # Denominator-zero counterexample: no lower bound on metal-B loading.
    delta_zero=delta.copy()
    # Replace B-metal row interval with [0, observed upper], so zero is feasible.
    delta_zero[4]=y[4]
    zero=fractional_bounds(A,y,delta_zero,num,den)
    if zero["status"]!="DENOMINATOR_NOT_STRICTLY_POSITIVE":
        raise AssertionError(zero)
    return {
        "classification":"SYNTHETIC_TWO_METAL_LINEAR_FRACTIONAL_BOUND",
        "seed":seed,"species":NAMES,"matrix_shape":list(A.shape),
        "rank":int(np.linalg.matrix_rank(A)),
        "synthetic_true_concentrations":c.tolist(),
        "organic_inventory":y.tolist(),"relative_inventory_error":0.02,
        "aq_num_interval":list(aq_num),"aq_den_interval":list(aq_den),
        "selectivity":result,"zero_denominator_counterexample":zero,
        "limitations":[
            "No experimental D values are fitted.",
            "Aqueous concentration intervals are assumed independent and strictly positive.",
            "Candidate species list is hypothetical and source-independent.",
            "This is a mass-balance bound, not a thermodynamic equilibrium prediction.",
            "Model incompleteness is not covered by within-model LP bounds."
        ]
    }

if __name__=="__main__":
    result=synthetic_demo()
    out=Path("outputs/u391"); out.mkdir(parents=True,exist_ok=True)
    (out/"U392_G_SELECTIVITY_BOUNDS.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
