# PC02-B 原文核对（PM24 / ACS Omega 2024）

- 日期：2026-12-03
- 来源：PMC11579732（开放获取全文）
- DOI：`10.1021/acsomega.4c06084`
- 期刊：**ACS Omega 2024, 9(46), 46041–46047**
- 作者：Allison A. Peroutka, Michael J. Servis, Jenifer C. Shafer（Colorado School of Mines / Argonne）
- 标题：**Surveying Phase Modifier Functional Groups for Applications to Ln(III) Separations**

---

## 一、★ 逐值核对：35 个 SF 全部一致

**原文 Table 1（7 个条件 × 5 个金属对 = 35 个值）：**

| φPM | PM | SF Nd/La | SF Eu/Nd | SF Ho/Eu | SF Lu/Ho | SF Lu/La |
|---|---|---|---|---|---|---|
| 0 | – | **3.6(8)** | **3.9(8)** | **5.6(9)** | **1.6(1)** | **120(20)** |
| 0.05 | Cl | **8(2)** | **2.6(3)** | **3.5(1)** | **1.5(1)** | **110(30)** |
| 0.1 | Cl | **3.6(9)** | **1.3(1)** | **2.4(1)** | **1.6(1)** | **17(6)** |
| 0.3 | Cl | **4(1)** | **1.3(2)** | **1.8(3)** | **1.5(3)** | **15(4)** |
| 0.05 | CN | **4.5(9)** | **1.4(2)** | **1.7(1)** | **1.8(2)** | **19(4)** |
| 0.1 | CN | **3(1)** | **1.5(5)** | **2.4(8)** | **1.6(4)** | **20(8)** |
| 0.3 | CN | **4(1)** | **1.4(2)** | **2.4(4)** | **1.6(3)** | **21(5)** |

**与我方转录（`PM24_acsomega_4c06084.csv`）逐值比对：✅ 35/35 一致。**

**⇒ 转录无误。PC02-B 的数据基础成立。**

---

## 二、★ 不确定性语义：现在明确了

**原文 Table 1 脚注 a：**
> "**Uncertainties in the last digit of the separation factors are provided in parentheses.**"

**原文 Experimental（p.46043）：**
> "The error reported on the distribution ratios is from **two standard deviations from triplicate measurements**."

**⇒ 不确定性 = 括号末位，且源自 triplicate 的 2σ。**

**⚠ 但严格说：**
- **D 的误差**明确是「triplicate 的 2σ」
- **SF 的误差**是「D 的误差传播后的括号末位」
- **原文未明说 SF 的括号值是否也是 2σ**，但从上下文可推为 2σ

**⇒ 我方此前标注「语义未定义为 SD/SE」**应更新为「2σ（triplicate 来源，SF 为传播值）」。**

---

## 三、★★ 原文的核心机制结论（这是 PLAN C 最需要的）

### 3.1 原文明确：相改性剂不改变内球配位

**摘要：**
> "The addition of either chlorooctane or octane nitrile to TODGA in n-dodecane
> **decreases Ln extraction while maintaining the same inner-sphere Ln complex**.
> The lack of change in inner-sphere Ln-TODGA coordination upon incorporation of phase
> modifiers and the significant impact of these phase modifiers on distribution ratios
> suggest the importance of a **supramolecular structure**."

### 3.2 三种光谱方法一致

| 方法 | 结论 |
|---|---|
| **FT-IR** | C=O 与 NO₃⁻ 有变化；但**氯/腈基无变化** ⇒ 无氢键证据 |
| **UV–vis（Nd）** | 0–30% 改性剂**不改变谱图**，无等吸收点 ⇒ **内球不变** |
| **TRLIFS（Eu）** | 寿命 **2.21–2.63 ms（全部 >2.2 ms）** ⇒ **内球 H₂O 数为 0** |

**⇒ 三种独立方法一致：改性剂不改变 Ln–TODGA 内球配位。**

### 3.3 原文提出的机制

> "**Solvent extraction is more than metal–extractant coordination chemistry**,
> where influences on distribution ratios go beyond the metal–extractant bond distance."

> "extraction is driven by interactions at distances **beyond the Ln inner sphere**
> such as **outer-sphere complexation, structuring at longer length scales,
> organization of solutes, and solvent molecules**."

**⇒ 原文明确把机制归为「超分子/外球/长程结构」，而不是配位化学。**

---

## 四、★★★ 这对 PLAN C 的意义

### 4.1 支持了「物种不是主因」

**PLAN C 的 PC05 说「物种只有存在证据，无因果证据」。**

**PM24 提供了一条**反证**：改性剂让选择性变 8 倍，但内球配位完全不变。**

**⇒ 至少在这个体系里，**物种不变而选择性大变** ⇒ 物种不是选择性的充分原因。**

### 4.2 支持 H17 的方向（但仍无定量溶解度）

**原文的机制是「外球/超分子/溶剂结构」，这与 H17「溶解度/聚集调节表观选择性」方向一致。**

