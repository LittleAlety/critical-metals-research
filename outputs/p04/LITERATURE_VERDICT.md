# P04 文献抽取判定（LITERATURE_VERDICT）

- 生成时间：2026-11-30
- 覆盖：P01 `reports_d_values=="YES"` 的 **22 篇**全文
- 全文来源：Europe PMC `fullTextXML`（22/22 成功，共 3,080,904 B，缓存在 `outputs/p04/fulltext/`）
- 抽取记录：[`LITERATURE_RECORDS.csv`](LITERATURE_RECORDS.csv)（**18 条**）
- 逐篇 JSON：`outputs/p04/extract/R*.json`（22 个，**校验器 22/22 PASS**）
- 校验器自检：`scripts/p04_selftest_validator.py` **12/12 通过**（含 9 个反例）

---

## 一、核心结论（必须先读）

> **22 篇里只有 2 篇能抽出可定位的量化分离数据，共 18 条记录，且全部是 SF（分离因子），没有一条是逐金属 D。**
>
> 这不是抽取不努力，是**文献报告习惯**决定的：
> 绝大多数论文把逐金属 D 放在**图里**（散点/折线），正文与表格只给结论性的 SF 或 %E。
> 而本项目**不做图形数字化**（P04 预案允许：数字化误差>5% 需复核，本项目选择不做）。

### 抽取结果分布

| 判定 | 篇数 | 含义 |
|---|---:|---|
| **抽出可定位记录** | **2** | R13（12 条 SF）、R17（6 条 SF） |
| 有逐金属表但**不是 D** | 6 | R03/R09/R10/R15/R17/R22 的表是物性、吸附容量、log K、%E 对比 |
| 表是**综述/二手汇总** | 4 | R03/R19/R20/R22 的表是「summary of previous studies」 |
| 只有**计算/DFT/ML** | 4 | R06/R14/R16 + R04 的 Table 2 |
| **XML 解析失败** | 1 | R12（64 KB XML，0 表块 0 关键句） |
| 无表块、数据在图中 | 5 | R02/R07/R08/R18/R21 |

---

## 二、18 条记录的完整清单

| ref | 金属对 | SF | pH | 体系 | 出处 |
|---|---|---:|---:|---|---|
| R13 | Dy/Pr | 1.83 | 0.42 | [P66614][Cy272] IL, 0.01 M | Table 5 行 1 |
| R13 | Dy/Pr | 3.87 | 1.14 | 同上 | Table 5 行 2 |
| R13 | Dy/Pr | **18.55** | 2.03 | 同上 | Table 5 行 3 |
| R13 | Dy/Pr | 7.35 | 3.17 | 同上 | Table 5 行 4 |
| R13 | Dy/Pr | 7.91 | 4.02 | 同上 | Table 5 行 5 |
| R13 | Dy/Nd | 1.63 | 0.42 | 同上 | Table 5 行 1 |
| R13 | Dy/Nd | **15.52** | 2.03 | 同上 | Table 5 行 3 |
| R13 | Nd/Pr | 1.12 | 0.42 | 同上 | Table 5 行 1 |
| R13 | Nd/Pr | 1.25 | 1.14 | 同上 | Table 5 行 2 |
| R13 | Nd/Pr | 1.20 | 2.03 | 同上 | Table 5 行 3 |
| R13 | Nd/Pr | 1.07 | 3.17 | 同上 | Table 5 行 4 |
| R13 | Nd/Pr | 1.08 | 4.02 | 同上 | Table 5 行 5 |
| R17 | Nd/Pr | 2.6 | 0.59 | MeASiDGA (固相吸附) | Table 1 行 1 |
| R17 | Nd/Pr | 2.5 | 1.10 | 同上 | Table 1 行 2 |
| R17 | Nd/Pr | 1.9 | 1.57 | 同上 | Table 1 行 3 |
| R17 | Nd/Pr | 2.7 | 0.59 | EDASiDGA (固相吸附) | Table 1 行 1 |
| R17 | Nd/Pr | 2.8 | 1.10 | 同上 | Table 1 行 2 |
| R17 | Nd/Pr | 1.9 | 1.57 | 同上 | Table 1 行 3 |

### 两条必须写进报告的观察

1. **R13 的 Dy/Pr = 18.55 @ pH 2.03 是本项目见到的最大实测 SF 之一**，
   且恰好覆盖本项目三个关心的金属对（Dy/Pr、Dy/Nd、Nd/Pr）。
   **但它的列序未获 XML 结构保证**（表头压平后只剩两格），
   必须人工回原文核对后才能用于建模。

2. **R17 的 Nd/Pr SF（1.9–2.8）与 D16 严格层 Pr/Nd 中位（−0.067 ≈ SF 0.86）差一个量级**，
   但**两者口径不同**：R17 是固相吸附的 Kd 比值，D16 是液液平衡 D 比值。
   **绝不可合并。**

