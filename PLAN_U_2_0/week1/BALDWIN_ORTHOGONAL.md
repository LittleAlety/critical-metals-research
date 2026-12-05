# Baldwin 2018 正交证据接入（PLAN U 2.0 Week 1）

**生成**：`scripts/pe_g207_baldwin_orthogonal.py`
**来源**：`https://pmc.ncbi.nlm.nih.gov/articles/PMC6026780/`（HTML 正文，176,760 字符）

---

## 一、获取状态（诚实记录）

| 目标 | 结果 |
|---|---|
| PMC 文章页 HTML | **✅ 成功** |
| SI PDF `oc8b00223_si_001.pdf` | **❌ 失败**（PMC PoW 挑战页 / ACS 403 / EuropePMC 403 / OA 接口 404）|

**⇒ 但正文已含足够定量结论。**

## 二、10 项关键事实

| 项目 | 事实 | 与本研究的关系 |
|---|---|---|
| 体系 | 0.25 M TODGA / n-dodecane / ~0.5 M NaNO₃ + 0.001 M HNO₃ | 与 Gergoric（3 M HNO₃、0.01–0.40 M TODGA）**不同体系** |
| 化学计量 | **1:3 metal:TODGA**（prior work + 本文 LOC 验证） | **与 PLAN U 1.0 的 Langmuir n=3 独立一致** |
| 理论饱和 | **0.083 M 金属**（0.25 M TODGA 全部形成三聚物种） | 可据此算出理论 LOC |
| LOC(La) | **0.077 M**（最接近理论饱和 0.083 M） | La 的 LOC/理论 = **0.928** |
| LOC(Pr) | **0.070 M** | Pr 的 LOC/理论 = **0.843** |
| LOC 曲线形状 | **S 形**：轻稀土缓慢下降 → 中轻稀土快速下降 → 中重稀土**趋平** | **与 D 序列的 S 形同构** |
| ★ 关键机制 | **「LOC 的趋平与 D 的趋平发生在序列的同一点」** | **这是浓度饱和与序列饱和共享起源的直接证据** |
| 水共萃取 | **随金属变化**；「closely follow the trend in lanthanide extraction by 0.1 M TODGA」 | 恒定金属浓度 **0.014 M** 下的比较 |
| 外球机理 | DFT：**外球距离从 La 到 Gd 增大，然后在中重稀土保持恒定** | **与 D 和水的趋势高度相关** |
| 第三相 | TODGA 会在达到理论饱和前形成第三相 | **这是 LOC 的存在原因** |

## 三、三个重要性判断

### 3.1 LOC 数据独立验证了 n = 3

**Baldwin：1:3 metal:TODGA，理论饱和 0.083 M = 0.25/3；**
**1.0：Langmuir 拟合 n = 3。**
**⇒ 两条完全独立的方法给出一致的化学计量。**

### 3.2 LOC 趋平与 D 趋平在同一点 —— 机制线索

原文：「The leveling-off of the LOC takes place at the same point in the series at which metal extraction is also observed to level off.」

**⇒ 浓度饱和（LOC）与序列饱和（D）发生在同一位置。**

### 3.3 必须守住术语区分（DEC-1243）

**Baldwin 的 plateau = 序列平台（横轴原子序数）；本研究的 P2 = 浓度平台（横轴 log[TODGA]）。**

**但 LOC 本身就是「浓度上限」⇒ 可作为中介，为浓度平台提供机制线索。**

## 四、对 UT04 的影响

**从「PARTIAL (E2)，机制未辨」→「PARTIAL (E2)，机制候选已具体化」**：

| 机制 | 1.0 | 2.0 后 |
|---|---|---|
| M1 多状态（n=3）| 有效指数 | **LOC 独立支持 1:3 真实化学计量** |
| M2 位阻 | 未检验 | 仍未检验 |
| M3 聚集/第三相 | 无数据 | **有定性数据（第三相先于理论饱和）** |
| **外球硝酸根-水团簇** | — | **★ 新候选，DFT + 水共萃取 + LOC 三重证据** |

**但 M2/M3/外球 三者仍不能分离（缺同体系对照实验）。**
