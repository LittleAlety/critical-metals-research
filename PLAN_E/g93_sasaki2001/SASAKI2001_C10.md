# Sasaki 2001 的 C10 数据点（H04 缺口的部分闭合）

**生成**：`scripts/pe_g94_sasaki2001_extract.py`

**原文**：Sasaki et al. 2001, *Solv. Extr. Ion Exch.* 19(1), 91–103，`10.1081/SEI-100001376`（DGA 开山之作；scihub 取得）

## 一、图注（权威）

> 「The log D values obtained using the following conditions: **1 M HNO₃ and 0.1 M diglycolamide, O(-CH₂-CO-N(-CₙH₂ₙ₊₁)₂)₂ (n = 3, 4, 5, 6, 8, 10)** in chloroform (a), toluene (b), n-hexane (c), and **n-dodecane (d)**. ●: Eu(III), ▲: Am(III). The diglycolamides … of n = 3, 4, 5, 6, 8, and 10 correspond to TPOPDA, TBOPDA, TAOPDA, THOPDA, TOOPDA, and TDOPDA」

**★ n=6（THOPDA）= 本项目 THDGA；n=8（TOOPDA）= 本项目 TODGA；**n=10（TDOPDA）= C10 ⇒ 正是本项目 H04 缺的点**

## 二、panel (d) n-dodecane 的读数（L1，目视 ±0.05 log）

| n（碳）| logD_Eu | logD_Am | 备注 |
|---|---|---|---|
| 5 | 2.00 | 2.60 | Am 点被图框上缘截断 ⇒ 下界 ≥2.6 |
| 6 | 1.55 | 2.60 | Am 点被图框上缘截断 ⇒ 下界 ≥2.6 |
| 8 | 1.50 | 2.60 | Am 点被图框上缘截断 ⇒ 下界 ≥2.6 |
| 10 | 1.08 | 2.20 | — |

（n=3/4 在 n-dodecane 中无数据点：溶解度限制）

## 三、Eu 的链长差分

- C5 → C6：2.00 → 1.55（**Δ = -0.45 log**）
- C6 → C8：1.55 → 1.50（**Δ = -0.05 log**）
- C8 → C10：1.50 → 1.08（**Δ = -0.42 log**）

**⇒ C6 → C8 几乎持平（−0.05 log）＝「平坦段」；C8 → C10 明显下降（−0.42 log）＝「下降段」**
**⇒ 同一条件内链长依赖不是单调的：存在 C6–C8 平坦区 —— 与 Mowafy 的「C8→C12 less sensitive」一致**
## 四、稀释剂依赖（Eu 对照）

| n | toluene | n-dodecane | Δ |
|---|---|---|---|
| 5 | -0.30 | 2.00 | +2.30 |
| 6 | -0.50 | 1.55 | +2.05 |
| 8 | -0.55 | 1.50 | +2.05 |
| 10 | -0.75 | 1.08 | +1.83 |

**⇒ 链长效应本身依赖稀释剂**：toluene 中单调下降（n=4→10 无平坦段）；
**n-dodecane 中 C6–C8 平坦然后下降**
⇒ **★ 又一条件依赖实例；H04 的「最优区间」必须在特定稀释剂内陈述（DEC-921）**
## 五、命名冲突记录（DEC-1068）

| 来源 | 表述 | 碳数 |
|---|---|---|
| **Figure 1 图注**（权威）| n = 3,4,5,6,8,10 ↔ TPOPDA/TBOPDA/TAOPDA/THOPDA/TOOPDA/**TDOPDA** | **n=10 = C10（癸基）** |
| **摘要** | 「N,N,N′,N′-**tetradecyl**-…(TDOPDA)」 | 字面可误读为 C14 |

**⇒ 以图注为准：TDOPDA = 四个癸基（C10）**；
**⇒ 本项目另有真正的 C12（Mowafy 的 TDDGA = dodecyl）⇒ 两文缩写相近但碳数不同（C10 vs C12）⇒ 引用时必须写碳数**
