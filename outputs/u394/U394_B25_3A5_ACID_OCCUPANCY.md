# U394 B25.3A5: recovered independent acid data and occupancy bounds
Input data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv, blob ccfaa69c3a8c23dc787334b3d1960ad4b743d916; Woodhead 2019 DOI 10.1080/07366299.2019.1625201. Located via main-to-research compare, not default branch search. Existing B22.9 capacity audit and U393 C21 series refits already exist; do not count as new data. B25.3A4 acid species with one proton per ligand or fewer cannot cover high loading.

New bound: assume all measured organic acid is ligand-associated, each state has p/nu <=3, and define rich ligand fraction f as fraction of total ligand in states with p/nu>2. Then H/L <= 2(1-f)+3f, hence f >= max(0,H/L-2). Total occupied fraction >= H/(3L), free fraction <=1-H/(3L). These are conditional bounds, not measured species populations. Unbound organic acid invalidates them. For sensitivity use H lower = Hobs*(1-reported_error/100), L upper = Lobs*(1+dL). Error is hypothetical downward perturbation, not simultaneous confidence coverage. No transfer of constants to Qiu: diluent/conditions and activity model need matching. No original SI verification.

Executed results:
```json
[
  {
    "dL": 0,
    "n": 58,
    "richRequired": 12,
    "overCapacity": 0,
    "peak": {
      "row": 66,
      "s": 2,
      "L": 0.1,
      "h": 8.41,
      "H": 0.282,
      "fit": true,
      "err": 4.1,
      "q": 2.7043799999999996,
      "minOccupied": 0.9014599999999998,
      "minRich": 0.7043799999999996,
      "maxFree": 0.09854000000000018
    },
    "near5": [
      {
        "row": 8,
        "s": 1,
        "L": 0.1,
        "h": 4.746,
        "H": 0.155,
        "fit": true,
        "err": 6.3,
        "q": 1.45235,
        "minOccupied": 0.4841166666666667,
        "minRich": 0,
        "maxFree": 0.5158833333333332
      }
    ]
  },
  {
    "dL": 0.05,
    "n": 58,
    "richRequired": 12,
    "overCapacity": 0,
    "peak": {
      "row": 66,
      "s": 2,
      "L": 0.1,
      "h": 8.41,
      "H": 0.282,
      "fit": true,
      "err": 4.1,
      "q": 2.5755999999999992,
      "minOccupied": 0.858533333333333,
      "minRich": 0.5755999999999992,
      "maxFree": 0.14146666666666696
    },
    "near5": [
      {
        "row": 8,
        "s": 1,
        "L": 0.1,
        "h": 4.746,
        "H": 0.155,
        "fit": true,
        "err": 6.3,
        "q": 1.383190476190476,
        "minOccupied": 0.461063492063492,
        "minRich": 0,
        "maxFree": 0.538936507936508
      }
    ]
  },
  {
    "dL": 0.1,
    "n": 58,
    "richRequired": 8,
    "overCapacity": 0,
    "peak": {
      "row": 66,
      "s": 2,
      "L": 0.1,
      "h": 8.41,
      "H": 0.282,
      "fit": true,
      "err": 4.1,
      "q": 2.458527272727272,
      "minOccupied": 0.8195090909090906,
      "minRich": 0.458527272727272,
      "maxFree": 0.18049090909090937
    },
    "near5": [
      {
        "row": 8,
        "s": 1,
        "L": 0.1,
        "h": 4.746,
        "H": 0.155,
        "fit": true,
        "err": 6.3,
        "q": 1.3203181818181817,
        "minOccupied": 0.44010606060606056,
        "minRich": 0,
        "maxFree": 0.5598939393939395
      }
    ]
  }
]
```

Reproduction:
```js
function audit(csv){const rows=csv.trim().split(/\r?\n/).slice(1).map((l,i)=>{const a=l.split(',');return {row:i+2,s:+a[0],L:+a[1],h:+a[3],H:+a[4],fit:a[7]==='true',err:+a[8]}});return [0,.05,.1].map(dL=>{const a=rows.filter(r=>r.fit).map(r=>{const q=r.H*(1-r.err/100)/(r.L*(1+dL));return {...r,q,minOccupied: q/3,minRich:Math.max(0,q-2),maxFree:1-q/3}});return {dL,n:a.length,richRequired:a.filter(r=>r.minRich>0).length,overCapacity:a.filter(r=>r.q>3).length,peak:a.reduce((a,b)=>a.q>b.q?a:b),near5:a.filter(r=>r.h>=4.5&&r.h<=5.1&&r.L===.1)}})}
// audit(csvText)
```
Next: extend solver with acid-rich states and optional unbound acid; independently constrain free ligand before transferring to metal data. PARTIALLY_SUPPORTED. No CI or main changes.