---

## 三、逐篇判定与拒绝理由

### 3.1 抽出记录（2 篇）

| ref | DOI | 记录数 | 判定依据 |
|---|---|---:|---|
| **R13** | `10.1039/d4ra08474h` | 12 | Table 5 明确给出 Dy/Pr、Dy/Nd、Nd/Pr 三对 × 5 个 pH 的 SF |
| **R17** | `10.3390/ma17112648` | 6 | Table 1 明确给出 Nd/Pr SF × 3 个 pH × 2 个配体 |

### 3.2 有逐金属表但数值不是 D（拒绝录入）

| ref | DOI | 表里是什么 | 为什么拒 |
|---|---|---|---|
| R03 | `10.1021/acs.iecr.5c02137` | 离子半径表（La 1.250 Å…Lu 0.995 Å） | **口径不同**：这是 CN8/水合半径；P03 统一用 Shannon CN6（La 1.032…Lu 0.861）。二手参考表 |
| R09 | `10.1038/s41598-026-48985-3` | 吸附容量 qe（mg/g）、Langmuir Qo、动力学 k1/k2 | **吸附容量 ≠ 萃取 D**。固液吸附与液液分配的 D 定义不同，不可换算 |
| R10 | `10.1038/s42004-025-01565-4` | 质子化常数、Ln³⁺ 稳定常数 log K | **log K ≠ logD**：水相络合 vs 两相分配 |
| R15 | `10.1039/d6sc00975a` | 14 个镧系 × 4 个配体的 log K（**唯一 14 镧系齐全的表**） | 同上。**可作 P06 物种分布的输入，但不能当 D** |
| R17 | `10.3390/ma17112648` | Table 2 的 SF 由稳定常数**计算**得出 | `derived_only`，只抽 Table 1 的实测 SF |
| R22 | `10.55730/1300-0527.3745` | 与文献对比的 %E/选择性汇总 | 二手汇总表 + 只有 Sc 一个稀土 |

### 3.3 表格是综述/二手汇总（拒绝录入）

| ref | DOI | 内容 |
|---|---|---|
| R03 | `10.1021/acs.iecr.5c02137` | REE 应用一览、有机溶剂选用指南、离子半径表 |
| R19 | `10.3390/membranes16020069` | 9 个表全部是「Representative studies on REE separation using SLM/PIM/IIM/NFM/EDM/MOF」 |
| R20 | `10.3390/membranes16080268` | 「Various relevant information on lanthanide elements…[65]」带引用的二手表 |
| R22 | `10.55730/1300-0527.3745` | 「Comparison of Sc extraction efficiencies … previous reports」 |

### 3.4 只有计算/DFT/ML（拒绝录入）

| ref | DOI | 内容 |
|---|---|---|
| R04 | `10.1021/acsomega.4c06091` | Table 2 是 [Yb(L)₃(PF₆)₃] 的结合能（TODGA −129.2 / DODGAA −122.9，单位未在表内标注） |
| R06 | `10.1021/acsomega.6c07482` | ML 基准论文，4 个表全是 R²/RMSE/校准/召回 |
| R14 | `10.1039/d4sc05061d` | MD 自由能 |
| R16 | `10.1039/d6sc03531k` | 描述符定义 + CatBoost SHAP 设计窗口 |

### 3.5 XML 解析失败（UNRESOLVED，不是「没数据」）

| ref | DOI | 现象 |
|---|---|---|
| **R12** | `10.1039/d4gc01089b` | XML 64,074 B 存在，但解析后 **0 个 table-wrap、0 条关键句**（`table_chars=0, sent_chars=0`）。这是解析失败，需回网页版或 PDF 重取 |

### 3.6 无表块、数据在图中（figure_only）

| ref | DOI | 情况 |
|---|---|---|
| R02 | `10.1021/acs.est.5c16688` | 0 个表块；21 条关键句全为工艺定性描述 |
| R07 | `10.1021/acsomega.6c07645` | 0 个表块；正文有 %E 赋值（5 min 时 67.1%/77.4%）但只有单金属 Dy |
| R08 | `10.1021/acssuschemeng.5c11109` | 2 个表块均为材料表征（比表面积/孔容/孔径） |
| R18 | `10.3390/membranes15070188` | 表头写 `D_Extraction` 但数值量级（91.1 / 318.9 / 546.9）与 %E 更吻合 ⇒ **定义存疑，不录** |
| R21 | `10.3390/polym18141742` | 正文有 SF 叙述（pH 0.7 时 Dy/Nd 升至 5.96；pH 5 时 Nd/Dy 升至 1.89）但无表支撑，且是 60 min 非平衡值 |

---

## 四、三个「本可以但不行」的典型案例

