# Generalized Multistate Response Theory for Rare-Earth Extraction

## 1. Mathematical Framework

### 1.1 State-Vector Mediation

Let the system be described by a state vector **z** = (z₁, ..., z_q) of q independent intensive variables (e.g., activities, concentrations, degrees of saturation). Each distribution coefficient D_i depends on **z**:

```
D_i = D_i(z₁, ..., z_q)
```

For a perturbation ε = (ε₁, ..., ε_n) in n independent experimental inputs (e.g., acid concentration, extractant concentration, diluent composition, metal loading), the total differential gives:

```
∂ln D_i / ∂ε_j = Σ_{a=1}^q (∂ln D_i/∂z_a) · (∂z_a/∂ε_j)
```

Define the **sensitivity matrix** A (n × q) and the **mediation matrix** B (q × n):

```
A_{ia} = ∂ln D_i/∂z_a    B_{aj} = ∂z_a/∂ε_j
```

Then the **response matrix** J (n × n) is:

```
J = A · B
```

### 1.2 Rank Condition

Since rank(J) ≤ min(rank(A), rank(B)) and rank(B) ≤ q (B is q × n), we have the fundamental upper bound:

```
rank(J) ≤ q
```

**Interpretation**: The number of independent response directions in the system cannot exceed the number of independent state variables. If q = 1 (single state variable), all metals respond in lockstep (rank 1); if q = 2, at most 2 independent response directions exist.

### 1.3 When the Rank Bound Can Be Violated

The derivation assumes **complete mediation**: every effect of ε_j on D_i flows through **z**. If this assumption fails, the differential chain rule gains a direct term:

```
∂ln D_i/∂ε_j = Σ_a (∂ln D_i/∂z_a)(∂z_a/∂ε_j) + (∂ln D_i/∂ε_j)_direct
```

The **direct term** (∂ln D_i/∂ε_j)_direct ≠ 0 arises when:

1. **Metal-specific non-ideality**: Activity coefficients γ_i depend on C_i (or total metal concentration) through extended Debye-Hückel or Pitzer models, giving:
   ```
   ∂ln D_i/∂C_{j,0} ≠ 0  even when i ≠ j via cross-term activity coefficients
   ```

2. **Metal-metal direct complexation**: Formation of binuclear or polynuclear complexes (e.g., M₁-M₂-μ-OH) not mediated by free extractant.

3. **Site saturation / competitive adsorption**: In the organic phase, metal-loaded sites change the free site population nonlinearly. If metal i saturates sites that metal j would otherwise use, the effect is mediated by **organic-phase loading**—a state variable. But if the saturation also changes the *local environment* (e.g., viscosity, polarity) independently of bulk composition, a direct term appears.

4. **Phase-ratio changes**: Volume changes (e.g., due to extraction-induced density changes) alter concentrations directly without changing any intensive state variable first.

5. **Kinetic trapping / metastable phases**: If the system can access multiple local minima in free energy, the response depends on path history, which is not captured by instantaneous **z**.

**Strict Condition for Rank Violation**:

```
rank(J) > q   ⇔   ∃ i, j such that (∂ln D_i/∂ε_j)_direct ≠ 0
```

Equivalently, the rank bound is preserved **if and only if**:

```
∀ i, j:  δD_i(ε) depends on ε only through z(ε)
```

This is the **complete mediation condition**.

---

## 2. Three Models (M1, M2, M3)

### 2.1 Model M1: Single State Variable (Free Extractant Activity)

**State variable**: a_L = activity of free extractant in organic phase

**Definition**: a_L = γ_L · [L]/C⁰, where γ_L is activity coefficient, [L] is free extractant concentration, C⁰ is standard concentration (1 M).

**Assumptions**:
1. All metal-extractant complexes are 1:1 or 1:2 (no higher stoichiometry).
2. Metal loading is dilute enough that activity coefficients are constant (ideal dilute solution).
3. No competitive metal-metal effects.
4. Acid dependence enters only through protonation of extractant: L + H⁺ ⇌ HL⁺.

