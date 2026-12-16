# P6 preflight — 2026-12-16
Status: EXECUTED_FREE_LIGAND_PREFLIGHT / SAMPLING_NOT_CONVERGED / PROSPECTIVE_BLOCKED.
Known LI/LII benchmark only; source DOI 10.1039/D1RA07020G. No new target, no D values used in code, no metal complexes, no solvent, no calibrated ready criterion or residual bound. U404 protocol unchanged.

RDKit 2025.09.4 ETKDGv3/MMFF94s; seeds 13061/13063; no RMS pruning; max 1000 optimization steps. Both ligands C22H44N2O3. All 64/64 and 128/128 generated proposals optimized successfully in two separately executed batches; batches may overlap, not 192 unique conformers. Gas-phase minimum energies are method-specific, not solution free energies. A three-donor oxygen circumradius <= r is a necessary/sufficient equidistant-point existence test for a noncollinear triangle, not a sufficient coordination geometry criterion. Exponential weights over proposals lack basin volumes, proper sampling weights and deduplication; ESS is a weight-concentration diagnostic, not a thermodynamic effective sample size.

| N per seed | ligand | seed | converged | min kcal/mol | ESS | counts at 2.3/2.4/2.5/2.6 A | weighted proportions at 2.3/2.4/2.5/2.6 A |
|---:|---|---:|---:|---:|---:|---|---|
|16|LI|13061|16|41.537194|2.659109|4/9/10/10|.235566/.236465/.806189/.806189|
|16|LI|13063|16|42.214015|2.908573|3/9/9/9|.108430/.112977/.112977/.112977|
|16|LII|13061|16|41.766059|3.022893|4/6/9/9|.065324/.066207/.069339/.069339|
|16|LII|13063|16|41.408919|3.882936|0/4/8/8|0/.025355/.255014/.255014|
|32|LI|13061|32|39.254974|1.596342|7/14/15/16|.008735/.008863/.025368/.169302|
|32|LI|13063|32|41.137368|2.987572|6/17/19/19|.028605/.493732/.495483/.495483|
|32|LII|13061|32|39.305686|1.443618|4/7/12/13|.001661/.032754/.034339/.034667|
|32|LII|13063|32|40.090133|2.420250|0/8/13/13|0/.801863/.840088/.840088|

At 2.5 A, N=32 weighted proportions span .0254–.4955 for LI and .0343–.8401 for LII. No stable rank or metal-specific W is established. Proposal weighting concentration is severe. At 298.15 K the U404 factor-four interval width requires total log-F span <= ln 4, energy span <= RT ln 4 = 3.4366 kJ/mol; half-width 1.7183 if symmetric. These are target precision requirements, not estimates. No bounds on other terms available. Do not set F_other=1. No CI or prospective validation claimed.

Reproduce from repo root:
```sh
python scripts/p6_preflight/p6_preflight.py 16 > /tmp/p6_16.json
python scripts/p6_preflight/p6_preflight.py 32 > /tmp/p6_32.json
```
Local environment has RDKit, numpy, scipy but no installed ORCA/xTB/CREST or verified HPC execution channel. Stamberga et al. DOI 10.1021/acs.inorgchem.0c02861 is a candidate source family only; check repository target reuse, structures, matched equilibrium conditions and answer isolation before selecting a new prospective target. No prospective target is registered here. Next: independent target custodian; calibrated Ln/ligand/medium method; multiple-ligand joint sampling; explicit uncertainty including other contributions. No change to U404/M3 gates.
