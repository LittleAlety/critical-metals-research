# H01–H17 判定总表（Lead 汇总，2026-12-03 15:30）

> 四态：`SUPPORTED` / `COUNTEREVIDENCED` / `NOT_IDENTIFIABLE` / `PENDING`
> `NOT_IDENTIFIABLE` = 数据/资源不足以检验，**不是「效应不存在」**。
> 全部结论的独立单位都是 **n = 1 次实验**（Mowafy / Liu / Chen 各 1 篇）。

| 假说 | 判定 | 主责 | 关键依据 | 级 |
|---|---|---|---|---|
| **H01** 两端取代基均衡 | **PENDING**（依据强化） | stat→**Lead** | LI/LII 单对：14 金属中 **12 个** logD_LI>logD_LII，logD 差中位 **+0.772**，Lu/La **9.47×**。**C247 已确证 LI 条件（ref.16 原文）= 40:60 辛醇/煤油 / O:A=1:1 / 3 mM / 0.024 M / 3 M HNO₃，与 LII 五项一致**（仅接触时间 2h vs 30min）⇒ **9.47× 是真实结构效应，非条件伪影**。但仍只有 1 对异构体，H01 要求 ≥3 对 | L2 |
| **H02** 支化距离 | **COUNTEREVIDENCED_WEAK**（前提） | stat→**Lead** | 支化距离只有 0/2 两值，原回归不适用（两组 t 检验 p=0.69）。**但 C246 用两对严格同分异构体（同分子式、同条件、同碳数）**：TBDGA/TIBDGA（C20）与 TODGA/T2EHGGA（C36），**2/2 显示支化让 Nd/Dy 变小（0.510→0.292、0.361→0.327）、Lu/La 变大 ⇒ 支化增强而非抑制重稀土选择性，与 H02 前提相反**。**但 H02 的核心是「距离梯度」，两对支化都在 C2，测不了距离** | L2 |
| **H03** 亲脂性 vs 位阻 | **PENDING** | stat+Lead | LI/LII 的 **logP 完全相同（4.6408）** 却强度差 0.591 logD、斜率差 0.078 ⇒ **强度不只由 logP 决定**（H03 的一个反例）。但 **n=1 对**，不足以否定完整表述 ⇒ PENDING 而非 COUNTEREVIDENCED | L2 |
| **H04** 链长最优区间 | **PENDING**（不支持最优区间） | Lead 重做 | **链长是 C4/C6/C8/C12（TDDGA 为 C12 十二烷基，已核源 PDF Table 1 表头 R=C12H25；机制作 stat 曾误写「C10/tetradecyl」）**。**8 金属二次项全部不显著（0/8）**；C6 在 Sm/Eu/Gd 上最高，C6→C12 单调下降无回升 ⇒ 数据不支持「最优区间」 | L2 |
| **H05** 构象预组织 | **PARTIAL_DESCRIPTIVE** | qm+Lead | LI 176 / LII 197 个 ETKDG 构象（O–O 4.07 vs 3.52 Å），**加上 Liu 2022 已发表的 B3LYP 几何**（100 条，[LnL₂]³⁺）。但**DFT 只给最低能构象，无构象集合**；MMFF ≠ 结合能 | L1+L2 |
| **H06** 镧系收缩 vs 应变 | **PENDING**（上调） | qm+Lead | **包内有 Liu 2022 已发表 DFT（100 条 B3LYP/[LnL₂]³⁺）**。键长 La→Lu 单调收缩（醚氧 −0.215 Å、酰胺 −0.189 Å）与镧系收缩一致。**但缺 E_def（形变能）⇒ 应变 vs 收缩无法分解** | L2 |
| **H07** 平台位置 | **NOT_IDENTIFIABLE** | fig→**Lead** | fig 误判「无 ≥12 金属曲线」（与其自身 `curve_inventory.csv` 登记矛盾）。Lead 实算：**LI 斜率比 6.22×（La–Ho +0.3055 vs Er–Lu +0.0491）、LII 1.14×**；但**留一元素检验 LI 最优分割点仅 7/14 为 Er（50%）** ⇒ 按 H07 自身反证标准（位置不稳即不报告）判 NOT_IDENTIFIABLE。**n_independent_doi = 1**（Mowafy 8 金属不足以估计平台，不构成独立验证） | L2 |
| **H08** 1:2/1:3 物种竞争 | **SUPPORTED_WEAK**（上调） | tab→**Lead** | Liu 2020（ref.16, `10.1007/s10967-020-07242-1`）Table 1 给出配位数：**La/Ce/Pr = 1:2（2.03/2.16/2.11），其余 11 个 = 1:3（2.85–3.09）**。D ∝ [L]^n ⇒ Nd/La 与 Lu/La 的选择性在 [L] 0.012→0.12 M 间**预测变 11.5× / 10.2×**，而 Lu/Nd 仅 0.9×。**但这是从斜率推导的预测，未在不同 [L] 下实测选择性** | L2 |
| **H09** Eu/Gd 反转机制 | **NOT_IDENTIFIABLE**（下调） | qm→**Lead** | C233 的「LI/LII 的 Gd/Eu 反转」在**同条件**下成立（1.586↔0.793）。**但 C244 发现**：同一 TODGA 换条件（1.5 M 甲苯 → 3.0 M 辛醇/煤油）Gd/Eu 也翻转（0.854↔1.20）⇒ **「翻转」不是取代基专利** ⇒ 无法归因于配位构型；且论文未算 Gd 的 DFT | L2 |
| **H10** 共萃取水 | **PENDING** | tab | 需 Baldwin 原表样品级配对（水空白校正） | — |
| **H11** 阴离子外配位 | **NOT_IDENTIFIABLE** | phase | 缺 An 2024 SI S19；包内 HCl 数据是**浸出液质量（HES25）与固液吸附（SOLID24），均非液液 D** | L2 |
| **H12** 聚集非单调 | **NOT_IDENTIFIABLE** | phase | 有 DLS 粒径但**无「聚集数 + 同条件 D」联合标签**；DLS24 原文自注 "acidic diglycolamic acids; **distinct from neutral DGA**" | L2 |
| **H13** 水相竞争/进料 | **PENDING** | aud | 需独立原始来源 | — |
| **H14** 检测限/三相 | **PENDING** | aud→**Lead** | **Mowafy 原文无三相记载（Lead 逐字核第 3 页，零命中）**。**Liu 2020（ref.16）仅综述引用 Rama Swami 等：「长烷基链不易形成三相」——非本文实测**。包内仍无任何本文来源的三相边界数据 | L2 |
| **H15** 三种改变类型不同 | **SUPPORTED_WEAK**（上调） | stat→**Lead 重算** | 按三类分组（链长4/支化4/芳基2）：Dy/La 的 KW p=0.159 未检出；**但 Nd/Dy 呈三类单调：链长均值 −0.413（跨度 1.8×）、支化 −0.509（跨度仅 0.049）、芳基 −0.596** ⇒ 链长影响远大于支化，支持「不是同一变量」。另：换链长→中段敏感、换排列→两端敏感（Lu/La 9.47×） | L2 |
| **H16** 交叉位置 Z* | **PENDING**（依据强化） | stat+Lead | **Z\* = 58.53（Ce–Pr 之间）**：La/Ce 为 R<0（LII 强），**Pr–Lu 为 R>0（LI 强，12/12）**，与原文 p.793 吻合。**C247 已确证 LI/LII 条件五项一致 ⇒ Z\* 建立在条件匹配的数据上**。但仍仅 1 对配体 | L2 |
| **H17** 溶解度/聚集 | **NOT_IDENTIFIABLE** | phase→**Lead** | 包内无定量溶解度数值。**但 C243/C244 给出两条直接证据**：①Liu LI = Mowafy DMDODGA（同一化合物），Lu/La 差 **672×**；②Mowafy TODGA vs Chen TODGA（同一化合物），10 个金属对 **SF 差 1.41–9.39×（中位 2.55×）**、**9/10 同向**。⇒ **条件效应量级确认且「选择性比绝对 D 稳健」**；但酸度与稀释剂同时变，不能归因于溶解度单项 | L2 |