**State equations** (for metal i, charge +3):

```
[ML₃] = K_ex · a_L³ · a_{M³⁺}     (extraction equilibrium)
D_i = [ML₃] / [M³⁺]_aq = K_ex · a_L³ · γ_{M³⁺} · [M³⁺]_aq / [M³⁺]_aq
```

**Conservation**: Total extractant C_L = [L] + Σ_i 3[ML₃] + [HL⁺]

**Mediation**: Acid changes a_L through protonation; metal loading changes a_L through complexation.

**Rank bound**: rank(J) ≤ 1

**Parameters per metal**: log K_ex, ν (stoichiometry, assumed 3 for trivalent lanthanides) → **2 parameters/metal**

**Total parameters**: For n metals, 2n parameters.

**Identifiability**: K_ex identifiable if log D vs log a_L gives slope = ν; acid dependence must be fitted separately.

**Applicability domain**: Dilute organic phase (loading < 10%), no aggregation, single extractant.

**Falsifiable prediction**:
- All metals must respond identically to changes in acid concentration (after correcting for K_ex).
- The order of D_i across metals must be invariant to acid concentration.
- A plot of log D_i vs log a_L for different acids must collapse onto a single line per metal.

---

### 2.2 Model M2: Two State Variables (Free Extractant + Proton Activity)

**State variables**:
- z₁ = a_L (free extractant activity)
- z₂ = a_H = hydrogen ion activity in aqueous phase (proxy for acidity)

**Definition**: a_H = γ_H · [H⁺]/C⁰

**Assumptions** (in addition to M1):
1. Protonation is fast and follows known equilibrium: L + H⁺ ⇌ HL⁺, K_a known or fitted.
2. Metal extraction depends on a_L only (no direct H⁺-metal interaction in organic phase).

**State equations**:

```
a_L = C_L - [HL⁺] - Σ_i 3[ML₃]    (mass balance)
K_a = (a_L · a_H) / a_{HL⁺}
D_i = K_ex · a_L³ · (activity corrections)
```

**Mediation**: Acid affects D_i only through a_L (via protonation of extractant).

**Conservation**: C_L = [L] + [HL⁺] + Σ_i 3[ML₃]; electroneutrality in aqueous phase.

**Rank bound**: rank(J) ≤ 2

**Parameters per metal**: log K_ex (1 parameter)
**Additional parameters**: pK_a for extractant (1 global parameter)

**Total parameters**: n + 1.

**Identifiability**: K_ex from slope of log D vs log a_L; pK_a from acid dependence of free extractant.

**Applicability domain**: Moderate acid range where protonation is dominant acid effect; no metal hydrolysis effects.

**Falsifiable predictions**:
- Metal selectivity order must be invariant to acid concentration (still mediated by a_L only).
- D_i vs a_H at constant total extractant must be monotonic (no non-monotonic acid effects).
- The "acid response function" f(a_H) = ∂ln D_i/∂ln a_H must be identical for all metals (up to scaling by K_ex).

**Critical test (CORRECTED 2026-12-08)**: The original statement here was **wrong**.
It claimed "crossover falsifies M2". In fact **M1 also predicts crossover**, because
`ln D_i = ln K_i + ν_i ln l` is a straight line in `ln l`, so
`Δ = ln(K1/K2) + (ν1−ν2)·ln l` has a unique root
`l* = exp[−ln(K1/K2)/(ν1−ν2)]`.

**The correct discriminator is whether `l*` can be MOVED, not whether crossover exists:**

| Model | `l*` | Movable by acid? |
|---|---|---|
| **M1** | `exp[−ln(K1/K2)/(ν1−ν2)]` | **NO** — a fixed number |
| **M2** | `exp{−[ln(K1/K2) + (m1−m2)ln(h/h0)]/(ν1−ν2)}` | **YES** — shifts with `h` |