### 案例 1：R05 —— 摘要数值 ≠ 可用数据

`10.1021/acsomega.6c06153`（PMC13756713）。摘要明确写「separation factor of 27」。
P01 因此把它标成 `reports_d_values=YES`。

实际读全文：
- Table 1 = 实验条件（萃取剂/pH/相比/时间/温度）
- Table 2 = **浸出液初始浓度**（La 29.55 / Ce 185.46 / … mg/L）—— 不是平衡浓度
- Table 3 = pH 调整后**总稀土**留在液相的百分比（88/83/82%）—— 不分金属
- 逐金属萃取率只在 **Figure** 里

**结论：SF=27 无法定位到任何两个金属的 D 值，按纪律不录入。**

这是「论文提到数值」与「数值可用于建模」之间的鸿沟，也是本项目 11 个口径类错误的同型：
**把「有证据」当成「已证明」。**

### 案例 2：R09 —— 有逐金属数值 ≠ 有 D

`10.1038/s41598-026-48985-3`（PMC13157501）。Table 1/2 有 La/Eu/Sm 三列完整数值，
机械扫描（`p04_scan_per_metal.py`）会把它标成 `HAS_PER_METAL_TABLE`。

但那是：
- Table 1 = PFO/PSO/Elovich 动力学参数（k1, qe, R²）
- Table 2 = Langmuir/Freundlich/D-R/Temkin 等温线参数（Qo, b, KF, Qm）
- Table 3 = 热力学参数（ΔG, ΔH, ΔS）

**吸附容量 qe（mg/g）不能换算成萃取 D** —— 固液吸附与液液萃取的分配系数定义不同。
**机械扫描 + 人工判读**两道关都必要。

### 案例 3：R18 —— 表头与数值量级矛盾

`10.3390/membranes15070188`（PMC12300411）。Table 7/9 表头写 `D_Extraction`，
数值是 91.1 / 96.3 / 546.9 / 318.9。

若 D=91.1，则 %E = D/(D+1) = 98.9% —— 数值量级更像 %E 而非 D。
**定义存疑时不录，记 UNRESOLVED 待人工核原文**。猜一个比不录更糟。

---

## 五、与路径 A 的关系

| | 路径 A（原始表） | 路径 B（22 篇文献） |
|---|---|---|
| 记录数 | **1966** | **18** |
| 数据类型 | 全部是 logD（连续值） | 全部是 SF（比值），**无一条 D** |
| 可构造金属对 | D16 严格层 **5923 对** | **0 对**（SF 无法反推 D） |
| 独立来源 | D01 640 标签 + D16 45 refs | R13 1 篇 + R17 1 篇 |
| 用途 | 主训练集（Q1）+ 方向性交叉验证（Q3） | **仅作外部一致性参照** |

> **路径 B 对建模的直接贡献是零**（没有 D 值），
> 但对**验证**有实质价值：R13 的 Dy/Pr=18.55 与 R17 的 Nd/Pr=1.9–2.8
> 给出了「换体系后分离因子能到什么量级」的独立锚点。

---

## 六、未完成 / 不可完成

| ID | 事项 | 状态 | 原因 |
|---|---|---|---|
| L-01 | 22 篇中 20 篇的逐金属 D | `FIGURE_ONLY` | 数据在图里，本项目不做图形数字化 |
| L-02 | R12 的全文内容 | `UNRESOLVED` | XML 解析失败（0 表块 0 关键句） |
| L-03 | R13 Table 5 的列序确认 | `NEEDS_HUMAN` | XML 压平后表头丢失三列名，现按 caption 顺序推断 |
| L-04 | R18 的 `D_Extraction` 定义 | `UNRESOLVED` | 表头与数值量级矛盾，需回 PDF 核 |
| L-05 | 22 篇的第二 Agent 独立复核 | `NOT_STARTED` | 需 auditor 执行，Lead 已自检但非独立 |

> **「未找到」≠「不存在」**：L-01 是「本项目未做图形数字化」，不是「论文没数据」。
> L-02 是「解析失败」，不是「论文没内容」。

---

## 七、可复现

```bash
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
export PYTHONIOENCODING=utf-8

"$PY" scripts/p04_fetch_fulltext.py      # → fulltext/*.xml, FULLTEXT_FETCH.csv
"$PY" scripts/p04_extract_tables.py      # → tables/*_tables.txt, *_sentences.txt
"$PY" scripts/p04_scan_per_metal.py      # → PER_METAL_SCAN.csv
"$PY" scripts/p04_manual_extract.py      # → extract/R*.json (22 篇)
"$PY" scripts/p04_selftest_validator.py  # → extract/_selftest/_SELFTEST.md (12/12)
"$PY" scripts/p04_validate_extract.py    # → LITERATURE_RECORDS.csv (18 条), _VALIDATION.md
```
