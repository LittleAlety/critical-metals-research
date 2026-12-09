# U383 — Mixed ML2/ML3 model

This module is a mathematical identifiability demonstration for the conditional model

`D=K2 aL^2+K3 aL^3`

It intentionally uses synthetic activities and does not fit or claim any experimental observation.

## Analytic consequences

- Effective order is bounded by 2 and 3.
- The ML3 fraction rises monotonically with `aL`.
- Equal ML2 and ML3 contributions occur at `aL=K2/K3`.
- Curvature in `ln D` versus `ln aL` reaches 0.25 at the crossover.

## Reproducibility

Run:

`python outputs/u38/u383_mixed_species_model.py --k2 1 --k3 0.5 --out outputs/u38/u383_synthetic_demo.json`

Then run:

`pytest -q outputs/u38/tests/test_u383_mixed_species_model.py`

The output is synthetic and must not be cited as experimental validation.
