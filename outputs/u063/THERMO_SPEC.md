# Unified Thermodynamic Potential Specification

## 1. Governing Principle

**Single Gibbs potential, two families, different species sets.**

The total differential Gibbs energy for a multiphase extraction system is:

```
dG = -S dT + V dP + Σ_s μ_s dn_s
```

where `S` is entropy, `V` is total volume, `T` is temperature, `P` is pressure,
and `μ_s` is the chemical potential of species `s`.

**Key requirement**: All species (DGA family and D2EHPA family) must be defined
with consistent standard states and activity bases.

---

## 2. Thermodynamic Potential Definitions

### 2.1 Closed System (Fixed Total Mass)

For a **closed system** (no material exchange with environment), the natural variables are `(S, V, n_1, ..., n_N)`.

The Gibbs potential is:

```
G = Σ_s n_s μ°_s + RT Σ_s n_s ln a_s
```

**Constraint**: All `n_s` are fixed; equilibrium minimizes `G` subject to element conservation.

### 2.2 Fixed Chemical Potential Reservoir System

For a **fixed chemical potential reservoir** (e.g., fixed [H⁺], fixed [NO₃⁻]), the natural variables change.

**Legendre transform** from `(S, V, n_1, ..., n_N)` to `(S, V, μ_1, ..., n_2, ..., n_N)`:

```
G_res = G - Σ_{k∈reservoir} μ_k n_k
```

**For fixed [H⁺]**:
```
G_res = G - μ_H n_H
```

**For fixed [NO₃⁻]**:
```
G_res = G - μ_NO3 n_NO3
```

**Key point**: The reservoir species are removed from the minimization; their chemical potentials are fixed externally.

---

## 3. Free Energy Accounting

### 3.1 Decomposition

```
G = G° + G_ideal + G_ex + G_reservoir
```

where:

| Term | Expression | Physical Meaning |
|------|------------|------------------|
| `G°` | `Σ_s n_s μ°_s` | Standard chemical potentials (includes -RT log K) |
| `G_ideal` | `RT Σ_s n_s ln a_s` | Ideal mixing entropy |
| `G_ex` | `RT Σ_s n_s ln γ_s` | Excess Gibbs energy (non-ideality) |
| `G_reservoir` | `-Σ_k μ_k n_k` | Reservoir correction |

**Rule**: Choose ONE accounting method, not both. If `G_ex` is used, do not add separate activity corrections to equilibrium constants.

### 3.2 Activity Coefficients

For DGA (neutral ligand, non-polar diluent):
```
ln γ_L ≈ 0 (ideal dilute solution)
ln γ_ML3 ≈ 0 (dilute loading)
```

For D2EHPA (acidic ligand, dimerization):
```
ln γ_HL ≈ B·C_HL (virial expansion)
ln γ_H2L2 ≈ 2·ln γ_HL (dimer)
```

**Gibbs-Duhem check**:
```
Σ_s x_s d ln γ_s = 0
```

### 3.3 Nitrate Reservoir Treatment

**Critical distinction**:
- **Closed system**: NO₃⁻ is conserved; appears in element balance.
- **Fixed μ reservoir**: NO₃⁻ activity fixed; must subtract `μ_NO3 n_NO3` from `G`.

**U055 correction applied**: Each ML₃ complex removes 3 NO₃⁻ from aqueous phase.
In `G_res`, this appears as:

```
G_res -= 3·RT·ln(a_NO3)·(n_ML3)
```

**Standard state**: a_NO3 = 1 (molarity basis) or activity = γ_NO3·m_NO3/m°.

---

## 4. DGA vs D2EHPA: Key Thermodynamic Differences

### 4.1 DGA Family

| Feature | DGA |
|---------|-----|
| Ligand type | Neutral (no proton release) |
| Acid dependence | Protonation of free ligand: HL formation |
| Nitrate role | Co-extracted with metal complex |
| Dimerization | No (monomeric in organic phase) |
| Stoichiometry | ν = 3 for trivalent lanthanides |
| Rank bound | q=1 (M1) or q=2 (M2 with a_H) |

### 4.2 D2EHPA Family

| Feature | D2EHPA |
|---------|--------|
| Ligand type | Acidic (proton release) |
| Acid dependence | Proton release upon extraction |
| Nitrate role | No co-extraction (anion exchange not required) |
| Dimerization | Yes (H₂L₂ dominant at >0.01 M) |
| Stoichiometry | ν = 3 (monomer basis) or ν = 1.5 (dimer basis) |
| Rank bound | q=1 (M1) or q=2 (M2 with a_H) |

**Critical difference**: DGA extracts via **neutral ligand + nitrate co-extraction**,
while D2EHPA extracts via **cation exchange** (metal replaces proton).

---

## 5. CPFE Degeneration

### 5.1 Fixed Inventory Limit

When total metal `C_M` and total ligand `L_T` are fixed:

