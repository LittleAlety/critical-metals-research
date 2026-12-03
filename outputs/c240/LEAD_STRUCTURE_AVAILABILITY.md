# C240：v6 包里只有 LI/LII 有结构 —— 「醚氧数」的判定基础极其有限

- 日期：2026-12-03
- 触发：核对 identity-curator 的 `ether_isomer_search.csv` 时，发现它只覆盖了 LI/LII

---

## 一、★ 实测：全包 133 个 CSV，只有 2 个分子有 SMILES

**扫描 `DGA_Hypothesis_Pack_v6/**/*.csv`（133 个），查找任何结构字段：**

| 文件 | 结构字段 | 非空数 |
|---|---|---:|
| `audit/liu2022_structure_verification.csv` | `canonical_SMILES_RDKit`, `input_SMILES` | **4**（2 个分子 × 2 列） |
| `agent_team/staging/qm/conformers_LI_LII.csv` | `smiles` | **2**（LI, LII） |
| `agent_team/staging/ident/ether_isomer_search.csv` | `smiles` | 8（重复登记） |
| 其他 130 个 CSV | **无结构字段** | 0 |

**⇒ 全包有真实 SMILES 的分子：只有 LI 和 LII 两个。**

---

## 二、这推翻了我此前的一些说法

### 2.1 我说过「10 个 DGA 全部 nEther=1」，那个 SMILES 是我自己搭的

**C230 / DEC-809 里我写：**
> 「9 个不同 canonical SMILES，全部是 DGA，全部 `nEther = 1`」

**实际情况**：
- `audit/mowafy2014_table1_D_transcribed.csv` 只有 `ligand_as_printed`（名字），**没有 SMILES**
- `audit/mowafy2014_table1_D_transcribed.csv` 有 `ligand_as_printed`、`normalized_ligand`、`identity_status`，**无结构**
- 那些 SMILES **是我根据配体名字（TBDGA = 四丁基 DGA 等）自己搭建的**

**⇒ 「TBDGA = C20H40N2O3」这类陈述，是我从命名规则推的，不是从原文结构。**

### 2.2 Mowafy 原文 Table 1 给了 R/R'，可以推结构 —— 但这仍不是 SMILES

**我读 PDF 时看到 Table 1 表头有 R 和 R'：**
```
TBDGA   C4H9 / C4H9
THDGA   C6H13 / C6H13
TODGA   C8H17 / C8H17
TDDGA   C12H25 / C12H25
TIBDGA  CH3C3H6 / CH3C3H6
T2EHGGA C2H5C6H12 / C2H5C6H12
DMDPhDGA CH3 / Ph
DMDODGA  CH3 / C8H17
DIBDODGA C8H17 / CH3C3H6
D2EHDODGA C8H17 / C2H5C6H12
```

**⇒ 这是原文给出的取代基信息，比「从名字推」硬得多。但它只给了取代基，没给骨架。**

**骨架（DGA = R₂N-C(=O)-CH₂-O-CH₂-C(=O)-NR₂）是 DGA 这个类别的定义，不是我猜的。所以「10 个都是单醚氧 DGA」这个结论是**可靠的**，但可靠性来自「DGA 骨架定义」而不是「SMILES 解析」。**

---

## 三、「同分子式不同醚氧数 = 0」这个结论的准确范围

### 3.1 我实际能声明的

| 范围 | 结论 | 依据 |
|---|---|---|
| **LI vs LII** | 同分子式 C22H44N2O3，**醚氧数都是 1** | ✅ 有 SMILES，RDKit 解析 |
| **Mowafy 10 配体** | **无 SMILES**，但原文 Table 1 给了 R/R'，**骨架都是 DGA ⇒ 都是 1 个醚氧** | ⚠️ 从骨架定义推，非 SMILES |
| **Chen 4 配体** | **无 SMILES**，同理 | ⚠️ 同上 |
| **全包 22 种分子式** | **只有 1 种（C22H44N2O3）能算出醚氧数** | 只有 LI/LII |

### 3.2 所以「0 组同分子式不同醚氧数」的准确表述

> **在有 SMILES 的记录里（仅 LI/LII），同分子式的两个分子醚氧数相同（都是 1）。
> 其余配体因无 SMILES，无法参与这项检验。
> 但由于它们全是 DGA 骨架（单醚氧），即使能算，也都会是 1 —— 体系中不存在醚氧数不同的同分子式对。**

**⇒ C231 的结论（「不可识别」）仍然成立，但**论证方式要改**：
不是「没有同分子式不同醚氧数」（这个只在 1 种分子式上验过），
而是「**所有配体都是单醚氧 DGA，结构上就不存在醚氧数的变异**」。

---

## 四、这对 H01/H02/H15 的影响

**statistician 的 H02（支化距离）用了「N → 最近支化碳最短键数」这个量。**

**如果它也是从名字推的，那必须标为「推断值」。**

| 假说 | 需要的结构量 | 包内有无 | 数据来源 |
|---|---|---|---|
| H01 取代基均衡 | 每 N 上两个取代基的长度 | ❌ 无 SMILES | 只能从 R/R' 推 |
| H02 支化距离 | N→支化碳最短路径 | ❌ 无 SMILES | 只能从 R/R' 推（TIBDGA/T2EHGGA 可推） |
| H15 改变类型分类 | 结构变量分类 | ⚠️ 部分 | R/R' 可区分链长/支化/芳基 |

**⇒ 这三个假说的结构侧分析，全部依赖「原文 R/R' + DGA 骨架定义」，不是「SMILES 解析」。**

**必须在报告里写明。**

---

## 五、诚实边界

| 不声称 | 理由 |
|---|---|
| 「10 个配体有 SMILES 已验证」 | **只有 LI/LII 有** |
| 「醚氧数是从结构算的」 | Mowafy/Chen 的配体是从骨架定义 + R/R' 推的 |
| 「同分子式不同醚氧数 = 0 是全局结论」 | 只在 1 种分子式上验过 |
| 「我搭的 SMILES 是原文的」 | **是我根据名字搭的**，与原文无关（除 LI/LII） |

---

## 六、一句话

> **v6 包 133 个 CSV 里，只有 LI 和 LII 两个分子有真实 SMILES。**
> **Mowafy 的 10 个配体、Chen 的 4 个配体，包里都没有结构字段。**
>
> **我此前说「10 个 DGA 全部 nEther=1」，那个 SMILES 是我自己按命名规则搭的。**
> **这个结论本身是对的（DGA 骨架就是单醚氧），但依据是「骨架定义」+ 「原文 Table 1 的 R/R'」，
> 不是「结构解析」。**
>
> **⇒ 「醚氧数不可识别」的结论不变，但论证要改成：
> 所有配体都是单醚氧 DGA，结构上就不存在醚氧数的变异。**
