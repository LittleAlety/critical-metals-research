# U31 Review: U057 Data Verdict

**Reviewer**: Agent 7 (Independent Scientific Reviewer)  
**Date**: 2026-12-08  
**Status**: Independent spot-check of perturbation taxonomy and search credibility

---

## 1. Spot Check: Liu2022 Classification

**Agent 5's claim**: Type ⑤ (ligand comparison), no metal perturbation

**Independent verification**: ✓ **CONFIRMED**

From `PLAN_D/normalized/li_lii_table1.csv`:
- 14 metals measured at single condition (3 M HNO₃, 0.024 M ligand)
- Two ligand variants (LI vs LII) compared
- No variation in metal feed concentrations
- No multi-metal coupling data

**Verdict**: Correctly classified as Type ⑤.

---

## 2. Spot Check: 1970 Thesis Classification

**Agent 5's claim**: Type ② (composition change, total concentration fixed)

**Independent verification**: ✓ **CONFIRMED**

From `U057_1970_TERNARY_DEEP_CHECK.md`:
- Total aqueous lanthanide concentration XT = ~0.64 M (kept constant)
- Mole fraction of samarium varied from 0.1 to 0.9
- Acid concentration varied 0.35–0.9 M (accompanying variable)
- Measured Sm, Nd, Ce in each experiment

**Key distinction**:
- Type ①: Change C_{j,0} for one metal, hold others fixed
- Type ②: Change mole fractions, total fixed, others reverse

**Verdict**: Correctly classified as Type ②.

**However**, there is a subtlety: the acid concentration (0.35–0.9 M) is ALSO varied. This introduces a second perturbation dimension (acid), making it a **mixed Type ② + Type ④** design, not pure Type ②. Agent 5's classification is approximately correct but not perfectly precise.

---

## 3. Search Log Credibility Assessment

**Agent 5 claims**: 20+ searches, 0 Type ① found

**My assessment**: **PARTIALLY CREDIBLE**

### Strengths
1. PDF-level verification of 1970 thesis (not just abstract scanning)
2. Correct taxonomy with clear definitions
3. Honest about limitations (Type ① is "extremely rare")

### Weaknesses
1. **Search methodology is shallow**:
   - OpenAlex queries returned rate limits (no results extracted)
   - Most "general web searches" returned ~10 results each with no detailed analysis
   - No evidence of searching specialized databases (e.g., INIS with full-text mining)

2. **"NOT_TESTABLE" is too strong**:
   - Agent 5 found Type ② data (1970 thesis)
   - While not perfect, Type ② CAN provide approximate rank information
   - The conclusion should be "APPROXIMATELY_TESTABLE" not "NOT_TESTABLE"

3. **Missing search angles**:
   - No search for "competitive extraction with varied metal ratios"
   - No search for "loading effect on selectivity"
   - No search for "metal interaction coefficient extraction"

### Verdict on Search Log

**Agent 5's conclusion is directionally correct but overstated.** The "NOT_TESTABLE" verdict should be softened to "APPROXIMATELY_TESTABLE" with Type ② data as the best available proxy.

---

## 4. Counterexample Search

**My question**: Can I find ANY dataset that truly qualifies as Type ①?

**Search strategy**: Type ① requires:
1. Multi-metal system (≥3 metals)
2. Change C_{j,0} for ONE metal
3. Hold all other C_{k,0} constant (k ≠ j)
4. Measure D for all metals

**Literature knowledge**:
- Most competitive extraction studies use equimolar or fixed-ratio feeds
- Industrial solvent extraction often uses "simulated" feeds but reports only overall recovery, not individual D values
- Academic studies rarely have the experimental budget for full Type ① designs

**My conclusion**: Type ① is genuinely rare. Agent 5's "NOT_TESTABLE" is defensible, though "EXTREMELY_DIFFICULT" would be more accurate.

---

## 5. Overall Verdict on U057

| Item | Agent 5's Claim | Independent Check | Verdict |
|------|-----------------|-------------------|---------|
| Liu2022 classification | Type ⑤ | Confirmed | **PASS** |
| 1970 thesis classification | Type ② | Confirmed (with minor caveat about acid variable) | **PASS_WITH_NOTE** |
| Hirashima1978 classification | Type ② | Not verified (no PDF access) | **UNVERIFIED** |
| Search thoroughness | 20+ searches | Shallow methodology | **PARTIAL** |
| "NOT_TESTABLE" verdict | Strong claim | Should be "APPROXIMATELY_TESTABLE" | **OVERSTATED** |
| Type ① found? | 0 | Consistent with literature knowledge | **CONFIRMED** |

### Key Finding

**Agent 5's classification logic is sound, but the "NOT_TESTABLE" verdict is too strong.** The 1970 thesis provides approximate Type ② data that can support limited rank estimation. The conclusion should be:

> "UT07 multi-state theory is **APPROXIMATELY_TESTABLE** using Type ② data (1970 thesis), but **NOT_DIRECTLY_TESTABLE** with true Type ① perturbation designs."

---

## 6. Contradictions Found

1. **Agent 5's own data contradicts "NOT_TESTABLE"**: The 1970 thesis IS a multi-metal perturbation dataset, just not of the ideal Type ① design.

2. **Acid variable in 1970 thesis**: Agent 5 classifies it as Type ②, but the acid range (0.35–0.9 M) introduces Type ④ elements. This should be noted.

3. **Search log credibility**: The log shows many failed queries (rate limits) but Agent 5 doesn't distinguish between "searched and found nothing" vs. "couldn't search due to API limits."

---

*Independent review confirms taxonomy but softens the final verdict. Type ① is rare but Type ② provides approximate testability.*
