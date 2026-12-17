# Exact finite-load gauge breaking (U388-B2-H)

Model: positive coefficients, known distinct positive integer species exponents, fixed common acid-bound fraction f in [0,1), a=1-f, known phase ratio phi. Concentrations M. Let beta_n=k_n a^n and P(u)=sum beta_n u^n, N(u)=u P'(u). At zero metal load D=P(L). An exact zero-load curve on an open interval identifies beta by polynomial uniqueness (or m distinct positive L values for m known exponents, by generalized Vandermonde nonsingularity). It does not identify a.

At one finite-load condition C>0, D=P(u), where u=x/a. P is strictly increasing for u>0, so observed D uniquely determines u. Mass balance gives a(L-u)=C N(u)/(1+phi D). Since C>0 and N>0, u<L. Therefore a=C N(u)/[(1+phi D)(L-u)], and k_n=beta_n/a^n. This proves global structural identifiability under the declared model given exact zero-load coefficients and one exact positive-load observation. Zero-load D means a tracer-limit response, not a measurable ratio with literally zero metal. A recovered a outside (0,1] rejects consistency with the assumed exact model, not necessarily the chemistry under noise.

At C=0, implicit differentiation gives d ln D/dC = -N(L)^2/[a L P(L)(1+phi P(L))]. Hence the tracer-limit loading slope also identifies a, if beta and phi are known. As C approaches zero the inversion is ill-conditioned because L-u approaches zero. No claim of practical identifiability with noisy beta or variable acid binding.

Synthetic verification, beta supplied exactly (not estimated):
```json
{
  "count": 240,
  "max_abs_f_error": 1.6944778913341452e-13,
  "noise": [
    {
      "C": 0.0002,
      "D": 26.6700321952393,
      "f_at_logD_minus_plus_002": [
        0.6284074296023454,
        null
      ]
    },
    {
      "C": 0.001,
      "D": 24.878697351557708,
      "f_at_logD_minus_plus_002": [
        0.34923296311245977,
        -0.03851444768504564
      ]
    },
    {
      "C": 0.005,
      "D": 17.488508307331454,
      "f_at_logD_minus_plus_002": [
        0.23444928609011584,
        0.16227959374528367
      ]
    },
    {
      "C": 0.02,
      "D": 4.869490319742872,
      "f_at_logD_minus_plus_002": [
        0.21047567948037704,
        0.18931747617266548
      ]
    }
  ]
}
```
Noise perturbations are deterministic +/-0.02 in lnD, not confidence intervals; null means D exceeds or equals the tracer-limit value. Negative f estimates are intentionally not clipped. Run node scripts/u388/u388_b2_exact_gauge_break.mjs. Executed equivalent JS in tool runtime; no Python suite or independent reviewer this increment. Experimental data not recovered. This theorem strengthens prior local/profile evidence but does not establish real species identity.
