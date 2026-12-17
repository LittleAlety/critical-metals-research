# U388-A2 — Nobley 2025 condition recovery and model-class gate

Source: Nobley, Klein, Jensen, RSC Advances 15 (2025), 43922–43931, https://doi.org/10.1039/D5RA06672G ; primary full text https://pubs.rsc.org/en/content/articlehtml/2025/ra/d5ra06672g (Experiment; Equilibrium analysis; Fig. 2). Accessed 2026-12-10.

## Recovered conditions
Nd only; TODGA/n-dodecane; equal phase volumes (phi=1); 295 +/- 1 K; triplicate; 5 min contact after two acid pre-equilibrations. Concentration series: LT=0.060–0.40 M, HNO3=0.50 M, initial Nd=4.91 +/- 0.04 mM. Acid series: LT=0.10 M, HNO3=0.20–3.0 M, initial Nd=4.87 +/- 0.04 mM (Fig. 2 caption gives 4.89 mM; retain discrepancy).

## Gate calculation
For a single species n, metal-only depletion bound B=-n*log(1-n*C0/(phi*LT)). For a positive mixture with maximum exponent N, the same bound with N applies: ligand consumption <= N*C0/phi; log-sum response derivative <= N. Acid binding is excluded from this bound.
At nominal C0=0.00491 M:
| LT/M | B(n=3) | B(N=4) |
|---|---:|---:|
|0.060|0.845100|1.586021|
|0.100|0.478042|0.874615|
|0.400|0.112560|0.201385|

None of these nominal endpoints passes a conservative 0.01 lnD metal-only gate. Failure of a sufficient gate does not establish actual error. The paper uses free TODGA corrected for acid and metal; recover SI and figure coordinates rather than treating LT as free ligand.

## Model class correction
The equilibrium discussion supports effective ligand counts 3 and 4, not the previously assumed 2 and 3. A fourth ligand may be outer-sphere; effective extraction exponent is not inner-sphere coordination number. The reported kinetic fitted order 3.25 +/- 0.11 is not an independent equilibrium slope and must not be used as such. For fixed medium and free ligand l, positive 3/4 mixture predicts d ln D/d ln l in [3,4], curvature in [0,0.25], and D/l^3=k3+k4*l. A 2/3-only positive mixture cannot yield a free-ligand slope above 3 under its assumptions. Acid series must be modeled separately; changing acidity changes conditional constants.

## Recovered numerical anchors (not calibration)
The kinetics discussion reports equilibrium D=0.53 +/- 0.04 at 0.40 M acid and D=1106 +/- 54 at 2.6 M acid, both at 0.10 M TODGA. These are different media, not a ligand concentration series. Do not fit k3/k4 to them. No figure coordinates or independent constants recovered yet.

Status: CONDITIONS_RECOVERED; PARAMETER_RECOVERY_BLOCKED pending Fig. 2A coordinates, equilibrium slope and SI free-ligand correction. No independent reviewer or repository regression test performed. No main modification.
