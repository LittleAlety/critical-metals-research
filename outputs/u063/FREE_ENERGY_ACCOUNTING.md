# Free Energy Accounting

## 1. Accounting Rule (U055 Rule 6)

**Choose ONE accounting method, not both.**

Method A: `G = G° + G_ideal + G_ex` (activity coefficients in G_ex)
Method B: `G = G° + G_ideal` (activity coefficients absorbed into equilibrium constants)

**Forbidden**: `G = G° + G_ideal + G_ex + (additional activity corrections)`

This is the **double-counting prohibition** from U3.1 M09.

---

## 2. DGA Family Accounting

### 2.1 Species

| Species | Phase | Charge | Standard State |
|---------|-------|--------|----------------|
| M³⁺(aq) | aqueous | +3 | 1 mol/kg |
| L(org) | organic | 0 | pure liquid |
| HL(org) | organic | +1 | 1 mol/kg in organic |
| ML₃·3NO₃(org) | organic | 0 | 1 mol/kg in organic |
| NO₃⁻(aq) | aqueous | -1 | 1 mol/kg (reservoir) |
| H⁺(aq) | aqueous | +1 | 1 mol/kg (reservoir) |

### 2.2 Reactions

**Extraction**:
```
M³⁺ + 3 L(org) + 3 NO₃⁻ ⇌ ML₃·3NO₃(org)
```

**Protonation**:
```
H⁺ + L(org) ⇌ HL(org)
```

### 2.3 Free Energy Expression

```
G_DGA = Σ n_s μ°_s + RT Σ n_s ln a_s + G_reservoir
```

where:
- `G_reservoir = -μ_H·n_H - μ_NO3·n_NO3` (fixed chemical potential)
- `a_s = γ_s · c_s / c°` (activity)

### 2.4 Nitrate Accounting

**Each ML₃ complex removes 3 NO₃⁻ from aqueous phase.**

In `G_reservoir`:
```
G_res -= 3 · RT · ln(a_NO3) · n_ML3
```

**Why this is correct**:
- NO₃⁻ is a reservoir species (fixed activity)
- Its chemical potential is subtracted from G
- The term is linear in `n_ML3` (3 NO₃⁻ per complex)

**Common error**: Adding `-RT ln[NO3]` to equilibrium constant AND to G_reservoir.
**Correct**: Either method, not both.

---

## 3. D2EHPA Family Accounting

### 3.1 Species

| Species | Phase | Charge | Standard State |
|---------|-------|--------|----------------|
| M³⁺(aq) | aqueous | +3 | 1 mol/kg |
| HL(org) | organic | 0 | pure liquid (monomer) |
| H₂L₂(org) | organic | 0 | pure liquid (dimer) |
| ML₃(org) | organic | 0 | 1 mol/kg in organic |
| H⁺(aq) | aqueous | +1 | 1 mol/kg (reservoir) |

### 3.2 Reactions

**Extraction (monomer basis)**:
```
M³⁺ + 3 HL(org) ⇌ ML₃(org) + 3 H⁺(aq)
```

**Dimerization**:
```
2 HL(org) ⇌ H₂L₂(org)
```

### 3.3 Free Energy Expression

```
G_D2EHPA = Σ n_s μ°_s + RT Σ n_s ln a_s + G_reservoir
```

where:
- `G_reservoir = -μ_H·n_H` (fixed H⁺ chemical potential)
- No nitrate term (no co-extraction)

### 3.4 Dimerization Accounting

**Dimerization constant**:
```
K_d = a_H2L2 / (a_HL)²
```

**Effect on extraction**: At high extractant concentration, effective ν decreases:
```
ν_eff = 3 / (1 + K_d·[HL])
```

**Accounting choice**: Include dimer explicitly in species list, OR absorb into effective K.
**Rule**: If dimerization is significant (>10%), include explicitly.

---

## 4. Ideal Dilute Limit

### 4.1 DGA

When `γ = 1` and `a_NO3 = 1`:
```
G_DGA ≈ Σ n_s μ°_s + RT Σ n_s ln c_s
```

**Equilibrium**:
```
D = K_DGA · l³ · a_NO3³ / a_H³
```

### 4.2 D2EHPA

When `γ = 1` and no dimerization:
```
G_D2EHPA ≈ Σ n_s μ°_s + RT Σ n_s ln c_s
```

