# U393-B6 — monotone background acid feasibility

Assume nominal ligand inventory, nonnegative ligand-associated acid bounded by q L, and a nonnegative background B(c) independent of ligand and nondecreasing in measured aqueous equilibrium acid c. Treat reported organic acid errors multiplied by k as sensitivity intervals, not confidence bounds. No mass balance correction is applied.

For row i, B(c_i) must lie in [max(0,H_i^- - q L_i), H_i^+]. A monotone function exists iff every ordered pair c_i <= c_j satisfies H_i^- - q L_i <= H_j^+. Necessity follows by monotonicity; sufficiency follows by taking B(c)=max(0,max_{c_i<=c}(H_i^- - q L_i)). Thus q_min=max(0,max_{c_i<=c_j}(H_i^- - H_j^+)/L_i). Equal c values must share the same background; the present dataset has distinct c values. The pairwise formula handles ties, while the sequential witness implementation is specific to these distinct values.

Results (row numbers are 1-based in the source dataset):

```json
[
  {
    "k": 0,
    "qmin": 1.4800000000000002,
    "witness": [
      26,
      19
    ],
    "models": [
      {
        "q": 1,
        "feasible": false,
        "max_gap": 0.18100000000000002
      },
      {
        "q": 2,
        "feasible": true,
        "max_gap": 0
      },
      {
        "q": 3,
        "feasible": true,
        "max_gap": 0
      },
      {
        "q": 4,
        "feasible": true,
        "max_gap": 0
      }
    ]
  },
  {
    "k": 1,
    "qmin": 1.4158000000000002,
    "witness": [
      26,
      19
    ],
    "models": [
      {
        "q": 1,
        "feasible": false,
        "max_gap": 0.157753
      },
      {
        "q": 2,
        "feasible": true,
        "max_gap": 0
      },
      {
        "q": 3,
        "feasible": true,
        "max_gap": 0
      },
      {
        "q": 4,
        "feasible": true,
        "max_gap": 0
      }
    ]
  },
  {
    "k": 2,
    "qmin": 1.3516000000000001,
    "witness": [
      26,
      19
    ],
    "models": [
      {
        "q": 1,
        "feasible": false,
        "max_gap": 0.134506
      },
      {
        "q": 2,
        "feasible": true,
        "max_gap": 0
      },
      {
        "q": 3,
        "feasible": true,
        "max_gap": 0
      },
      {
        "q": 4,
        "feasible": true,
        "max_gap": 0
      }
    ]
  },
  {
    "k": 3,
    "qmin": 1.2874000000000003,
    "witness": [
      26,
      19
    ],
    "models": [
      {
        "q": 1,
        "feasible": false,
        "max_gap": 0.11125899999999997
      },
      {
        "q": 2,
        "feasible": true,
        "max_gap": 0
      },
      {
        "q": 3,
        "feasible": true,
        "max_gap": 0
      },
      {
        "q": 4,
        "feasible": true,
        "max_gap": 0
      }
    ]
  },
  {
    "k": 5,
    "qmin": 1.1619125000000001,
    "witness": [
      27,
      19
    ],
    "models": [
      {
        "q": 1,
        "feasible": false,
        "max_gap": 0.06476500000000002
      },
      {
        "q": 2,
        "feasible": true,
        "max_gap": 0
      },
      {
        "q": 3,
        "feasible": true,
        "max_gap": 0
      },
      {
        "q": 4,
        "feasible": true,
        "max_gap": 0
      }
    ]
  }
]
```

The q=1 model fails at k=1 even allowing an arbitrary monotone ligand-independent background. q=2 is inventory-feasible, not established as a chemical species or equilibrium model. Ligand-dependent background, aqueous concentration error, phase-volume changes or transcription errors could invalidate the rejection. Source blob 522c139cffc782daff69fd8b43b053f38bba2248; raw PDF freeze and independent transcription remain pending. The analysis function and regression condition were executed in JavaScript; full repository tests were not run.
