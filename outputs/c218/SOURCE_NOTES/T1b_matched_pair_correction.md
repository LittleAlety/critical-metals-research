# T1b Matched Pair Correction: Chemistry Error in Original Classification

## The Error
I incorrectly classified `10.1081/sei-120030389` (Narita 2004) as a "matched pair with MW diff ≈ 1.97 (CH₂ vs O)". This is chemically wrong.

## Why It's Wrong

### Actual Structure Relationship
```
malonamide (MA):    R₂N−CO−CH₂−CO−NR₂
DOODA:              R₂N−CO−CH₂−O−CH₂−CO−NR₂
```

The transformation is: **INSERT −CH₂−O− into the bridge**
- Not replacement of CH₂ with O
- Not single-atom substitution

### Actual MW Difference
```
O = 15.999
C = 12.011
H = 1.008

Insert −CH₂−O− = 12.011 + 2×1.008 + 15.999 = +30.026
Replace −CH₂− → −O− = 15.999 − 14.027 = +1.972  (WRONG TRANSFORMATION)
```

The +1.97 MW diff would give `R₂N−CO−O−CO−NR₂` — an **anhydride/imide**, not a stable diamide.

## Correct Classification

| Type | Relationship | MW Diff | Rot Diff | Exists in Diamide Family? |
|------|---|---|---|---|
| **T1a (current)** | Chain extension: malonamide → DOODA | **+30.03** | +2 | YES, but NOT matched pair |
| **T1b (desired)** | Single-atom replacement: −CH₂− → −O− | **+1.97** | ≤1 | **NO** — destroys diamide scaffold |

## What This Means

1. **There is NO matched pair with MW diff ≈ 1.97 in the diamide family**
2. The "8 groups with MW diff 30.03" in D16 are **all chain extensions**, not matched pairs
3. Only 1 of these 8 has a common source (ref=5), confirming W54's "single source" finding

## Where to Look Instead

True matched pairs with −CH₂−/−O−/−S− replacement exist in:
- **Single amides** (not diamides): R−CO−NH₂ vs R−CO−NHR' (N-substitution)
- **Ether/thioether/alkane** in non-amide position: e.g., crown ethers vs thioethers
- **DGA derivatives**: N,N,N',N'-tetraoctyl-DGA vs N,N,N',N'-tetraoctyl-3,6-dithiaoctanediamide (if synthesized)

## Action Items

1. **Reclassify T1a** as "chain extension series" (MW +30), not matched pair
2. **Search T1b** in non-diamide scaffolds (crown ethers, cryptands, etc.)
3. **Do NOT cite** Narita 2004 as evidence for H_ether matched pair