**Equilibrium**:
```
D = K_D2EHPA · (a_HL)³ / a_H³
```

### 4.3 CPFE Degeneration

At fixed `C_M` and `L_T`, with `a_H` fixed (strong acid):

**DGA**:
```
D = K_DGA · l³ · a_NO3³
```

where `l` is determined by mass balance.

**D2EHPA**:
```
D = K_D2EHPA · (a_HL)³ / a_H³
```

where `a_HL` is determined by mass balance including dimerization.

---

## 5. Non-Ideal Terms (Minimum Testable)

### 5.1 Aqueous Phase Non-Ideality

**Activity coefficient model**:
```
ln γ_i = -A·z_i²·√I / (1 + B·a_i·√I)
```

**Effect on rank**: `γ_i` depends on `I = 1/2 Σ c_j z_j²` ⇒ direct concentration dependence ⇒ rank can exceed q.

**Gibbs-Duhem check**:
```
Σ_i c_i d ln γ_i = 0
```

### 5.2 Organic Phase Non-Ideality

**DGA** (dilute):
```
ln γ_L ≈ 0
ln γ_ML3 ≈ 0
```

**D2EHPA** (non-dilute):
```
ln γ_HL = B·C_HL + C·C_HL²
```

**Gibbs-Duhem check**:
```
x_L d ln γ_L + x_HL d ln γ_HL + x_ML3 d ln γ_ML3 = 0
```

---

## 6. Conservation Laws

### 6.1 DGA Family

| Conservation | Equation |
|-------------|----------|
| Metal | `m_aq + m_org = C_M` |
| Ligand | `l + n·m_org + h·HL = L_T` |
| Proton | `h + HL = H_T` |
| Nitrate | `NO3_aq + 3·m_org = NO3_T` |
| Charge | `3·m_aq + h_aq - NO3_aq = 0` |

**Degrees of freedom**: 5 unknowns - 4 constraints = **1** (M1) or **2** (M2 with a_H fixed).

### 6.2 D2EHPA Family

| Conservation | Equation |
|-------------|----------|
| Metal | `m_aq + m_org = C_M` |
| Ligand | `l + n·m_org + 2·[H2L2] + h·HL = L_T` |
| Proton | `h + 3·m_org + [H2L2] = H_T` |
| Charge | `3·m_aq - h_aq = 0` |

**Degrees of freedom**: 4 unknowns - 3 constraints = **1** (M1) or **2** (M2 with a_H fixed).

---

## 7. Rank Accounting

### 7.1 DGA Family

| Model | State Variables | Rank Bound | Source of Rank |
|-------|----------------|------------|----------------|
| M1 | a_L | 1 | Single mediator |
| M2 | a_L, a_H | 2 | Protonation adds independent channel |
| M3 | a_L, a_H, θ | 3 | Loading-dependent γ_org |

### 7.2 D2EHPA Family

| Model | State Variables | Rank Bound | Source of Rank |
|-------|----------------|------------|----------------|
| M1 | a_HL | 1 | Single mediator (dimer absorbed into K) |
| M2 | a_HL, a_H | 2 | Proton release adds independent channel |
| M3 | a_HL, a_H, θ | 3 | Loading-dependent γ_org |

**Note**: D2EHPA has an additional internal degree of freedom (dimerization).
If dimerization is treated explicitly, the effective state count increases by 1,
but this is absorbed into the definition of `a_HL` if using monomer equilibrium constant.

---

## 8. Cross-Family Comparison

| Feature | DGA | D2EHPA |
|---------|-----|--------|
| Ligand charge | 0 | -1 (acidic) |
| Proton role | Protonates free ligand | Released upon extraction |
| Nitrate co-extraction | Yes (3 NO₃⁻ per metal) | No |
| Dimerization | No | Yes (H₂L₂) |
| Standard state | Pure liquid | Pure liquid |
| Activity basis | Mole fraction or molarity | Molarity (dilute) |
| Rank bound (M1) | 1 | 1 |
| Rank bound (M2) | 2 | 2 |
| Rank bound (M3) | 3 | 3 |

**Conclusion**: Both families share the same rank bounds and model structure,
but have **different species, different reactions, and different non-ideality corrections**.

**Forbidden**: Forcing DGA parameters onto D2EHPA or vice versa.
