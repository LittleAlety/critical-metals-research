"""U392-H: shared free-ligand inventory and candidate-model envelope audit.

Synthetic structural-identifiability test only. The explicit free ligand L_free
participates in one shared total-ligand balance across acid, water and metal
complexes. No experimental equilibrium constants or distribution ratios are fit.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from scipy.optimize import linprog

# Column stoichiometry: H, W, TODGA ligand, metal A, metal B.
SPECIES = {
 "HL":(1,0,1,0,0), "H2L":(2,0,1,0,0), "HL2":(1,0,2,0,0),
 "H3L":(3,0,1,0,0), "H4L":(4,0,1,0,0), "H2L2":(2,0,2,0,0),
 "LW":(0,1,1,0,0), "LW2":(0,2,1,0,0),
 "A_L2W":(0,1,2,1,0), "A_L2W2":(0,2,2,1,0),
 "A_L3W":(0,1,3,1,0), "A_L2W3":(0,3,2,1,0),
 "B_L2W":(0,1,2,0,1), "B_L2W2":(0,2,2,0,1),
 "B_L3W":(0,1,3,0,1), "B_L2W3":(0,3,2,0,1),
 "L_free":(0,0,1,0,0),
}
MODELS = {
 "core": ["HL","H2L","LW","LW2","A_L2W","A_L2W2","B_L2W","B_L2W2","L_free"],
 "acid_rich": ["HL","H2L","HL2","H3L","H4L","H2L2","LW","LW2","A_L2W","A_L2W2","A_L3W","B_L2W","B_L2W2","B_L3W","L_free"],
 "water_rich": ["HL","H2L","LW","LW2","A_L2W","A_L2W2","A_L2W3","B_L2W","B_L2W2","B_L2W3","L_free"],
 "combined": list(SPECIES),
}
ROWS = {"H":0,"W":1,"L_total":2,"M_A_org":3,"M_B_org":4}

def matrix(names):
    return np.asarray([SPECIES[n] for n in names],dtype=float).T

def feasibility(names, observed_rows, y, delta):
    A=matrix(names)[observed_rows,:]
    C=np.vstack((A,-A)); d=np.r_[y+delta,-y+delta]
    sol=linprog(np.zeros(len(names)),A_ub=C,b_ub=d,bounds=(0,None),method="highs")
    return sol.success, A, C, d, sol

def ratio_bounds(names, observed_rows, y, delta, tol=1e-9):
    ok,A,C,d,feas=feasibility(names,observed_rows,y,delta)
    if not ok: return {"status":"INFEASIBLE"}
    num=np.asarray([n.startswith("A_") for n in names],float)
    den=np.asarray([n.startswith("B_") for n in names],float)
    dm=linprog(den,A_ub=C,b_ub=d,bounds=(0,None),method="highs")
    if not dm.success: return {"status":"DENOMINATOR_MIN_FAILED"}
    min_den=float(den@dm.x)
    if min_den<=tol:
        return {"status":"DENOMINATOR_NOT_STRICTLY_POSITIVE","minimum_denominator":min_den}
    m=A.shape[0]
    Ccc=np.block([[A,-(y+delta)[:,None]],[-A,(y-delta)[:,None]]])
    out=[]
    for sign in (1.,-1.):
        sol=linprog(np.r_[sign*num,0.],A_ub=Ccc,b_ub=np.zeros(2*m),
                    A_eq=np.r_[den,0.][None,:],b_eq=[1.],
                    bounds=[(0,None)]*(len(names)+1),method="highs")
        if not sol.success: return {"status":"TRANSFORMED_LP_FAILED"}
        out.append(float(sign*sol.fun))
    return {"status":"BOUNDED","lower":out[0],"upper":out[1],"minimum_denominator":min_den}

def run(seed=39208):
    rng=np.random.default_rng(seed)
    truth=rng.uniform(.1,1.2,len(SPECIES))
    full_names=list(SPECIES)
    full_A=matrix(full_names)
    full_y=full_A@truth
    # H, W and total TODGA are the shared bulk observations. Free L is explicit.
    rows=[ROWS["H"],ROWS["W"],ROWS["L_total"]]
    y=full_y[rows]; delta=.01*y
    structural={}
    for model,names in MODELS.items():
        ok,*_=feasibility(names,rows,y,delta)
        structural[model]={
            "species_count":len(names),
            "rank":int(np.linalg.matrix_rank(matrix(names)[rows,:])),
            "shared_free_ligand_explicit":"L_free" in names,
            "inventory_feasible":bool(ok),
            "selectivity_without_metal_observation":ratio_bounds(names,rows,y,delta),
            "selectivity_with_metal_observations":ratio_bounds(
                names,[0,1,2,3,4],full_y,.01*full_y)
        }
    # Central structural result: H/W/L totals alone allow zero B loading in every model.
    assert all(v["selectivity_without_metal_observation"]["status"]==
               "DENOMINATOR_NOT_STRICTLY_POSITIVE" for v in structural.values())
    # With measured metal-A/B inventories, species details cannot change total-metal ratio.
    measured=[v["selectivity_with_metal_observations"] for v in structural.values()]
    assert all(v["status"]=="BOUNDED" for v in measured)
    intervals=np.asarray([[v["lower"],v["upper"]] for v in measured])
    np.testing.assert_allclose(intervals,intervals[0],atol=1e-8)
    return {
      "classification":"SYNTHETIC_SHARED_LIGAND_AND_MODEL_ENVELOPE_AUDIT",
      "seed":seed,"species_basis":"hypothetical candidates, not species assignments",
      "observations_without_metal":[ "organic H inventory","organic water inventory","total TODGA inventory including free L"],
      "observations_with_metal":["same three inventories","organic metal A inventory","organic metal B inventory"],
      "relative_interval_error":.01,
      "models":structural,
      "key_findings":{
        "acid_water_total_ligand_alone_identify_finite_A_over_B":False,
        "all_models_allow_zero_B_loading_without_metal_observation":True,
        "measured_total_metal_ratio_is_invariant_to_speciation_model":True,
        "interpretation":"The finite total-metal loading ratio comes from metal inventory observations, not from resolving microscopic species."
      },
      "limitations":[
        "Synthetic stoichiometric design only; no experimental data fitted.",
        "Free ligand is included in a shared total-ligand balance, but no free-ligand activity law is imposed.",
        "No equilibrium constants, activity coefficients, phase equilibrium or mass-transfer model.",
        "The model envelope covers only the four enumerated candidate sets.",
        "A finite inventory ratio is not a prediction of equilibrium separation factor without thermodynamic or independently measured aqueous constraints."
      ]
    }

if __name__=="__main__":
    result=run()
    out=Path("outputs/u391"); out.mkdir(parents=True,exist_ok=True)
    (out/"U392_H_SHARED_LIGAND_MODEL_ENVELOPE.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
