"""U393 conditioned analysis of U391-B raw table transcription.

Descriptive, source-stratified analysis only. It intentionally refuses to pool
Woodhead (Exxsol D80/high nitrate) and Baldwin (n-dodecane/low acid + nitrate)
as one equilibrium system.
"""
from __future__ import annotations
import json, math
from pathlib import Path
from collections import defaultdict
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/"outputs/u393/U393_CONDITIONED_LOADING_DATA.json"
OUT=ROOT/"outputs/u393/U393_CONDITIONED_LOADING_RESULTS.json"

def ols(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float)
    if len(x)<2 or np.ptp(x)==0: return {"n":len(x),"status":"INSUFFICIENT"}
    slope,intercept=np.polyfit(x,y,1)
    pred=intercept+slope*x
    ssr=float(np.sum((y-pred)**2)); sst=float(np.sum((y-y.mean())**2))
    return {"n":len(x),"slope":float(slope),"intercept":float(intercept),
            "r2":float(1-ssr/sst) if sst>0 else None}

def through_baseline_slope(x,y,b):
    x=np.asarray(x,float); y=np.asarray(y,float)-b
    return float(x@y/(x@x)) if x@x>0 else None

def ranks(x):
    x=np.asarray(x,float); order=np.argsort(x); out=np.empty(len(x),float)
    i=0
    while i<len(x):
        j=i+1
        while j<len(x) and x[order[j]]==x[order[i]]: j+=1
        out[order[i:j]]=(i+j-1)/2+1
        i=j
    return out

def spearman(x,y):
    rx,ry=ranks(x),ranks(y)
    return float(np.corrcoef(rx,ry)[0,1]) if len(x)>1 else None

def main():
    d=json.loads(DATA.read_text())
    acid=d["acid"]["rows"]; water=d["water"]["rows"]
    # Acid: calculate ratio and conservative one-SD stress diagnostic exactly as source report did.
    ag=[]
    for a in sorted(set(r[0] for r in acid)):
        rr=[r for r in acid if r[0]==a]
        ratio=[r[3]/r[1] for r in rr]
        minus=[r[3]*(1-r[4]/100)/r[1] for r in rr]
        ag.append({"initial_acid_M":a,"n":len(rr),"ratio_min":min(ratio),
                   "ratio_max":max(ratio),"n_point_ratio_gt_1":sum(v>1 for v in ratio),
                   "n_minus_reported_one_sd_gt_1":sum(v>1 for v in minus),
                   "minimum_minus_one_sd_ratio":min(minus),
                   "uncertainty_interpretation":"one-SD sensitivity stress only; not a hard bound/CI"})
    # Water: raw measured organic water vs organic metal; no source-derived water-per-nitrate column.
    wg=[]
    for metal in sorted(set(r[0] for r in water),key=lambda m:["La","Pr","Sm","Gd","Dy","Tm"].index(m)):
        rr=[r for r in water if r[0]==metal]
        x=np.array([r[3] for r in rr]); y=np.array([r[4] for r in rr])
        loo=[]
        for k in range(len(rr)):
            mask=np.arange(len(rr))!=k
            if mask.sum()>=2: loo.append(float(np.polyfit(x[mask],y[mask],1)[0]))
        common=[r for r in rr if .007<=r[3]<=.016]
        wg.append({
          "metal":metal,"n":len(rr),"organic_metal_range_M":[float(x.min()),float(x.max())],
          "organic_water_range_M":[float(y.min()),float(y.max())],
          "ols_free_intercept":ols(x,y),
          "through_blank_slope_0_046":through_baseline_slope(x,y,.046),
          "through_blank_slope_0_047":through_baseline_slope(x,y,.047),
          "leave_one_out_ols_slope_range":[min(loo),max(loo)] if loo else None,
          "common_loading_window_0_007_to_0_016_M_n":len(common),
          "common_window_ols":ols([r[3] for r in common],[r[4] for r in common]),
          "spearman_loading_water":spearman(x,y),
          "rounded_initial_equals_organic_n":sum(r[2]==r[3] for r in rr)
        })
    # Exact common loading overlap across all six metals, and per-metal support.
    ranges={r["metal"]:r["organic_metal_range_M"] for r in wg}
    common_lo=max(v[0] for v in ranges.values()); common_hi=min(v[1] for v in ranges.values())
    common_counts={r["metal"]:r["common_loading_window_0_007_to_0_016_M_n"] for r in wg}
    result={
      "classification":"SOURCE_STRATIFIED_DESCRIPTIVE_REANALYSIS",
      "input_dataset":"outputs/u393/U393_CONDITIONED_LOADING_DATA.json",
      "source_script_blob_sha":d["source_script_blob_sha"],
      "n_acid_rows":len(acid),"n_water_rows":len(water),
      "pooling_decision":{"woodhead_vs_baldwin":"DO_NOT_POOL",
        "reason":["different diluents: Exxsol D80 vs n-dodecane",
                  "different acid/nitrate regimes",
                  "different ligand concentrations",
                  "different study designs and measured responses"],
        "woodhead_conditions":d["acid"]["conditions"],
        "baldwin_conditions":d["water"]["conditions"]},
      "acid_groups":ag,"water_groups":wg,
      "six_metal_common_loading_overlap_M":[common_lo,common_hi],
      "common_window_support_counts":common_counts,
      "common_window_support":"not sufficient for a balanced six-metal slope comparison; sample counts are reported per metal",
      "water_blank_sensitivity_M":[.046,.047],
      "key_interpretation":[
        "The high-acid Woodhead Series 4 rows remain incompatible with sole 1:1 ligand-bearing HL accounting under the reported total-organic-acid/TODGA basis, even after a one-SD downward stress test; this does not identify the alternative acid species.",
        "Baldwin measured water and metal directly, but the published water-per-nitrate column is derived and excluded.",
        "The six metal loading ranges overlap only over the narrow common interval reported above; sample sizes within that interval are unbalanced, preventing a defensible common-range metal ranking.",
        "Water-versus-metal slopes are descriptive response summaries, not coordination numbers, binding constants, or proof of outer-sphere hydration.",
        "Rounded initial and organic metal values frequently coincide; precise aqueous equilibrium concentrations and absolute distribution ratios must not be reconstructed from rounded differences."
      ],
      "limitations":["Source PDFs are not byte-frozen; SHA256 remains NOT_FROZEN.",
        "No independent blind second transcription has been completed.",
        "No matched experiment measures acid loading, water loading, free ligand activity and both metal distributions together.",
        "No equilibrium constants or activity coefficients are estimated.",
        "Small, unequal per-metal sample sizes preclude strong inferential claims."]
    }
    OUT.parent.mkdir(parents=True,exist_ok=True); OUT.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
    return result

if __name__=="__main__": main()
