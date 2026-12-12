# Local nuisance-adjusted acid information

Synthetic only; not a nonlinear profile likelihood. Project the finite-difference derivative of lnD with respect to f onto the orthogonal complement of the three log-k derivative columns. Assumes independent Gaussian lnD errors with SD 0.02, fixed phase ratios, fixed proportional acid binding and correct model. Local SD = sigma / residual norm; not a calibrated confidence interval. Zero loading is structurally nonidentifiable. Higher loading may improve information but real acid binding may change with loading. Run `node scripts/u388/u388_b2_profile_local.mjs`.

```json
[
  {
    "C0_mM": [
      0
    ],
    "N": 18,
    "profile_sensitivity": 2.2210735107918946e-10,
    "local_sd_f": null
  },
  {
    "C0_mM": [
      0.2,
      0.5,
      1,
      2
    ],
    "N": 72,
    "profile_sensitivity": 0.7328921190349055,
    "local_sd_f": 0.027289145947341616
  },
  {
    "C0_mM": [
      0.2,
      1,
      5,
      20
    ],
    "N": 72,
    "profile_sensitivity": 5.275321617291394,
    "local_sd_f": 0.0037912380421402576
  }
]
```

B1 remains provisional; no Python regression tests or independent review performed in this increment.
