"""U391-C1: descriptive model-shape audit of Baldwin 2018 water-loading rows.

Run: python scripts/u391/u391_c1_water_response.py
No equilibrium constants, coordination numbers, or cross-paper pooled fit are estimated.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from scipy.optimize import curve_fit

BASELINE = 0.047
DATA = {
    "La": ([.004,.011,.025,.044,.058,.077], [.058,.079,.104,.143,.163,.173]),
    "Pr": ([.004,.013,.024,.042,.056,.070], [.059,.087,.118,.168,.193,.215]),
    "Sm": ([.007,.014,.020,.025], [.071,.101,.128,.161]),
    "Gd": ([.005,.010,.015,.018], [.067,.089,.114,.137]),
    "Dy": ([.005,.009,.014,.018], [.067,.085,.107,.130]),
    "Tm": ([.005,.009,.012,.014,.016], [.068,.085,.099,.109,.119]),
}

def linear(x, slope, baseline=BASELINE):
    return baseline + slope*x

def saturating(x, amplitude, half_saturation, baseline=BASELINE):
    return baseline + amplitude*x/(half_saturation+x)

def through_baseline_slope(x, y, baseline):
    x=np.asarray(x,float); y=np.asarray(y,float)
    return float(np.sum(x*(y-baseline))/np.sum(x*x))

def loocv_rmse(x, y, model, baseline=BASELINE):
    x=np.asarray(x,float); y=np.asarray(y,float); errors=[]
    for held in range(len(x)):
        keep=np.arange(len(x)) != held
        if model == "linear":
            p=through_baseline_slope(x[keep],y[keep],baseline)
            pred=baseline+p*x[held]
        elif model == "saturating":
            p,_=curve_fit(lambda z,a,k: saturating(z,a,k,baseline),
                x[keep],y[keep],p0=[.2,.05],bounds=([0,1e-8],[10,10]),maxfev=100000)
            pred=saturating(x[held],*p,baseline)
        else:
            raise ValueError("unknown model")
        errors.append(float(pred-y[held]))
    return float(np.sqrt(np.mean(np.square(errors))))

def analyze():
    rows=[]
    for metal,(xv,yv) in DATA.items():
        x=np.asarray(xv,float); y=np.asarray(yv,float)
        slope=through_baseline_slope(x,y,BASELINE)
        p,_=curve_fit(lambda z,a,k:saturating(z,a,k,BASELINE),x,y,
            p0=[.2,.05],bounds=([0,1e-8],[10,10]),maxfev=100000)
        boundary=bool(p[0] > 9.99 or p[1] > 9.99)
        rows.append({
            "metal":metal,"n":len(x),"Corg_range_M":[float(x.min()),float(x.max())],
            "baseline_047_linear_slope_mol_per_mol":slope,
            "baseline_046_linear_slope_mol_per_mol":through_baseline_slope(x,y,.046),
            "linear_in_sample_RMSE_M":float(np.sqrt(np.mean((linear(x,slope)-y)**2))),
            "saturating_amplitude_M":float(p[0]),
            "saturating_half_response_M":float(p[1]),
            "saturating_parameter_at_upper_bound":boundary,
            "saturating_in_sample_RMSE_M":float(np.sqrt(np.mean((saturating(x,*p)-y)**2))),
            "linear_LOOCV_RMSE_M":loocv_rmse(x,y,"linear"),
            "saturating_LOOCV_RMSE_M":loocv_rmse(x,y,"saturating"),
        })
    return {
      "classification":"DESCRIPTIVE_WITHIN_SOURCE_MODEL_SHAPE_SCREEN",
      "source":"Baldwin et al. 2018, DOI 10.1021/acscentsci.8b00223, SI Tables S1/S4",
      "n_rows":sum(r["n"] for r in rows),
      "model_definitions":{
        "linear":"Worg = Wblank + b*Corg",
        "saturating":"Worg = Wblank + A*Corg/(Khalf+Corg)",
        "baseline_M":BASELINE,
        "baseline_is_fixed_to_reported_blank_not_fitted":True
      },
      "results":rows,
      "interpretation":{
        "nonlinear_model_is_empirical_shape_only":True,
        "boundary_fit_means_half_saturation_not_identified_in_observed_range":True,
        "LOOCV_is_high_variance_for_n_4_to_6":True,
        "slopes_are_not_coordination_numbers":True,
        "no_cross_source_pooling":True,
        "no_kW_or_species_fraction_estimated":True
      },
      "decision":"DESCRIPTIVE_ONLY"
    }

if __name__ == "__main__":
    result=analyze()
    out=Path("outputs/u391"); out.mkdir(parents=True,exist_ok=True)
    (out/"U391_C1_WATER_RESPONSE_RESULTS.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
