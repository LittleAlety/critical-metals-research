# H02: Branching Position Effect Re-verification

## Task Summary
Re-verify PC03/DEC-875 conclusion: **"支化越靠近酰胺氮，重稀土选择性抑制越强"** (branching closer to amide N → stronger HREE suppression).

**Original conclusion (DEC-875):** "三种支化形式效应方向不一致"

## Data Source
- **Stamberga 2020 Table 1:** 15 DGA ligands, each with D for La, Sm, Pr, Nd under identical conditions
- **File:** `PLAN_E/g12_stamberga2020/stamberga2020_table1_15_DGA.csv`

## δ/ε Pair Analysis (Per Lead's Request)

**Lead found two δ/ε pairs** (`PLAN_E/g147_h02_pairs/H02_DELTA_EPSILON.md`):
- Group A (methyl anchor): L5(δ) vs L6(ε)
- Group B (n-octyl anchor): L14(δ) vs L15(ε)

**My independent verification:**

### Group A: Methyl Anchor (L5 vs L6)
| Metric | δ (L5) | ε (L6) | ε/δ | Direction |
|--------|--------|--------|-----|-----------|
| SF_Sm/La | 20.0 | 13.0 | 0.650 | **ε lower** (opposite H02) |
| SF_Nd/Pr | 1.0 | 1.8 | 1.800 | **ε higher** (consistent H02) |
| **Internal consistency** | | | | **NO (contradictory)** |

### Group B: n-Octyl Anchor (L14 vs L15)
| Metric | δ (L14) | ε (L15) | ε/δ | Direction |
|--------|---------|---------|-----|-----------|
| SF_Sm/La | 211.0 | 97.0 | 0.460 | **ε lower** (opposite H02) |
| SF_Nd/Pr | 3.1 | 2.5 | 0.806 | **ε lower** (opposite H02) |
| **Internal consistency** | | | | **YES** |

### Key Findings

1. **组 B 内部一致，但方向与 H02 相反** — ε（更远支化）的 SF 反而更低
2. **组 A 内部矛盾** — 不能作为方向证据
3. **两组都不是等碳数**（ΔC = -2），链长残余效应未完全排除

### Carbon Count Verification
- L5 (δ): 4-butyldecyl = C14；L6 (ε): 5,9-dimethyldecyl = C12 → ΔC = -2
- L14 (δ): n-octyl + C14 = C22；L15 (ε): n-octyl + C12 = C20 → ΔC = -2

## Same Molecular Formula Groups

### Group 1: Methyl + C8 (N-N = methyl, N'-N' = octyl derivatives)
| Ligand | Nprime substituent | Branching position | SF_Sm_La | SF_Nd_Pr |
|--------|-------------------|-------------------|----------|----------|
| L4 | 2-ethylhexyl | β | **56.0** | 2.5 |
| L5 | 4-butyldecyl | δ | **20.0** | 1.0 |
| L6 | 5,9-dimethyldecyl | ε | **13.0** | 1.8 |

**SF_Sm_La trend:** 56 → 20 → 13 (monotonically decreasing)
**Direction:** Consistent with hypothesis (closer branching → lower SF)

**BUT:** L4/L5/L6 are not "same molecular formula" — they have different carbon counts (C10, C14, C12). The monotonic trend is confounded by chain length.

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

### Comparison to PC03/DEC-875 and Lead's Analysis
| Analysis | Method | Result |
|----------|--------|--------|
| PC03/DEC-875 | Original review | "方向不一致" |
| Lead's δ/ε analysis | δ/ε pairs | **组 B 内部一致但与 H02 相反；组 A 矛盾** |
| This analysis (independent) | Verify Lead's δ/ε | **Confirmed: Group B opposite to H02, Group A contradictory** |

**Discrepancy between PC03 and Lead:**
- PC03 found inconsistent direction across all series
- Lead's δ/ε analysis confirms PC03's finding and adds: the only clean δ/ε pair (Group B) contradicts H02

## Key Finding

**The L4-L6 series shows monotonic decrease in SF_Sm_La from β→δ→ε, BUT:**
1. These are NOT the same molecular formula (different carbon counts: C10, C14, C12)
2. The trend is confounded by chain length effect
3. Lead's δ/ε analysis (the cleanest test) shows the opposite direction

**This CONTRADICTS the H02 hypothesis** when tested with the cleanest available data (δ/ε pairs).

## Conclusion

| Hypothesis | Status | Evidence |
|------------|--------|----------|
| "Closer branching → stronger HREE suppression" | **Contradicted by δ/ε data** | Group B: ε (farther) has lower SF than δ (closer) |
| PC03/DEC-875 "方向不一致" | **Confirmed** | δ/ε pairs show inconsistent direction (Group A) or opposite direction (Group B) |

**H02 cannot be verified with current data.** The cleanest test (δ/ε pairs) contradicts the hypothesis, and the L4-L6 trend is confounded by carbon number differences.

**Recommendation:** Need additional series with same molecular formula, same carbon count, only branching position varied.

---

**Evidence Level:** L2 (Stamberga 2020 Table 1 transcribed)
**Method:** Independent verification of Lead's δ/ε analysis + same-formula group analysis
**Limitation:** Only 1 clean δ/ε pair, carbon number confounded