**Equivalent, cleaner, experimentally accessible form — the RATIO TEST:**

```
R_i = (∂lnD_i/∂lnL_T) / (∂lnD_i/∂lnH_T)
```

| Model | `R_i` | Measurable meaning |
|---|---|---|
| **M1 (rank 1)** | `A/B` | **independent of i** — all metals share one R |
| **M2 (rank 2)** | `ν_i A/(ν_i B + m_i)` | **varies with i** |

Verified numerically (`scripts/u054/u054_ratio_test.py`):
M1 gives `R₁ = R₂ = −1.07675288` (relative difference **6.1e−11**);
M2 gives `R₁ = −1.2270`, `R₂ = −0.9906` (relative difference **1.9e−1**).

**Why the ratio test matters**: it requires only **two perturbation directions**
(ligand and acid), **not** a Type ① metal-feed perturbation. This is why U057's
blanket `NOT_TESTABLE` is too strong — see `U054_CROSSOVER_RESOLUTION.md` §5.

**Caveat**: in the baseline regime used here (`L_T = 0.1 M`, `K₁/K₂ = e^0.8`,
`ν₁−ν₂ = 0.6`), `l* = 0.264 M > L_T`, so **neither** model actually crosses over
inside the physical window. The `l*`-mobility criterion therefore cannot be
tested by "find the crossover point"; only the ratio test is usable there.

---

### 2.3 Model M3: Three State Variables (+ Organic-Phase Metal Loading)

**State variables**:
- z₁ = a_L (free extractant activity)
- z₂ = a_H (aqueous proton activity)
- z₃ = θ = organic-phase metal loading (moles metal per mole extractant, or fraction of sites occupied)

**Definition**: θ = Σ_i [ML₃] / (3 C_L)

**Assumptions** (in addition to M2):
1. Metal loading affects activity coefficients through non-ideal solution behavior.
2. Site competition between metals follows known isotherm (Langmuir or competitive Langmuir).
3. Aggregation of loaded extractant is captured by θ-dependent activity coefficient.

**State equations**:

```
a_L = f(C_L, [HL⁺], θ)
θ = Σ_i [ML₃] / (3 C_L)
D_i = K_ex · a_L³ · γ_i(θ) · (aqueous activity)
```

**Conservation**: C_L = [L] + [HL⁺] + Σ_i 3[ML₃]; mass action for each metal.

**Mediation**: Loading affects D_i through γ_i(θ) and through reducing available a_L.

**Rank bound**: rank(J) ≤ 3

**Parameters per metal**: log K_ex, loading-activity model parameters (e.g., Langmuir constant K_i, interaction parameter α_ij) → **3-4 parameters/metal**
**Global parameters**: pK_a, aggregation parameters.

**Total parameters**: Approximately 3n to 4n.

**Identifiability**: Requires data spanning wide loading range; K_ex from dilute limit, loading parameters from high-loading data.

**Applicability domain**: High-loading conditions, competitive extraction, non-ideal organic phase.

**Falsifiable predictions**:
- At constant a_L and a_H, increasing θ must change D_i **monotonically** (if activity coefficients increase with loading, D decreases; if aggregation enhances extraction, D increases).
- Metal-metal competition must obey **competitive isotherm**: the sum of fractional site occupancies ≤ 1 (for Langmuir).
- The response of metal i to its own loading must differ from its response to metal j's loading (unless K_i = K_j).
- **Key test**: If two metals with identical K_ex but different loading responses show **crossover** in D vs total loading, M3 is supported; if no crossover, M3 is falsified for those metals.

---

## 3. Rank Bound Violations: Strict Conditions

### 3.1 Theoretical Classification