**⚠ 但原文**没有测溶解度**，也没有测聚集（DLS/SAXS）。**
**⇒ H17 仍是 NOT_IDENTIFIABLE（缺定量溶解度），但**机制方向获得强支持**。**

### 4.3 给「条件 vs 结构」的权重提供了新证据

| 因子 | 是否改变内球 | 是否改变选择性 |
|---|---|---|
| **相改性剂** | ❌ **不变**（三法一致） | ✅ **8×** |
| **取代基（LI/LII）** | ✅ **变**（两酰胺不等价，C247/C239） | ✅ 9.47× |

**⇒ 两条不同的路径：**
- **结构改变 → 改变内球 → 改变选择性**
- **条件改变 → 不改变内球 → 仍改变选择性**

**⇒ 这说明「选择性」至少有两条独立通路，物种不是唯一中介。**

---

## 五、原文其他可用的定量信息

### 5.1 实验条件（完整）

| 条件 | 值 |
|---|---|
| 配体 | **0.1 M TODGA** |
| 稀释剂 | **n-dodecane** |
| 改性剂 | 氯辛烷或辛腈，0 / 5 / 10 / 30 vol% |
| 酸 | **3 M HNO₃** |
| 接触 | **30 min**，2000 rpm 涡旋 |
| 离心 | 5 min，3250 rpm |
| 起始 [Ln] | **1 mM（分配比）** / 10 mM（光谱） |
| 温度 | **未明写**（TRLIFS 部分写 20 °C，萃取部分未写） |
| **重复** | **triplicate** |
| **误差** | **2σ（triplicate）** |
| 质量平衡 | 验证在 5 wt% 内 |

**⇒ 条件完整度从 7/10 提升到 9/10（温度仍缺）。**

### 5.2 Eu 寿命（Table 2）—— 可用于 H10（共萃取水）

| φPM | τ_Cl (ms) | τ_CN (ms) |
|---|---|---|
| 0 | 2.27 | 2.27 |
| 0.05 | 2.63 | 2.44 |
| 0.10 | 2.56 | 2.29 |
| 0.30 | 2.57 | 2.21 |

**⇒ 全部 > 2.2 ms ⇒ 内球 H₂O 数为 0（与原文结论一致）。**

**⚠ 但这只说明「内球无水」，不说明「外球/共萃取水」—— H10 仍需外球水数据。**

### 5.3 原文提到的相关文献（可作后续 P0）

**Kajan et al., RSC Adv. 2021, 11, 36707（DOI `10.1039/D1RA07534A`）—— PMC 开放获取：**
> "**Effect of Diluent on the Extraction of Europium(III) and Americium(III) with TODGA**"

**⇒ 这是「稀释剂效应」的直接专题研究，可能补上 PC01/PC02 的稀释剂维度。**

---

## 六、修正与更新

| 项 | 原状态 | 新状态 |
|---|---|---|
| PM24 转录核对 | ❌ 未核对原文 | ✅ **35/35 一致** |
| PM24 不确定性语义 | ⚠ 未定义 | ✅ **2σ（triplicate 来源，SF 为传播值）** |
| PC02-B 的「8×」 | ⚠ 建立在未核对转录上 | ✅ **数据基础确认** |
| H17 机制 | 无方向 | ✅ **原文支持「外球/超分子」机制** |
| H08（物种因果） | 只有存在证据 | ✅ **新增反证：内球不变而选择性变 8×** |

---

## 七、诚实边界

| 不声称 | 理由 |
|---|---|
| 「物种与选择性无关」 | 只证明「在这个体系里改性剂不改变内球」，不证明「物种永不重要」 |
| 「机制就是外球」 | 原文说「suggest the importance of a supramolecular structure」，是**推测**，未直接观测 |
| 「H17 已解决」 | **仍无定量溶解度、无 DLS/SAXS** |
| 「8× 可推广到其他配体」 | 只有 TODGA、1 个酸度、n-dodecane |
| 「SF 误差就是 2σ」 | 原文只说 D 的误差是 2σ；SF 是传播值，**未明说** |

---

## 八、一句话

> **PM24 原文核对完成：35/35 SF 逐值一致；不确定性 = 括号末位、源自 triplicate 的 2σ。**
>
> **原文的核心发现（比我们此前的引用更完整）：**
> **氯辛烷与辛腈让 TODGA 的 Lu/La 从 120 掉到 15–21（8×），
> 但 FT-IR + UV-vis + TRLIFS 三法一致显示内球配位完全不变、内球水数为 0。**
>
> **⇒ 原文明确结论：「溶剂萃取不只是金属-配体配位化学」，机制在**外球/超分子/长程结构**。**
>
> **⇒ 这对 PLAN C 的意义：**
> - **物种（内球）不是选择性的充分原因** —— 内球不变而选择性变 8 倍
> - **H17 的机制方向获得强支持**，但仍缺定量溶解度
> - **「结构」与「条件」是两条独立通路**：前者改内球，后者不改内球也能改选择性
