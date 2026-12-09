# 本轮交付总览（2026-12-03 15:25）

## 一、团队状态：8 名成员，全部 aiclub/deepseek-v4.1-flash

| 成员 | 交付 | 主要成果 |
|---|---|---|
| literature-scout | 3 文件 | An 2024 SI **BLOCKED**（RSC/ChemRxiv 403、suppdata 404）|
| independent-auditor | 6 文件 | A01 **28/28**、A03 **44/44**、A02 异构体 **确认**；A04 独立重复 **REJECTED** |
| table-extractor | 4 文件 | Mowafy **80/80** 转录一致；**10 配体条件完全全同** |
| identity-curator | 3 文件 | LI/LII canonical SMILES **不同**，8/10 描述符相同 |
| statistician | 3 文件 | 7 个假说判定（脚本已修语法错误并跑通）|
| figure-extractor | 3 文件 | **H16 不需图读**；H07 数据不足 |
| phase-behavior-scout | 4 文件 | H11/H12/H17 **全 NOT_IDENTIFIABLE**（依据具体）|
| qm-conformer | 4 文件 | 无 DFT/xtb；H05 **PARTIAL**、H06/H09 **NOT_IDENTIFIABLE** |

**8/8 有交付。**（此前有 4 个成员空交付，已逐一追问后补齐）

---

## 二、17 个假说的判定总表

| 假说 | 判定 | 依据 | 证据级 |
|---|---|---|---|
| **H01** 两端取代基均衡 | **PENDING** | Liu LI/LII：重型 12/14 是 LI 强（La/Ce 例外），logD 差中位 +0.772。**但只有 1 对** | L2 |
| **H02** 支化距离 | **PENDING** | 支化距离 vs Dy/La：slope 0.651，p=0.54，r²=0.21（n=5 配体，1 DOI） | L2 |
| **H03** 亲脂性 vs 位阻 | **NOT_IDENTIFIABLE** | LI/LII 的 logP **完全相同**（4.64）却强度差 0.59 logD ⇒ 不是亲脂性驱动。**但无法分离其它变量** | L2 |
| **H04** 链长最优区间 | **PENDING**（倾向弱支持 C5–C6） | 8 金属中 **1/8** 有显著二次项（我算）或 0/8（stat 算）；4 个金属顶点在 C5–C6 | L2 |
| **H05** 构象预组织 | **PARTIAL_DESCRIPTIVE** | LI 176 / LII 197 构象；O-O 距离 LI 4.07 Å vs LII 3.52 Å。**MMFF ≠ 结合能** | L1 |
| **H06** 镧系收缩 vs 应变 | **NOT_IDENTIFIABLE** | **无 DFT/xtb**；RDKit 不支持 Ln | — |
| **H07** 平台位置 | **NOT_IDENTIFIABLE** | 无任何配体有 ≥12 金属连续曲线 | L2 |
| **H08** 物种竞争 | **PENDING** | 需浓度-D 曲线与游离配体浓度 | — |
| **H09** Eu/Gd 反转机制 | **NOT_IDENTIFIABLE** | 无 Ln 配位几何计算能力 | — |
| **H10** 共萃取水 | **PENDING** | 需 Baldwin 原表配对 | — |
| **H11** 阴离子外配位 | **NOT_IDENTIFIABLE** | 缺 An 2024 SI S19；包内 HCl 数据非液液 D | L2 |
| **H12** 聚集非单调 | **NOT_IDENTIFIABLE** | 有 DLS 但无「聚集数 + 同条件 D」；且 DLS24 是酸性体系 | L2 |
| **H13** 水相竞争 | **PENDING** | 需独立原始来源 | — |
| **H14** 检测限/三相 | **PENDING** | 部分可行（Mowafy 提到 T2EHGGA 有三相）| L1 |
| **H15** 三种改变类型 | **PENDING**（倾向弱支持） | 链长→中段敏感；排列→两端敏感（9.47×）| L2 |
| **H16** 交叉位置 Z* | **PENDING**（方向清楚） | **Z* = 58.53（Ce–Pr 之间）**；La/Ce LII 强、Pr–Lu LI 强 | L2 |
| **H17** 溶解度/聚集 | **NOT_IDENTIFIABLE** | 包内无任何定量溶解度数值 | L2 |

**统计：NOT_IDENTIFIABLE 6 条 / PENDING 9 条 / PARTIAL 1 条 / SUPPORTED 0 条 / COUNTEREVIDENCED 0 条。**

**⇒ 17 个假说，没有一条达到 SUPPORTED。** 这是数据的真实处境，不是失败。

---

## 三、四项转录核验全部通过（L2）

| 项 | 结果 | 方法 |
|---|---|---|
| Liu 2022 Table 1 | **28/28** | 浮点容差 1e-9 |
| Chen 2020 三表 | **44/44** | 浮点容差 1e-9 |
| Mowafy 2014 Table 1 | **80/80** | tab 逐值核对 |

**⚠ 审计员初版误报 2+3 处「mismatch」，实为字符串比较未用浮点容差；v2 已修正为 28/28 与 44/44。**

---

## 四、★ 必须记住的三条限制

### 4.1 独立单位是 n=1，不是 n=14/10/8

| 数据 | 金属点 | 配体 | **独立实验** |
|---|---:|---:|---:|
| Mowafy 2014 | 8 | 10 | **1** |
| Liu 2022 | 14 | 2 | **1**（LI 还来自 ref.16）|
| Chen 2020 | 8 | 4 | **1**（triplicate 是技术重复）|

**审计员 A04 明确 REJECTED 了「Mowafy 8/8 = 8 次独立复现」这个说法。**

### 4.2 没有 DFT/xtb

⇒ H05 只能做构象描述；H06/H09 完全做不了。

### 4.3 An 2024 SI 拿不到

⇒ H11 无法检验。**这是本轮我实测确认的**（RSC 403 / ChemRxiv 403 / suppdata 404）。

---

## 五、我自己发现的、成员没提的两件事

### 5.1 我修正了自己的一个错误

**C230 里我用 9 个配体（漏了 TDDGA），CV 报 7.1%。实际 10 个配体，CV 8.0%。**

### 5.2 H04 的正确读法

**我在 C232/DEC-827 说「链长越长 Nd/Dy 越好（ρ=−1.00）」，但那只针对 Nd/Dy 一个金属对。**

**从 8 个金属整体看：C6 常常最高（Sm 5.4、Eu 5.1、Gd 5.3 的顶点），不是越长越好。**

**⇒ 正确的表述：**
> 「Nd/Dy 随链长单调下降；但 Sm/Eu/Gd 在 C5–C6 有峰值。
> 所以「最优区间」在**部分金属**上成立（C5–C6），在 Nd/Dy 上不成立。」

**⇒ 这也是 H15「不同改变类型不是同一变量」的一个具体例证：同一个链长变化，对不同金属对的影响方向不同。**

---

## 六、下一步优先级

| 优先级 | 事项 | 理由 |
|---|---|---|
| **P0** | 修 statistician 的 H01 伪重复（t-test 用 n=14 金属）| 方法学错误 |
| **P0** | 修 H16 的 `advantage=nan` bug | 结果不完整 |
| P1 | H02/H03 的重算（用 10 配体而非 9）| 数据修正 |
| P1 | 决定是否建 md-mechanism（H12 依赖它）| 成本判断 |
| P2 | 若你能拿到 An 2024 SI，H11 可解 | 唯一外部依赖 |