| Mechanism | Direct Term? | Rank Effect | Physical Example |
|-----------|-------------|-------------|------------------|
| **Complete mediation** | No | rank(J) ≤ q | Ideal dilute solution |
| **Non-ideal activity** | Yes | Can exceed q | High ionic strength aqueous phase |
| **Metal-metal complexation** | Yes | Can exceed q | Polynuclear hydroxo bridges |
| **Site saturation** | Potentially | If local env. changes independently | Viscous loaded phase |
| **Phase-ratio change** | Yes | Adds n independent directions | Volume contraction/expansion |
| **Kinetic trapping** | Yes | History-dependent | Metastable third phase |

### 3.2 Necessary and Sufficient Conditions

**Theorem**: The rank bound rank(J) ≤ q holds **if and only if** the following condition is satisfied:

```
∀ i ∈ {1,...,n}, ∀ j ∈ {1,...,n}:
   The functional dependence of D_i on ε_j factors through z:
       D_i(ε) = D_i(z(ε))
```

Equivalently, the **direct response matrix** D (n × n) with D_{ij} = (∂ln D_i/∂ε_j)_direct must be zero.

**Proof sketch**: If D = 0, then J = A·B and rank(J) ≤ rank(B) ≤ q. Conversely, if D ≠ 0, then for any decomposition J = A·B, the direct term cannot be absorbed into B unless B has more than q rows, contradicting the state-vector assumption. ∎

### 3.3 Practical Indicators of Rank Violation

1. **Metal-metal cross-sensitivity**: ∂ln D_i/∂ε_j ≠ 0 when i and j are different metals and the perturbation is in metal i's feed.
2. **Non-collapsible data**: Plotting log D_i vs log a_L for different metals does not yield a family of parallel lines.
3. **Acid-induced crossover**: Metal selectivity order changes with acid concentration.
4. **Loading-induced inversion**: At high loading, the normal order of D_i is reversed.

---

## 4. Determining Minimum Independent State Variables

### 4.1 Redundancy Test

Two candidate variables z_a and z_b are **redundant** if there exists a function f such that:

```
z_b = f(z_a)
```

**Experimental test**: If varying ε₁ changes z_a but not z_b, while varying ε₂ changes z_b but not z_a, and both produce identical responses in all D_i, then z_a and z_b are functionally dependent.

### 4.2 Independence Test

Two variables are **independent** if there exists an experiment where they respond in **opposite directions**:

```
∃ ε:  (∂z_a/∂ε) · (∂z_b/∂ε) < 0
```

**Rank test**: Compute the Jacobian matrix Z (q × n) where Z_{aj} = ∂z_a/∂ε_j. If rank(Z) < q, some variables are redundant.

### 4.3 Minimal Set for Lanthanide Extraction

| Candidate Variable | Redundant? | Reason |
|--------------------|-----------|--------|
| Free extractant a_L | **Independent** | Directly controls complexation |
| Proton activity a_H | **Independent** | Affects extractant protonation, not metal loading directly |
| Organic loading θ | **Independent** | Changes activity coefficients and site availability |
| Total extractant C_L | Redundant | C_L = f(a_L, a_H, θ) via mass balance |
| Aqueous metal C_M | Redundant | C_M = f(a_L, D_i) via extraction equilibrium |
| Diluent composition | Potentially independent | Changes activity coefficients via solvation |

**Minimal q = 3** for the general case: {a_L, a_H, θ}.

---

## 5. Identifying Effective State Dimension from Data

### 5.1 The Inverse Problem

Given n response measurements (log D_i for i = 1..n metals) under m perturbations (ε_j for j = 1..m), construct the empirical response matrix **Ĵ** (n × m).

**Theorem**: If the true system has q state variables, then:

```
rank(Ĵ) ≤ q
```

provided:
1. The perturbations span the full space of experimental variations.
2. Measurements are noise-free.
3. The system is at steady state.

### 5.2 Practical Algorithm