## 计数

| 判定 | 条数 | 假说 |
|---|---:|---|
| `SUPPORTED` | **0** | — |
| `COUNTEREVIDENCED` | **0** | — |
| `SUPPORTED_WEAK` | **2** | H08、H15 |
| `COUNTEREVIDENCED_WEAK` | **1** | H02 |
| `PARTIAL`（H05） | **1** | H05 |
| `PENDING` | **8** | H01/H03/H04/H06/H10/H13/H14/H16 |
| `NOT_IDENTIFIABLE` | **5** | H07/H09/H11/H12/H17 |

**⇒ 17 个假说，无一条达到 SUPPORTED。**

## 已完成的核验（L2）

| 项 | 结果 |
|---|---|
| Liu 2022 Table 1 | **28/28**（浮点容差 1e-9） |
| Chen 2020 三表 | **44/44**（浮点容差 1e-9） |
| Mowafy 2014 Table 1 | **80/80** |
| Mowafy 10 配体条件 | **完全全同**（1.5 M HNO₃ / 0.1 M / 甲苯 / 25±0.5 °C） |
| LI/LII 异构体 | **4 路独立确认**（canonical SMILES 不同，8/10 描述符相同） |

## 三条硬限制

1. **独立单位 n=1**：Mowafy/Liu/Chen 各 1 次实验。审计员已 REJECTED「Mowafy 8/8 = 8 次独立复现」。
2. **无 DFT/xtb**：H05 只能描述，H06/H09 完全做不了。
3. **An 2024 SI 拿不到**：RSC 403 / ChemRxiv 403 / suppdata 404（Lead 实测）。