```
C_M = m_aq + m_org
L_T = l + n·m_org + h·HL
```

**Degeneration to M1**: If `h` is negligible (low acid) and `γ = 1`:

```
G ≈ n_ML3·μ°_ML3 + m_M3·μ°_M3 + l·μ°_L + RT[n_ML3·ln([ML3]) + m_M3·ln([M3]) + l·ln(l)]
```

**Equilibrium condition**: `∂G/∂m_aq = 0` ⇒ `D = K·l³`

**Rank**: J = ν ⊗ (∂ln l/∂ε)ᵀ ⇒ rank(J) = 1.

### 5.2 Fixed Chemical Potential Limit

When `a_H` is fixed (strong acid reservoir):

```
G_res = G - μ_H·n_H
```

**Effect**: `a_H` drops out of minimization; only `l` remains as state variable.

**Rank**: Still 1 (M1), but `l` now depends on `a_H` through protonation equilibrium.

### 5.3 Non-Ideal Limit

When `γ ≠ 1` and depends on composition:

```
G_ex = RT Σ_s n_s ln γ_s
```

**Gibbs-Duhem constraint**:
```
Σ_s x_s d ln γ_s = 0
```

**Effect on rank**: If `γ` depends on `n_ML3` (loading), then `∂ln D/∂ε` gains direct term ⇒ rank can exceed q.

---

## 6. Consistency Tests

| Test ID | Test | Pass Criterion | Status |
|---------|------|----------------|--------|
| CT1 | Element balance | Σ_s a_s·n_s = constant | PROVEN |
| CT2 | Charge balance | Σ_s z_s·n_s = 0 | PROVEN |
| CT3 | Gibbs-Duhem | Σ_s x_s d ln γ_s = 0 | DERIVED |
| CT4 | Reservoir subtraction | ∂G_res/∂n_k = 0 for reservoir species | PROVEN |
| CT5 | Rank bound (M1) | rank(J) ≤ 1 | PROVEN |
| CT6 | Rank bound (M2) | rank(J) ≤ 2 | DERIVED |
| CT7 | Nitrate co-extraction | 3 NO₃⁻ per ML₃ | EXPERIMENTAL |
| CT8 | Dimerization equilibrium | K_d consistent across diluents | EXPLORATORY |

---

## 7. Unique Version Registry (M11 Correction)

### 7.1 Equation Registry

| Version | Equation | Status | Conflict |
|---------|----------|--------|----------|
| U054_M1_v1 | ν fixed = 3 | SUPERSEDED | Conflicts with U054_M1_v2 (ν variable) |
| U054_M1_v2 | ν ∈ [1,3] | CURRENT | Resolves M11 conflict |
| U054_M2_v1 | Acid response indirect via a_L | SUPERSEDED | Conflicts with U054_M2_v2 |
| U054_M2_v2 | Acid response direct via a_H | CURRENT | Resolves M11 conflict |

### 7.2 Species Registry

| Species ID | Formula | Charge | Family | Status |
|------------|---------|--------|--------|--------|
| M_Ln3_aq | M³⁺ | +3 | Both | STABLE |
| DGA_L_free | C_nH_mN2O3 | 0 | DGA | STABLE |
| DGA_ML3 | M(NO3)3·L3 | 0 | DGA | STABLE |
| D2EH_HL | (C8H17O)2PO2H | 0 | D2EHPA | STABLE |
| D2EH_H2L2 | 2(C8H17O)2PO2H | 0 | D2EHPA | STABLE |

### 7.3 Parameter Registry

| Parameter | Symbol | Value | Source | Status |
|-----------|--------|-------|--------|--------|
| DGA extraction logK | logK_DGA | Literature range | Stene 2021 | TO_BE_ESTIMATED |
| D2EHPA extraction logK | logK_D2EHPA | Literature range | Danesi 1980 | TO_BE_ESTIMATED |
| DGA protonation pKa | pKa_DGA | ~3.5-4.5 | ASSUMPTION | DERIVED |
| D2EHPA dimerization logK | logK_dimer | ~3-4 | Sekine 1967 | EXPERIMENTAL |
| Nitrate activity | a_NO3 | 1.0 (fixed) | U055 | ASSUMPTION |

---

## 8. Conclusion

The unified thermodynamic potential is:

```
G = G° + G_ideal + G_ex + G_reservoir
```

with:
- **DGA**: Neutral ligand, nitrate co-extraction, no proton release
- **D2EHPA**: Acidic ligand, cation exchange, proton release, dimerization
- **Reservoirs**: Fixed `a_H` and `a_NO3` handled via Legendre transform
- **Non-ideality**: Enter via `G_ex` with Gibbs-Duhem constraint
- **Rank**: M1 ⇒ q=1, M2 ⇒ q=2, M3 ⇒ q=3 (PROVEN under complete mediation)

**The two families share the same Gibbs framework but have different species and reactions.**
**Do not force common parameters or common stoichiometric coefficients.**
