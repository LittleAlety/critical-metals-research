"""Explicit chemical records and conservative scientific gates for recovery.

These utilities test mathematical/bookkeeping conditions. They do not certify
physical accuracy, sampling convergence, target custody, or external replication.
"""
import math
import numpy as np
from .ensemble import R_KJ, ensemble_gibbs

SPECIES_FIELDS = ("metal_id", "ligand_id", "n_ligand", "n_nitrate_total",
                  "n_nitrate_inner", "n_water", "coordination_number", "formal_charge",
                  "multiplicity", "phase", "reference_state", "evidence_grade")


def validate_species_v2(record):
    errors = ["missing:"+key for key in SPECIES_FIELDS if key not in record]
    for key in ("n_ligand", "n_nitrate_total", "n_nitrate_inner", "n_water", "coordination_number"):
        val=record.get(key)
        if val is not None and (type(val) is not int or val < 0):
            errors.append("invalid:"+key)
    n,inner=record.get("n_nitrate_total"),record.get("n_nitrate_inner")
    if n is not None and inner is not None and inner>n: errors.append("inner exceeds total")
    if type(n) is int and record.get("formal_charge") is not None and record["formal_charge"] != 3-n:
        errors.append("charge inconsistent with Ln(III), neutral DGA, nitrate, water model")
    mult=record.get("multiplicity")
    if mult is not None and (type(mult) is not int or mult < 1): errors.append("invalid multiplicity")
    return errors


def dependency_satisfied(record):
    return (record.get("execution") in ("EXECUTED_PASS", "CLOSED")
            and record.get("scientific_evidence") in ("SUPPORTED", "SUPPORTED_CONDITIONALLY")
            and record.get("artifact_completeness")=="VERIFIED"
            and record.get("dependency_satisfied_for_production") is True)


def detailed_report(text):
    return len(text.strip())>=100 and "no detailed report supplied" not in text.lower()


def method_eligible(record):
    return (record.get("independent_geometry_benchmark_passed") is True
            and record.get("independent_energy_benchmark_passed") is True
            and record.get("target_selection_used") is False
            and bool(record.get("external_benchmark_evidence_ids")))


def standard_state_shift(T=298.15, gas_pressure_atm=1., concentration_mol_L=1.):
    if min(T, gas_pressure_atm, concentration_mol_L)<=0: raise ValueError("positive states required")
    return R_KJ*T*math.log(concentration_mol_L*0.082057366080960*T/gas_pressure_atm)


def reaction_standard_state_shift(stoichiometric_coefficients, **kwargs):
    return sum(stoichiometric_coefficients)*standard_state_shift(**kwargs)


def partition(energies, degeneracies=None,T=298.15):
    if not math.isfinite(T) or T<=0: raise ValueError("positive finite T required")
    if len(energies)==0 or any(not math.isfinite(x) for x in energies): raise ValueError("finite energies required")
    d=list(degeneracies) if degeneracies is not None else [1.]*len(energies)
    if len(d)!=len(energies) or any(not math.isfinite(x) or x<=0 for x in d): raise ValueError("positive degeneracies required")
    return ensemble_gibbs(list(energies),d,T)


def unique_basins(records,energy_tolerance=1e-6):
    out={}
    for r in records:
        key=r["symmetry_basin_id"]
        if key in out and abs(out[key]["G_kJ"]-r["G_kJ"])>energy_tolerance:
            raise ValueError("symmetry duplicate has inconsistent energy")
        if key not in out: out[key]=r
    return list(out.values())


def four_state(values, metal_A="Lu", metal_B="La", ligand_I="LI", ligand_II="LII"):
    """G(A,I)+G(B,II)-G(B,I)-G(A,II); historical convention A=Lu, B=La."""
    return values[f"{metal_A}_{ligand_I}"]+values[f"{metal_B}_{ligand_II}"]-values[f"{metal_B}_{ligand_I}"]-values[f"{metal_A}_{ligand_II}"]


def statewise_partition(states,T=298.15):
    return {state:partition(energies,T=T)[0] for state,energies in states.items()}


def omitted_basin_shift(known_partition,missing_energy,degeneracy=1,T=298.15):
    if degeneracy<=0 or T<=0: raise ValueError("positive degeneracy and T required")
    x=math.log(degeneracy)-(missing_energy-known_partition)/(R_KJ*T)
    # Stable log(1+exp(x)).
    return -R_KJ*T*(max(0.,x)+math.log1p(math.exp(-abs(x))))


def grand_potential(G,inventory,chemical_potentials):
    if set(inventory)-set(chemical_potentials): raise ValueError("missing chemical potential")
    return G-sum(n*chemical_potentials[k] for k,n in inventory.items())


def interaction_variance(covariance):
    c=np.array([1.,-1.,-1.,1.])
    cov=np.asarray(covariance,dtype=float)
    if cov.shape!=(4,4) or not np.isfinite(cov).all() or not np.allclose(cov,cov.T): raise ValueError("invalid covariance")
    if np.linalg.eigvalsh(cov).min() < -1e-10: raise ValueError("covariance not positive semidefinite")
    return float(c@cov@c)


def add_contributions(contributions):
    covered=set(); total=0.
    for r in contributions:
        components=set(r["includes"])
        if covered & components: raise ValueError("double counted physical contribution")
        covered |= components; total+=r["value_kJ"]
    return total


def custody_qualified(receipt):
    # Hashing a target answer or a self-authored receipt provides no isolation.
    return (receipt.get("access_isolation_independently_verified") is True
            and receipt.get("external_custodian") is True
            and bool(receipt.get("independent_verification_evidence_id")))


def claims_supported(claims,evidence_ids):
    available=set(evidence_ids)
    return all(c.get("evidence_ids") and set(c["evidence_ids"]) <= available
               and c.get("status")=="SUPPORTED" for c in claims)


def missing_partition_interval(dd_estimate,upper_ratios,T=298.15):
    """Rigorous conditional bound IF each missing/known partition ratio is bounded."""
    required={'Lu_LI','Lu_LII','La_LI','La_LII'}
    if set(upper_ratios)!=required or T<=0 or any(not math.isfinite(u) or u<0 for u in upper_ratios.values()):
        raise ValueError('finite nonnegative per-state partition bounds required')
    c={k:R_KJ*T*math.log1p(v) for k,v in upper_ratios.items()}
    return (dd_estimate-c['Lu_LI']-c['La_LII'],dd_estimate+c['Lu_LII']+c['La_LI'])


def multispecies_response(logK,stoichiometries,log_activity):
    """Fixed reservoirs: ln D, d ln D/d ln aL, second derivative (variance)."""
    n=np.asarray(stoichiometries,dtype=float)
    b=np.asarray(logK,dtype=float)
    if len(n)==0 or n.shape!=b.shape or not np.isfinite(n).all() or not np.isfinite(b).all(): raise ValueError('invalid species data')
    z=b+n*log_activity; shift=float(z.max())
    w=np.exp(z-shift); w/=w.sum()
    mean=float(w@n)
    return shift+math.log(float(np.exp(z-shift).sum())),mean,float(w@((n-mean)**2))
