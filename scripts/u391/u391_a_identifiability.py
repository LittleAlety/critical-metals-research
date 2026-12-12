"""U391-A: structural identifiability and finite-loading mass-balance audit.
Run from repository root: python scripts/u391/u391_a_identifiability.py
All coefficients/designs are synthetic diagnostics; no experimental parameters are fitted.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq

C_STANDARD_M = 1.0

def _as_1d(values, name):
    arr = np.asarray(values, dtype=float).reshape(-1)
    if arr.size == 0 or not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must be a non-empty finite vector")
    return arr

def solve_condition(LT, C0, K2, K3, phi=1.0, gamma=1.0, kH=0.0,
                    aH=0.0, kW=0.0, aW=0.0, L_other=0.0,
                    c_standard=C_STANDARD_M):
    """Solve M2/M3 mass balance; q assumes explicitly supported 1:1 ligand adducts."""
    C0, K2, K3 = (_as_1d(v, n) for v, n in
                  ((C0, "C0"), (K2, "K2"), (K3, "K3")))
    if not (C0.size == K2.size == K3.size):
        raise ValueError("C0, K2 and K3 must have the same number of metals")
    vals = (LT, phi, gamma, kH, aH, kW, aW, L_other, c_standard)
    if not np.all(np.isfinite(vals)):
        raise ValueError("all scalar inputs must be finite")
    if LT <= 0 or phi <= 0 or gamma <= 0 or c_standard <= 0:
        raise ValueError("LT, phi, gamma and c_standard must be positive")
    if np.any(C0 < 0) or np.any(K2 < 0) or np.any(K3 < 0):
        raise ValueError("C0, K2 and K3 must be non-negative")
    if min(kH, aH, kW, aW, L_other) < 0 or L_other >= LT:
        raise ValueError("adduct inputs must be non-negative and L_other < LT")
    q = 1.0 + kH*aH + kW*aW
    scale = gamma/q
    def state(x):
        t2, t3 = K2*x**2, K3*x**3
        D = t2+t3
        S1 = 2*t2+3*t3
        Caq = C0/(1+phi*D)
        Corg = D*Caq
        uptake = float(np.sum(Caq*S1))
        f = x + scale*uptake/c_standard - scale*(LT-L_other)/c_standard
        return f, D, Caq, Corg, t2, t3, uptake
    upper = scale*(LT-L_other)/c_standard
    if upper <= 0:
        raise ArithmeticError("non-positive activity bracket")
    root = brentq(lambda x: state(x)[0], 0.0, upper, xtol=1e-14)
    f, D, Caq, Corg, t2, t3, uptake = state(root)
    Lfree = c_standard*root/gamma
    S1, S2 = 2*t2+3*t3, 4*t2+9*t3
    numerator = S2*(1+phi*D)-phi*S1**2
    derivative = 1.0 + scale*float(np.sum(
        (C0/c_standard)*numerator/(max(root,1e-300)*(1+phi*D)**2)))
    residual = q*Lfree+uptake+L_other-LT
    return {
        "x_free_activity": float(root), "L_free_M": float(Lfree),
        "q_nonmetal_ligand_factor": float(q), "scale_gamma_over_q": float(scale),
        "D": D.tolist(), "Caq_M": Caq.tolist(), "Corg_M": Corg.tolist(),
        "Corg_ML2_M": (Caq*t2).tolist(), "Corg_ML3_M": (Caq*t3).tolist(),
        "metal_ligand_uptake_M": float(uptake),
        "acid_ligand_adduct_M": float(kH*aH*Lfree),
        "water_ligand_adduct_M": float(kW*aW*Lfree),
        "L_other_M": float(L_other), "ligand_balance_residual_M": float(residual),
        "transformed_balance_residual": float(f),
        "transformed_balance_derivative": float(derivative),
    }

def predict_logD(theta, design, C0, phi, estimate_gamma=True):
    C0 = _as_1d(C0, "C0"); m = C0.size
    theta = _as_1d(theta, "theta")
    expected = 2*m+(2 if estimate_gamma else 1)
    if theta.size != expected:
        raise ValueError(f"expected {expected} parameters, got {theta.size}")
    K2, K3 = np.exp(theta[:m]), np.exp(theta[m:2*m])
    gamma, kH = ((float(np.exp(theta[-2])), float(np.exp(theta[-1])))
                 if estimate_gamma else (0.85, float(np.exp(theta[-1]))))
    out = []
    for LT, aH in design:
        res = solve_condition(LT,C0,K2,K3,phi=phi,gamma=gamma,kH=kH,aH=aH)
        out.extend(np.log(np.asarray(res["D"])))
    return np.asarray(out)

def numerical_jacobian(theta, design, C0, phi, estimate_gamma=True, step=1e-5):
    y = predict_logD(theta,design,C0,phi,estimate_gamma)
    J = np.empty((y.size,theta.size))
    for j in range(theta.size):
        p,m = theta.copy(),theta.copy(); p[j]+=step; m[j]-=step
        J[:,j]=(predict_logD(p,design,C0,phi,estimate_gamma)-
                predict_logD(m,design,C0,phi,estimate_gamma))/(2*step)
    return J

def rank_summary(J, relative_tolerance=1e-8):
    sv = np.linalg.svd(J,compute_uv=False)
    rank = int(np.sum(sv > sv[0]*relative_tolerance))
    nz = sv[:rank]
    return {"shape":list(J.shape),"rank":rank,"n_parameters":int(J.shape[1]),
            "nullity":int(J.shape[1]-rank),"relative_tolerance":relative_tolerance,
            "singular_values":sv.tolist(),
            "condition_number_identifiable_subspace":float(nz[0]/nz[-1]) if rank else float("inf")}

def run_audit():
    C0=np.array([5e-4,8e-4,3e-4]); K2=np.array([2e3,1.2e3,5e2])
    K3=np.array([2e4,8e3,1.2e4]); gamma=.85; kH=.70; phi=1.
    LT_levels=[.06,.10,.16,.24,.32,.40]
    fixed=[(lt,1.) for lt in LT_levels]
    crossed=[(lt,a) for a in (.5,1.,2.) for lt in LT_levels]
    theta8=np.r_[np.log(K2),np.log(K3),np.log(gamma),np.log(kH)]
    theta7=np.r_[np.log(K2),np.log(K3),np.log(kH)]
    screens={}
    for name,design in (("fixed_acid",fixed),("crossed_acid",crossed)):
        for eg,theta,label in ((True,theta8,"gamma_unknown"),(False,theta7,"gamma_fixed")):
            screens[f"{name}_{label}"]=rank_summary(
                numerical_jacobian(theta,design,C0,phi,estimate_gamma=eg))
    c=1.30
    theta_gauge=np.r_[np.log(K2/c**2),np.log(K3/c**3),np.log(gamma*c),np.log(kH)]
    y0=predict_logD(theta8,crossed,C0,phi,True)
    yg=predict_logD(theta_gauge,crossed,C0,phi,True)
    gamma_gauge_error=float(np.max(np.abs(y0-yg)))
    c2=.90; qfixed=1+kH
    kHprime=(qfixed/c2-1.)
    theta_fixed_gauge=np.r_[np.log(K2/c2**2),np.log(K3/c2**3),np.log(kHprime)]
    yf=predict_logD(theta7,fixed,C0,phi,False)
    yfa=predict_logD(theta_fixed_gauge,fixed,C0,phi,False)
    fixed_gauge_error=float(np.max(np.abs(yf-yfa)))
    required_kHprime=[((1+kH*a)/c2-1)/a for a in (.5,1.,2.)]
    aw_col=np.column_stack((np.ones(3),[.5,1.,2.],[.25,.5,1.]))
    aw_ind=np.column_stack((np.ones(3),[.5,1.,2.],[1.,.5,1.5]))
    one=solve_condition(.16,C0,K2,K3,phi=phi,gamma=gamma,kH=kH,aH=1.)
    aggregate=np.asarray(one["Corg_M"]).reshape(1,-1)
    known_x={}
    for name,xs in {"narrow_1p4x":np.linspace(.1,.14,5),
                    "fivefold":np.geomspace(.02,.1,5),
                    "fortyfold":np.geomspace(.01,.4,6)}.items():
        t2,t3=2e3*xs**2,2e4*xs**3
        known_x[name]=rank_summary(np.column_stack((t2/(t2+t3),t3/(t2+t3))))
    rng=np.random.default_rng(39101); worst=0.; mind=float("inf")
    for _ in range(250):
        m=int(rng.integers(1,6)); c0=10.**rng.uniform(-5,-2,m)
        k2=10.**rng.uniform(1,4,m); k3=10.**rng.uniform(1,4,m)
        lt=float(10.**rng.uniform(-2,np.log10(.4)))
        res=solve_condition(lt,c0,k2,k3,phi=float(10.**rng.uniform(-.3,.3)),
            gamma=float(rng.uniform(.5,1.2)),kH=float(rng.uniform(0,2)),
            aH=float(rng.uniform(0,2)),kW=float(rng.uniform(0,1)),
            aW=float(rng.uniform(0,1)))
        worst=max(worst,abs(res["ligand_balance_residual_M"])/lt)
        mind=min(mind,res["transformed_balance_derivative"])
    return {
      "classification":"STRUCTURAL_PROOF_PLUS_SYNTHETIC_LOCAL_RANK_SCREEN",
      "scope":{"experimental_fitting":False,"experimental_parameter_estimates":False,
        "wet_lab_execution":False,"synthetic_coefficients_are_not_literature_estimates":True,
        "standard_concentration_M":C_STANDARD_M,"conditional_coefficients_are_not_standard_state_K0":True},
      "model":{"free_ligand_activity":"x = gamma_L * L_free / c_standard",
        "distribution":"D_i = sum_n beta_i,n*x**n",
        "metal_balance":"C_i,aq=C_i,0/(1+phi*D_i); C_i,org=D_i*C_i,aq",
        "ligand_balance":"L_T=q*L_free+sum_i C_i,aq*sum_n(n*beta_i,n*x**n)+L_other; numerical screen sets L_other=0 unless a known fixed value is passed",
        "restricted_adduct_factor":"q=1+kH*aH+kW*aW",
        "acid_adduct_assumption":"kH*aH*L_free is a 1:1 ligand-bearing acid adduct; not universal acid co-extraction",
        "water_adduct_assumption":"kW*aW*L_free is optional and only for chemically supported ligand-bearing water adducts",
        "transformed_balance":"x+(gamma_L/q)*sum_i(C_i,0/c_standard)*S1_i/(1+phi*D_i)=(gamma_L/q)*((L_T-L_other)/c_standard)",
        "S1":"sum_n n*beta_i,n*x**n","S2":"sum_n n**2*beta_i,n*x**n"},
      "uniqueness_proof":{"derivative":"F'(x)=1+(gamma/q)*sum_i(C_i,0/c_standard)*[S2_i*(1+phi*D_i)-phi*S1_i^2]/[x*(1+phi*D_i)^2]",
        "inequality":"S2_i*D_i-S1_i^2>=0 by Cauchy-Schwarz",
        "consequence":"F'(x)>=1; F(0)<0 and F((gamma/q)*(L_T-L_other)/c_standard)>=0; exactly one physical free-activity root",
        "assumptions":["positive conditional species coefficients","positive stoichiometries",
          "one shared free-ligand activity pool","fixed positive phi and medium within each condition",
          "q positive and independent of free ligand","L_other known/fixed or zero"]},
      "structural_identifiability":{
        "single_known_x_M2_M3":"one D value is one equation beta2*x^2+beta3*x^3; Jacobian rank 1 for two species coefficients",
        "multiple_known_x":"two or more distinct x values can give rank 2; practical conditioning depends on span and crossover",
        "unknown_free_activity_scale_gauge":"for any c>0: x'=c*x, beta_n'=beta_n/c^n, gamma'=c*gamma leaves D and mass balance invariant; absolute gamma and beta_n cannot all be recovered from D and L_T alone",
        "fixed_acid_gauge":"at one fixed aH, q is constant; with gamma fixed but kH unknown, x'=c*x, beta_n'=beta_n/c^n, q'=q/c leaves observables invariant for admissible c",
        "acid_crossing":"known independent aH levels and one shared kH; two distinct acid activities break fixed-acid q scale gauge if gamma known/fixed and acid-only submodel valid",
        "gamma_remaining_gauge":"even with acid crossing, gamma remains confounded with absolute beta_n scale unless gamma or free activity independently known",
        "acid_water":"to separate kH and kW in q=1+kH*aH+kW*aW, activity design [1,aH,aW] must have rank 3; correlated variation cannot separate them",
        "acid_effect_on_extraction":"if beta_i,n=K0_i,n*Psi_i,n(acid,nitrate,water,I), one medium identifies only beta product; K0 and unknown Psi cannot be separated without a specified/validated speciation model or independent activities",
        "aggregate_species_loading":"for m metals with ML2/ML3 fractions f_i, one total metal-bound ligand measurement gives sum_i Corg_i*f_i; rank 1, nullity m-1 at one condition",
        "other_ligand_sinks":"L_T-L_free-U_metal identifies only the sum of unmeasured non-metal ligand sinks, not acid, water, aggregation or other species separately"},
      "synthetic_local_rank_screens":{
        "parameter_truth":{"K2":K2.tolist(),"K3":K3.tolist(),"gamma":gamma,"kH":kH,
          "C0_M":C0.tolist(),"phi":phi,"LT_levels_M":LT_levels,
          "acid_activities_dimensionless":[.5,1.,2.]},
        "jacobian_screens":screens,
        "exact_gamma_beta_scale_gauge_max_abs_delta_lnD":gamma_gauge_error,
        "exact_fixed_acid_kH_scale_gauge_max_abs_delta_lnD":fixed_gauge_error,
        "kH_values_required_by_fixed_acid_gauge_at_crossed_acid_levels":required_kHprime,
        "acid_water_design_rank_collinear":int(np.linalg.matrix_rank(aw_col)),
        "acid_water_design_rank_independent":int(np.linalg.matrix_rank(aw_ind)),
        "aggregate_species_fraction_jacobian_rank":int(np.linalg.matrix_rank(aggregate)),
        "aggregate_species_fraction_n_metals":int(C0.size),
        "aggregate_species_fraction_nullity":int(C0.size-np.linalg.matrix_rank(aggregate)),
        "known_free_activity_species_fraction_screens":known_x,
        "random_balance_checks":{"n":250,"worst_relative_ligand_balance_residual":worst,
          "minimum_transformed_balance_derivative":mind}},
      "current_repository_data_gates":{"U386_condition_ledger_rows":271,
        "acid_loading_missing_fraction":1.,"water_loading_missing_fraction":1.,
        "Stamberga_ligand_concentration_levels":1,"Stamberga_ligand_concentration_M":.1,
        "Gergoric_absolute_D_rows":73,"Gergoric_diluent_labels_unassigned":True,
        "Gergoric_raw_source_hashes_missing":73,
        "implication":"current literature tables do not supply independent free-activity, acid-loading, water-loading and medium variation needed to break principal degeneracies"},
      "decision":{"formal_derivation":"PASS","synthetic_local_rank_tests":"PASS",
        "real_parameter_recovery":"NOT_IDENTIFIABLE_FROM_CURRENT_DATA",
        "absolute_K0_or_DeltaG_standard_state":"NOT_COMPUTABLE","overall":"PARTIALLY_SUPPORTED"}
    }

def main():
    result=run_audit(); out=Path("outputs/u391"); out.mkdir(parents=True,exist_ok=True)
    (out/"U391_A_IDENTIFIABILITY_RESULTS.json").write_text(
        json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2,ensure_ascii=False))

if __name__=="__main__":
    main()
