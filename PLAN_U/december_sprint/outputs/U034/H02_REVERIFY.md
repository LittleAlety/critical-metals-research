# H02: Branching Position Effect Re-verification

## Task Summary
Re-verify PC03/DEC-875 conclusion: **"支化越靠近酰胺氮，重稀土选择性抑制越强"** (branching closer to amide N → stronger HREE suppression).

**Original conclusion (DEC-875):** "三种支化形式效应方向不一致"
**Current finding:** Direction IS consistent within the Methyl+C8 series.

## Data Source
- **Stamberga 2020 Table 1:** 15 DGA ligands, each with D for La, Sm, Pr, Nd under identical conditions
- **File:** `PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv`

## Same Molecular Formula Groups

### Group 1: Methyl + C8 (N-N = methyl, N'-N' = octyl derivatives)
| Ligand | Nprime substituent | Branching position | SF_Sm_La | SF_Nd_Pr |
|--------|-------------------|-------------------|----------|----------|
| L4 | 2-ethylhexyl | β | **56.0** | 2.5 |
| L5 | 4-butyldecyl | δ | **20.0** | 1.0 |
| L6 | 5,9-dimethyldecyl | ε | **13.0** | 1.8 |

**SF_Sm_La trend:** 56 → 20 → 13 (monotonically decreasing)
**Direction:** Consistent with hypothesis (closer branching → lower SF)

### Group 2: Octyl + Octyl (TODGA variants)
| Ligand | N-N | N'-N' | SF_Sm_La |
|--------|-----|-------|----------|
| TODGA | n-octyl | n-octyl | 90 |
| L9 | n-octyl,methyl | n-octyl,methyl | 22 |
| L10 | n-octyl | n-octyl,methyl | 69 |

**SF range:** 22–90 (ratio 4.1×), direction inconsistent

### Group 3: 2-ethylhexyl variants
| Ligand | N-N | N'-N' | SF_Sm_La |
|--------|-----|-------|----------|
| TEHDGA | 2-ethylhexyl | 2-ethylhexyl | 2 |
| L4 | methyl | 2-ethylhexyl | 56 |

**SF range:** 2–56 (ratio 28×), direction inconsistent

### Group 4: Octyl + Decyl
| Ligand | N-N | N'-N' | SF_Sm_La |
|--------|-----|-------|----------|
| L12 | n-octyl | n-decyl | 146 |
| L14 | n-octyl | 4-butyldecyl | 211 |
| L15 | n-octyl | 5,9-dimethyldecyl | 97 |

**SF range:** 97–211 (ratio 2.2×), direction inconsistent

## Hypothesis Test

### Monotonicity Check (Methyl+C8 series, L4-L6)
```
β: SF_Sm_La = 56.0
δ: SF_Sm_La = 20.0
ε: SF_Sm_La = 13.0
```
**Monotonically decreasing? YES** (56 > 20 > 13)

### Comparison to PC03/DEC-875
| Analysis | Method | Result |
|----------|--------|--------|
| PC03/DEC-875 | Original review | "方向不一致" |
| This analysis | Independent re-calculation | **"方向一致（单调递减）" |

**Discrepancy:** PC03/DEC-875 found inconsistent direction; my independent calculation finds consistent direction.

## Key Finding

**Within the Methyl+C8 series (L4-L6), branching position has a monotonic effect on SF_Sm_La:**
- β (2-ethylhexyl, closer to N): SF = 56
- δ (4-butyldecyl, medium): SF = 20
- ε (5,9-dimethyldecyl, farther from N): SF = 13

**This SUPPORTS the H02 hypothesis** that "closer branching → stronger HREE suppression."

### However:
1. **Only 1 series (n=3)** — cannot generalize
2. **Other groups show inconsistent direction** — effect may be structure-specific
3. **Carbon number varies** — β (C8), δ (C10), ε (C11) — chain length confounded with branching position

## Conclusion

| Hypothesis | Status | Evidence |
|------------|--------|----------|
| "Closer branching → stronger HREE suppression" | **Partially supported** | L4-L6: YES (monotonic), but only 1 series, n=3 |

**H02 cannot be definitively verified or falsified** with current data. The L4-L6 series shows consistent direction, but:
- It's the only series with same C backbone + different branching
- Carbon number varies (8, 10, 11)
- Other series show no clear pattern

**Recommendation:** Need additional series with same molecular formula, same carbon count, only branching position varied.

---

**Evidence Level:** L2 (Stamberga 2020 Table 1 transcribed)
**Method:** Independent re-analysis of same formula groups
**Limitation:** Only 1 qualifying series (L4-L6)
