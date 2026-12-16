# U394 B25.3A6.8 — excluded series diagnostic

Source blob ccfaa69c3a8c23dc787334b3d1960ad4b743d916. Frozen M3/M3B parameters from preceding report; no refit. Series 3 is excluded by original authors; diagnostic only, not independent validation. No uncertainty supplied for these rows. Acid activity approximated by concentration squared.

```json
[
  {
    "train": 58,
    "rmse": 0.021387181707063423,
    "excluded": [
      {
        "h": 1.015,
        "observed": 0.091,
        "pred": 0.059002150660932576,
        "free": 0.14194829981165644
      },
      {
        "h": 1.922,
        "observed": 0.177,
        "pred": 0.13000212789584165,
        "free": 0.07880916382127902
      },
      {
        "h": 2.741,
        "observed": 0.237,
        "pred": 0.18250422421446025,
        "free": 0.04544019037072747
      },
      {
        "h": 5.008,
        "observed": 0.373,
        "pred": 0.3374398563873477,
        "free": 0.010054220200890219
      }
    ],
    "excluded_rmse": 0.04320583217826258
  },
  {
    "train": 58,
    "rmse": 0.018819182503308586,
    "excluded": [
      {
        "h": 1.015,
        "observed": 0.091,
        "pred": 0.05786936319039542,
        "free": 0.14385161108288513
      },
      {
        "h": 1.922,
        "observed": 0.177,
        "pred": 0.13134137548587752,
        "free": 0.08058011525771822
      },
      {
        "h": 2.741,
        "observed": 0.237,
        "pred": 0.18641260735492354,
        "free": 0.04648818122525577
      },
      {
        "h": 5.008,
        "observed": 0.373,
        "pred": 0.33630610102852054,
        "free": 0.010602232019452148
      }
    ],
    "excluded_rmse": 0.042094760969412295
  }
]
```

Reproduction (Python, from repository root):
```python
import csv, math
rows=list(csv.DictReader(open('data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv')))
for p in [[-0.939453125,-5.1885986328125,-7.947021484375],[-0.990966796875,-4.938720703125,-8.26806640625,-7.541748046875]]:
    for subset in ([r for r in rows if r['used_in_fitting']=='true'],[r for r in rows if r['series']=='3']):
        errors=[]
        for r in subset:
            h=float(r['hno3_aq_equilibrium_M']); L=float(r['todga_M'])
            w=[math.exp(v)*h**(2*(i+1)) for i,v in enumerate(p[:3])]
            z=1+sum(w); y=L*sum((i+1)*v for i,v in enumerate(w))/z+(math.exp(p[3])*h*h if len(p)==4 else 0)
            errors.append((y-float(r['hno3_org_equilibrium_M']))**2)
        print(len(subset),math.sqrt(sum(errors)/len(errors)))
```

Do not interpret predicted free ligand as measured. Next: verify original SI exclusion rationale, profile free ligand and compare water loading. Overall PARTIALLY_SUPPORTED.
