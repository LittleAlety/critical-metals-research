# U391-C1 — Baldwin water-response shape audit

Status: **DESCRIPTIVE_ONLY**. This is a within-source empirical shape screen, not a thermodynamic fit.

## Scope and data boundary

Reanalyzes the 29 metal-containing rows already transcribed from Baldwin et al. (2018), DOI 10.1021/acscentsci.8b00223, SI Tables S1/S4. It does not add observations, pool Woodhead acid data with Baldwin water data, or treat the calculated water/nitrate ratio as an independent measurement.

The measured variables are organic-phase metal concentration and organic-phase water concentration. The blank water baseline is fixed at 0.047 M, as in U391-B. A 0.046 M sensitivity is reported for the linear slope.

## Models

For each metal independently:

- Linear: W_org = W_blank + b C_org.
- Saturating empirical curve: W_org = W_blank + A C_org/(K_half + C_org).

Both are descriptive response curves. A and K_half are not species concentrations, coordination numbers, or thermodynamic constants. The saturating curve is flagged as not identified when a parameter hits its broad numerical upper bound. Leave-one-out RMSE is included as a high-variance predictive diagnostic only; n is 4–6 per metal.

## Findings

The linear through-blank slopes reproduce the U391-B values. The saturating curve improves in-sample and LOOCV errors for La and Pr, where six observations span a broader metal-loading range. For Sm, Gd, Dy and Tm, the fitted amplitude reaches the upper bound: within the observed narrow range the saturating model is effectively linear and its half-response scale is not identified. This is evidence against interpreting a fitted curvature parameter as a real saturation threshold.

The data therefore support a metal-dependent *net water-uptake response* as a descriptive observation, but do not distinguish:
1. water associated with a metal-containing complex or its outer sphere;
2. water associated with free extractant;
3. changes in acid/nitrate/water partitioning;
4. changes in aggregation or organic-phase nonideality.

The measured response is not a water coordination number and cannot identify k_W. There is no crossed water-activity design in these rows.

## U391-C model decision

Keep acid and water inventories as separate balance observables. In a general model, distinguish:

- water inventory: W_org = W_background + sum_s w_s c_s + W_unassigned;
- ligand consumption by water-bearing species: U_W = sum_s s_s c_s.

The coefficients w_s and s_s describe different stoichiometric moments and must not be collapsed into one k_W. Their separation requires independently measured water uptake plus an independent ligand/free-extractant or species-sensitive observable, with water activity varied independently of acid activity.

Do not fit a shared acid/water parameter from the current cross-paper data. The current result is a model-design constraint, not parameter recovery.

## Reproduction

```sh
python scripts/u391/u391_c1_water_response.py
python tests/test_u391_c1_water_response.py -v
```

Machine-readable output: `outputs/u391/U391_C1_WATER_RESPONSE_RESULTS.json`.


## Measurement-uncertainty sensitivity (U391-C1.1)

The Baldwin SI methods state that metal concentrations were measured by ICP-OES, organic water by a Metrohm 831 Karl-Fischer coulometer, all analyses were performed in duplicate, and estimated uncertainties are 2% for both metal and water concentrations. The SI reports 21 °C and at least one hour of contact to reach equilibrium (Tables S1/S4; source pages S2–S7).

A 50,000-draw sensitivity calculation was added using independent Gaussian 2% relative errors for each rounded metal and water concentration, and propagating the two measured blank-water values (0.046 and 0.047 M) with the same 2% relative uncertainty. This is **not** a reconstruction of replicate-level data and **not** a formal confidence interval; it is an assumption-conditional measurement-error sensitivity screen.

| Metal | Linear slope 95% sensitivity interval (mol/mol) |
|---|---:|
| La | 1.806–1.963 |
| Pr | 2.495–2.694 |
| Sm | 4.079–4.472 |
| Gd | 4.470–4.935 |
| Dy | 4.242–4.704 |
| Tm | 4.235–4.652 |

Under this assumed error model, the probability of the ordering La < Pr and Pr < Sm is 1.000; Sm < Gd is 0.9987. The Gd/Dy/Tm order is not resolved (P[Gd < Dy] ≈ 0.066; P[Dy < Tm] ≈ 0.421). These are Monte Carlo ordering frequencies under specified error assumptions, **not p-values**. They support a clear descriptive separation between La/Pr and the heavier-element response in this dataset, but do not establish a monotonic trend across the heavy lanthanides.

The SI's calculated “water per nitrate” quantity is explicitly based on subtracting water associated with free TODGA under a constant-average assumption, dividing by three times the metal concentration, and assuming mononuclear neutral Ln-TODGA complexes. We therefore continue to use the directly measured water concentration only and do not use the derived water/nitrate ratio to infer stoichiometry.
