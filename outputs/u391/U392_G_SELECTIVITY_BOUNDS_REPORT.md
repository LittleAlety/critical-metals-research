# U392-G — two-metal linear-fractional selectivity bounds

**Status: COMPUTATIONALLY_SUPPORTED / SYNTHETIC_ONLY.** This stage implements a rigorous optimization primitive and a two-metal stoichiometric demonstration. It does not fit experimental distribution ratios or claim a validated extraction mechanism.

## 1. Why this stage

The previous U392-G proposal called for dual-metal competition and separation-factor bounds. A linear-fractional objective is only safely transformed when its denominator is strictly positive over the entire feasible set. Failing to prove that condition can produce a false finite interval or a numerically misleading result.

## 2. Model

The synthetic candidate basis contains 14 columns:
- six acid/TODGA adduct candidates;
- two water/TODGA candidates;
- three metal-A complexes with 1, 2 or 1 associated waters;
- three metal-B analogues.

The five inventory rows are organic acid, organic water, bound TODGA, organic metal A and organic metal B. These are hypothetical stoichiometric columns, not species assignments.

For nonnegative species concentrations c and interval observations:
`y-delta <= A c <= y+delta`.

Define organic loading functionals N(c)=a'c and Q(c)=b'c. For strictly positive, independently measured aqueous concentration intervals, the separation factor is:
`alpha=(N/Caq,A)/(Q/Caq,B)=(Caq,B/Caq,A)*(N/Q)`.

## 3. Charnes-Cooper transformation and denominator gate

First solve:
`q_min = min b'c subject to c>=0, y-delta<=A c<=y+delta`.

Only if q_min > tolerance is a finite fractional interval certified by this implementation. Then set z=t c and t=1/(b'c), obtaining:
`b'z=1; (y-delta)t <= A z <= (y+delta)t; z>=0,t>=0`.
The objective N(c)/Q(c) becomes a'z, a linear program.

If the denominator minimum is zero or numerically indistinguishable from zero, the routine returns `DENOMINATOR_NOT_STRICTLY_POSITIVE` and does not manufacture a finite bound. This is a conservative gate; special cases where numerator and denominator vanish together require a separate limit analysis.

## 4. Synthetic demonstration

The executable script creates a seeded positive concentration vector, generates inventory observations, applies 2% independent interval widths, and computes a loading-ratio interval. It also constructs a case where zero metal-B loading is feasible and verifies that the solver refuses a finite ratio interval.

The aqueous concentration intervals are positive and propagated conservatively:
`alpha_lower=(Caq,B_lower/Caq,A_upper)*R_lower`
`alpha_upper=(Caq,B_upper/Caq,A_lower)*R_upper`.

Machine-readable output: `outputs/u391/U392_G_SELECTIVITY_BOUNDS.json`.

## 5. Tests

Six regression tests cover:
1. the generating ratio lies inside the LP interval;
2. the generating distribution-factor ratio lies inside the propagated interval;
3. zero denominator is detected;
4. infeasible observations are detected;
5. non-positive aqueous intervals are rejected;
6. deterministic synthetic reproduction and evidence-scope labels.

Run:
```sh
python -m unittest tests.test_u392_g_selectivity_bounds -v
python scripts/u391/u392_g_selectivity_bounds.py
```

## 6. Limitations and next work

- No experimental D values are fitted.
- The matrix describes organic-phase candidate inventories; aqueous concentrations are independent measured intervals.
- The candidate species list is hypothetical and incomplete by construction.
- Within-model LP bounds do not cover missing species, activity-coefficient uncertainty, or thermodynamic equilibrium constraints.
- Next stage: compare alternative candidate species sets, add shared free-ligand/activity constraints, then apply only to source-matched experimental systems with both metals measured under the same conditions.
