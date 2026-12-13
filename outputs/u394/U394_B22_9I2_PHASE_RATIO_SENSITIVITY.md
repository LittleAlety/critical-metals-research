# U394 B22.9I.2: phase ratio sensitivity and closure projection

Input blob ccfaa69c3a8c23dc787334b3d1960ad4b743d916; 58 author-fit rows. Nominal initial organic acid zero; aqueous initial/final volume assumed unchanged. rho = final organic / aqueous volume. This is a diagnostic, not a measured phase ratio.

Results (M, M²):

```json
{
  "all": {
    "n": 58,
    "rho": 0.6626722523096797,
    "mae1": 0.09389137931034487,
    "maeFit": 0.030769882934055092,
    "positive": 8,
    "requiredMin": -2.500000000000002,
    "requiredMax": 1.2994350282485876,
    "squaredFloor": 0.006559055948275867,
    "meanBias": 0.09124655172413798
  },
  "groups": [
    {
      "g": 1,
      "n": 19,
      "rho": 0.672185697216276,
      "mae1": 0.09178947368421067,
      "maeFit": 0.03582377987997274,
      "positive": 3,
      "requiredMin": -0.7619047619047625,
      "requiredMax": 0.8593749999999997,
      "squaredFloor": 0.005820947368421064,
      "meanBias": 0.09178947368421067
    },
    {
      "g": 2,
      "n": 12,
      "rho": 0.6709048347246663,
      "mae1": 0.10889166666666679,
      "maeFit": 0.03118648403522332,
      "positive": 0,
      "requiredMin": 0.5602836879432606,
      "requiredMax": 1.2994350282485876,
      "squaredFloor": 0.010657645416666679,
      "meanBias": 0.09610833333333342
    },
    {
      "g": 4,
      "n": 27,
      "rho": 0.6466409250075474,
      "mae1": 0.08870370370370367,
      "maeFit": 0.025833622164947275,
      "positive": 5,
      "requiredMin": -2.500000000000002,
      "requiredMax": 0.7485119047619049,
      "squaredFloor": 0.005256870370370366,
      "meanBias": 0.08870370370370367
    }
  ],
  "holdout": [
    {
      "g": 1,
      "rho": 0.6590336968555774,
      "mae": 0.037131581281471954
    },
    {
      "g": 2,
      "rho": 0.6578486771261912,
      "mae": 0.03141638121026983
    },
    {
      "g": 4,
      "rho": 0.671453286327554,
      "mae": 0.02681280269002392
    }
  ]
}
```

For fixed rho, residual r=x+rho*y-t. Any conservative prediction satisfies e_x+rho*e_y=-r. Hence unweighted squared error sum >= r²/(1+rho²), attained by orthogonal projection if projected concentrations remain nonnegative. For positive weights w_x,w_y, minimum weighted squared error is r²/(1/w_x+rho²/w_y). This separates closure incompatibility from equilibrium model error. For rho>=0, x>=t and y>0 precludes exact closure with positive rho (except equality at rho=0). Fitted rho is constrained least squares, not a physical estimate without volume and calibration metadata. Leave-one-series rho uses training rows only; test MAE is closure residual, not equilibrium prediction. No original SI or CI verified.

Reproduce (Python standard library, from repository root):
```python
import csv
with open('data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv') as f:
    d=[tuple(float(a[k]) for k in ('series','hno3_aq_initial_M','hno3_aq_equilibrium_M','hno3_org_equilibrium_M')) for a in csv.DictReader(f) if a['used_in_fitting']=='true']
def rho(d):
    return max(0,sum(y*(t-x) for g,t,x,y in d)/sum(y*y for g,t,x,y in d))
def mae(d,p):
    return sum(abs(x+p*y-t) for g,t,x,y in d)/len(d)
for g in (1,2,4):
    tr=[a for a in d if a[0]!=g]; te=[a for a in d if a[0]==g]
    print(g,rho(tr),mae(te,rho(tr)))
print(rho(d),mae(d,1),mae(d,rho(d)))
```

Decision: do not silently replace nominal phase ratio by fitted value. Recover original phase volumes and analytical uncertainty before data reconciliation; retain raw observations. No evidence upgrade for unified theory.
