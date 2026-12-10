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