1. **Design perturbations** to span at least q+1 independent directions (e.g., vary acid concentration, extractant concentration, metal loading, diluent composition).
2. **Measure D_i** for all metals under each condition.
3. **Compute Ĵ** via finite differences or regression.
4. **Estimate rank** via singular value decomposition (SVD):
   - Compute singular values σ₁ ≥ σ₂ ≥ ... ≥ σ_n
   - The effective rank r is the number of σ_i above noise threshold (e.g., σ_i > 0.1 · σ₁).
5. **Minimum q**: q_min = r.

### 5.3 Caveats

- **Underdetermination**: If m < q+1, rank(Ĵ) ≤ m < q, and the true q cannot be identified.
- **Noise**: Measurement noise inflates apparent rank; use thresholding or cross-validation.
- **Nonlinearity**: J is local (tangent linear); rank may change with operating point.

---

## 6. Model Comparison

### 6.1 Summary Table

| Property | M1 | M2 | M3 |
|----------|----|----|-----|
| State variables | a_L | a_L, a_H | a_L, a_H, θ |
| Rank bound | 1 | 2 | 3 |
| Parameters/metal | 2 | 1 | 3-4 |
| Global parameters | 0 | 1 (pK_a) | 2-3 |
| Total params (n=14) | 28 | 15 | 42-56 |
| Falsifiable prediction | All metals same acid response | No acid crossover | Loading-dependent crossover |
| Applicability | Dilute, single extractant | Moderate acid | High loading, competitive |

### 6.2 Model Selection Criterion

**Parsimony principle**: Choose the smallest q that satisfies:

```
rank(J_data) ≤ q
```

AND

```
M_q can predict phenomena that M_{q-1} cannot.
```

### 6.3 The Critical Test: Does Adding a State Variable Increase Predictive Power?

**Criterion**: M_{q+1} is **justified** if and only if there exists a measurable prediction P such that:

```
P(M_q) ≠ P(M_{q+1})
```

and the data support M_{q+1} against M_q.

**Operationalization**:
1. Fit M1 and M2 to a training set (e.g., data at fixed loading).
2. Predict a held-out set where acid concentration varies.
3. If M1 and M2 give **identical predictions** (within error), M2 adds no predictive power.
4. If M2 predicts **a movable `l*`** (or equivalently a metal-dependent `R_i`) that M1 cannot, M2 is justified. **Note: "predicts crossover" is NOT such a criterion** — M1 predicts crossover too (see §2.2 corrected test).

**Mathematical condition**:

M2 adds independent predictive power **iff**:

```
∃ ε:  ∂ln D_i/∂ε ∝ ∂a_L/∂ε   (M1 captures it)
      ∂ln D_i/∂ε ≠ f(∂a_L/∂ε)   (M2 needed)
```

This occurs when metal i has a **direct sensitivity to ε** that is not proportional to its sensitivity to a_L.

---

## 7. Conclusions

1. **Rank bound is proven** under complete mediation; violations require direct input effects.
2. **M1 (q=1)** is mathematically simplest but likely insufficient for real systems where acid concentration changes metal selectivity.
3. **M2 (q=2)** adds proton activity as independent state variable; it is falsifiable via acid-crossover tests.
4. **M3 (q=3)** adds organic loading; necessary only at high loading or in competitive extraction.
5. **The decisive question** is whether M2 can predict phenomena M1 cannot—specifically, acid-induced changes in relative metal extraction efficiency.

---

## 8. Evidence Levels

| Claim | Evidence Level |
|-------|----------------|
| rank(J) ≤ q under complete mediation | **PROVEN** (matrix algebra) |
| Direct terms violate rank bound | **DERIVED** (assumes specific physical mechanisms) |
| M1 insufficient for real data | **EXPLORATORY** (requires empirical test) |
| M2 predicts acid crossover | **DERIVED** (if pK_a differences exist) |
| M3 needed for high loading | **EXPLORATORY** (depends on magnitude of loading effects) |
| Minimum q for lanthanide extraction | **NOT_TESTABLE** (requires rank estimation from data) |
