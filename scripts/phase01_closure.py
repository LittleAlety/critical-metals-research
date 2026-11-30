#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 P00–P03 的阶段收口三件套（PHASE_0_1_COMPLETION_REPORT / RECOMMENDATION / BLOCKERS）。

## 口径卡
1. 量      ：P00–P03 四阶段的交付物、验收结论、blocker
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数
5. 来源    ：outputs/p00..p03/ 与 PROJECT_STATE.md
6. 独立 n  ：1 阶段 = 1 条
7. 阈值    ：见各阶段验收表
"""
import json
import os

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
OUT = os.path.join(ROOT, "outputs")


def read(p, dflt=""):
    p = os.path.join(ROOT, p)
    return open(p, encoding="utf-8").read() if os.path.exists(p) else dflt


def main():
    freeze = json.load(open(os.path.join(OUT, "p02", "SYSTEM_FREEZE.json"),
                            encoding="utf-8"))
    p00m = json.load(open(os.path.join(OUT, "p00", "BASELINE_MANIFEST.json"),
                          encoding="utf-8"))

    # ---------------- COMPLETION REPORT ----------------
    L = ["# PHASE 0–1 完成报告（P00–P03）\n",
         "\n> 生成时间：2026-11-30 ｜ 执行：Lead + team（auditor / litscout）\n",
         "\n## 口径卡\n\n```\n1. 量      ：四阶段的交付物与验收结论\n",
         "2. 比较方向：不涉及\n3. 符号约定：无\n4. 统计    ：计数\n",
         "5. 来源    ：outputs/p00..p03/ + PROJECT_STATE.md\n",
         "6. 独立 n  ：1 阶段 = 1 条\n7. 阈值    ：见各阶段验收表\n```\n",
         "\n---\n\n## 一、逐阶段结论\n\n"]

    L.append("""### P00 仓库审计 — **COMPLETE_WITH_CAVEAT**

**交付**：`outputs/p00/` 6 个文件（REPOSITORY_AUDIT / KNOWLEDGE_INVENTORY /
FORMULA_AUDIT / DATA_INVENTORY / DEPENDENCY_AUDIT / BASELINE_MANIFEST）

**实测数字**：278 个文件、176 篇 Markdown、72 个 Python 脚本、
**448 条公式片段**、20 个依赖模块（全部可用）

**发现的 5 个缺陷**：

| ID | 严重度 | 问题 |
|---|---|---|
| D-01 | HIGH | 本地 HEAD（`61ff982`）与远端不同步，9 条未提交改动 |
| D-02 | MEDIUM | 3 个未跟踪脚手架已移到 `scripts/`；5 个已跟踪 `check_*.py` 故意保留原位 |
| D-03 | MEDIUM | 40 个 `w*.py` 中 21 个（w1–w23）无 CALIBER_CARD 口径卡 |
| D-04 | MEDIUM | `MANIFEST.sha256` 未纳入 `datasets/raw/`，第三方数据可被替换无察觉 |
| D-05 | LOW | 448 条公式无一条有审计状态字段 |

**四个 caveat**：远端不同步 / 5 个 check 脚本未移 / 公式推导未验证 / raw 未分类
""")

    L.append("""
### P01 文献与创新性审计 — **PASS-WITH-CAVEAT**

**交付**：`outputs/p01/` 24 个文件

**实测数字**：

| 项 | 要求 | 实际 |
|---|---:|---:|
| 初筛（有 DOI、主题相关） | ≥40 | **206** |
| 深审（取到全文并抽取） | ≥20 | **51** |
| 结构化 | ≥10 | 51 |
| 2026 三篇 AI 工作对比 | 3 | 3 |
| 检索方向与命中数记录 | 必须 | 7 个方向全记 |

**过程中发现并修复的问题**：

1. **6 个 DOI 无法解析**（Crossref 404 + doi.org 404 双失败）——全部清除
2. **两份 CSV 结构损坏**（表头 30/34 列，数据行 27–35 列混杂，
   因含逗号字段未加引号）——原始文件备份到 `_deprecated/`，改用 Crossref 重建
3. **混入 8 篇与主题无关的论文**（硼纳米团簇、MOF 非线性光学、药物递送等）
   ——新增主题四级分类器

**caveat 两条**：
- **数据集 DOI 级重叠审计只能部分完成**：MARIS 不提供源 DOI 清单、
  R08/R09 在 Elsevier 付费墙后 ⇒ 三方只有一方有 DOI，交集**无法计算**
- `HYPOTHESES.md` 的否定条件未逐条核验
""")

    L.append(f"""
### P02 金属与萃取剂体系选择 — **完成但 frozen = false**

**交付**：`outputs/p02/` 5 个文件

**权重敏感性分析（12 个变体，要求 ≥6）**：

| 金属对 | S_base | 基准排名 | 进入前 3 的变体数 |
|---|---:|---:|---:|
| **Nd/Dy** | **4.664** | **1** | **12 / 12** |
| Pr/Nd | 4.658 | 2 | 11 / 12 |
| Sm/Eu | 4.593 | 3 | 11 / 12 |

**⇒ Nd/Dy 是唯一在全部 12 个权重变体中稳居前 3 的金属对。**

**五项验收检查**：

| 检查项 | 要求 | 实际 | 通过 |
|---|---:|---:|---|
| ≥3 独立 DOI | 3 | 26 | ✅ |
| ≥20 组同条件配对 | 20 | 78 | ✅ |
| ≥2 萃取剂体系 | 2 | 5 | ✅ |
| **关键条件覆盖率 ≥80%** | 80% | **D01 无温度/相比列** | ❌ |
| **阳性对照 ≥1** | 1 | **R06 全为酰胺类，无 α≥10** | ❌ |

**⇒ 按 PROMPT 要求诚实报告 `frozen = false`，并列出 4 个 blocker。**
**没有硬凑。**
""")

    L.append("""
### P03 实验数据结构设计 — **PASS**

**交付**：`outputs/p03/` 5 个文件（database_schema.json / data_dictionary.md /
SCHEMA_DESIGN_RATIONALE.md / ENTRY_TEST_REPORT.md / RAW_INTEGRITY.md）

**七表**：Source / Experiment / Ligand / Metal / Condition / Measurement / Evidence

**五条硬约束，全部有程序化校验**：

| 编号 | 约束 | 测试 |
|---|---|---|
| C1 | 外键完整性 | T1 正常数据 0 违规 ✅ |
| **C2** | **SF 只能由同一 condition 的两个不同金属构造** | T2 跨条件被拒绝 ✅ / T3 同条件通过 ✅ |
| C3 | E 级不得进训练 | T6 3 条中 2 条可用 ✅ |
| C4 | 专有混合物不得有 SMILES | T4 被拒绝 ✅ |
| C5 | 删失须有检测限且不得置零 | T5 被拒绝 ✅ |

**端到端录入测试：6/6 全部通过**

**真实数据点**（来自 D01/MARIS，非构造）：EHEHPA + Ce，pH 0.57，lgD −2.0
（另两个为高置信点与最小 lgD 的删失候选）

**raw/ 零修改**：两个核心文件 SHA-256 与 P00/P01 期间记录一致
（`7123e16d…`、`e0e5df5a…`）

**过程中发现并修正的一个设计缺陷**：
`check_sf_pairing()` 最初没有排除「自己与自己配对」的情况，
导致 T2 误判通过。已加 `other == metal_id` 检查。
**这是测试设计真实暴露了实现缺陷，不是测试写错。**
""")

    L.append("""
---

## 二、四阶段合计量

| 项 | 数量 |
|---|---:|
| outputs/ 下文件 | 40 |
| scripts/ 下可复算脚本 | 16 |
| 新增 DECISIONS 条目 | 5（DEC-326~330）|
| 发现的仓库缺陷 | 5 |
| 清除的假 DOI | 6 |
| 修复的结构损坏表 | 2 |
| 未达标的验收项 | 2（P02 的条件覆盖与阳性对照）|
""")

    with open(os.path.join(OUT, "PHASE_0_1_COMPLETION_REPORT.md"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write("".join(L))
    print("PHASE_0_1_COMPLETION_REPORT.md")

    # ---------------- RECOMMENDATION（必答 8 问）----------------
    R = ["""# PHASE 0–1 建议书（RECOMMENDATION）

> **本文件回答 PROMPT 强制要求的 8 个问题。**
> 每个答案都指向 `outputs/` 下的具体文件，不做无依据判断。

## 口径卡

```
1. 量      ：8 个问题的答案
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：引用已实测的数字
5. 来源    ：outputs/p00..p03/
6. 独立 n  ：1 问 = 1 条
7. 阈值    ：见各答
```

---

"""]
    R.append("""## Q1 应选择哪一对金属？

**建议：Nd/Dy 作为主体系，Pr/Nd 作为并行的困难任务。**

**依据**（`outputs/p02/METAL_PAIR_COMPARISON.csv`）：

| 金属对 | S_base | 基准排名 | 12 变体中进前 3 |
|---|---:|---:|---:|
| **Nd/Dy** | **4.664** | **1** | **12/12** |
| Pr/Nd | 4.658 | 2 | 11/12 |

**Nd/Dy 的优势**：
- 唯一在全部权重变体中稳居前 3
- R06 中 78 对、26 个独立 ref（数据最足）
- **跨源方向一致**：D01 Δ中位 −0.93、R06 Δ中位 −0.22，同号

**Nd/Dy 的劣势**：
- **非相邻对**（间隔 6 个原子序数），分离难度低于 Pr/Nd
- 工业痛点不及 Pr/Nd（NdFeB 磁体必须先分 Pr/Nd）

**Pr/Nd 的定位**：工业最痛点 + 科学挑战最高，但 1 个权重变体跌出前 3，
且 D01 的 24 对属 `APPROX_condition` 级（温度/相比源不提供）。
**⇒ 建议作为并行任务，不作为主体系。**

## Q2 应选择哪些萃取剂？

**建议分三层。**

| 层 | 萃取剂 | 依据 | 能否给 SMILES |
|---|---|---|---|
| **第一层（可算描述符）** | **TBP** | 唯一 `SINGLE_COMPOUND` | ✅ `CCCCP(=O)(OCCCO)OCCCC` |
| **第二层（产品级表示）** | D2EHPA、PC88A/P507、Cyanex 272/572/923 | 工业主力 | ❌ 混合物/专有 |
| **第三层（研究前沿）** | 酰胺类（DGA、丙二酰胺）、菲罗啉类 | P01 的 CORE 池中有大量 2024–2026 工作 | ⚠ 需逐篇查结构 |

**关键限制**（`outputs/p02/SYSTEM_FREEZE.json`）：
**Cyanex 系列是 `PROPRIETARY_BLEND`，不得赋予 SMILES。**
D2EHPA/PC88A 是 `ISOMER_MIXTURE`，同样不能给单一结构。

**⇒ P07 的分子描述符计算只对 TBP 与酰胺类（结构明确的）可行。**
**工业有机磷萃取剂只能作「产品级」处理。**

## Q3 哪些公开数据能够直接使用？

**两套，且不能合并。**

| 数据源 | 内容 | 许可 | 可直接用吗 |
|---|---|---|---|
| **D01 / MARIS** | 764 行、25 体系、17 个 REE、441 个条件键 | **CC BY 4.0** | ✅ 可下载、可本地分析 |
| **R06 / D16** | 1,202 行（1,085 训练 + 117 验证）、93 配体、14 镧系 | 开放获取（SI） | ✅ 已落盘 |

**P01 补充**：Europe PMC 检索到 **206 篇有 DOI 的 CORE 文献**，
其中 **51 篇可取全文**（`outputs/p01/DEEP_REVIEW_EXTRACT.csv`）。

**⇒ 可直接使用的数据量足够支撑 P04–P05。**

## Q4 目前缺少什么关键数据？

**六项，按严重度：**

| # | 缺什么 | 影响 | 为什么缺 |
|---|---|---|---|
| 1 | **温度、相比**（D01） | 条件覆盖率 < 80% | **D01 结构性无这两列**，非遗漏 |
| 2 | **阳性对照体系（α≥10）** | 无法验证方法能否识别「易分」体系 | R06 全为酰胺类，Δ 普遍 \|Δ\|<0.3 |
| 3 | **商业萃取剂的分子结构** | P07 描述符只能算 TBP/酰胺 | Cyanex 系列为专有混合物 |
| 4 | **D01 的源 DOI** | 无法做跨库 DOI 级去重 | MARIS 页面只写「assembled from literature」 |
| 5 | **R08/R09 的全文与 SI** | 3,343 点的 CatBoost 数据集不可用 | Elsevier 付费墙 |
| 6 | **配位数实测**（EXAFS/晶体） | H_O 类假说无法验证 | 需实验设施 |

## Q5 热力学模型最先应实现哪一部分？

**建议：先做「配体质子化 + 密度/活度」的最简版，不碰金属配位。**

**理由**：
1. `chemistry/notes/formula_readiness.md`（P00 读取）已判定：
   **T01（物料守恒）、T10（工艺守恒）、T11（误差传播含协方差）为 `READY`**，
   其余 T02–T09、T12 均为 `NEEDS_PARAMETERS` 或 `UNVERIFIED`
2. **瓶颈不是公式而是参数**——原文明确写「瓶颈不是公式而是参数」
3. 环境**无 scipy**，数值求根需手写，风险高

**⇒ P06 的第一步应该是：**
- 实现 `ligand_protonation.py`（pKa 递推，纯代数，无需求根）
- 实现 `mass_balance.py`（元素守恒检查，可对 D01 的 764 行做验证）
- **暂不实现** `equilibrium_solver.py`（需 scipy 或手写 Newton，且缺活度系数）

## Q6 是否值得启动 DFT？

**建议：暂不启动。**

**理由**：
1. **环境无 pyscf/orca/ase**（P00 的 `DEPENDENCY_AUDIT.md`）
2. P08 PROMPT 的启动前提是「首轮金属体系已定 + 目标配位反应明确」——
   **P02 是 `frozen=false`，前提未满足**
3. 镧系 DFT 需 ECP + 相对论，参数选择本身是个研究问题
4. **P01 的 CORE 池里已有现成计算工作**可引用
   （如 `10.1039/d4sc05061d` 的 metadynamics、`10.1021/jacs.6c04301` 的 HT-DFT）

**⇒ 若要做计算，优先复用已发表结果，而不是自己跑 DFT。**

## Q7 最有潜力的两个创新假设是什么？

**见 `outputs/p01/RESEARCH_GAP_AUDIT.md`、`NOVELTY_ASSESSMENT.md`。
Lead 从 P01 的证据里独立判断如下：**

**H-A：条件依赖的选择性反转（G1）**

- **可证伪预测**：同一配体在 pH 变化 ≥3 个单位时，相邻轻稀土的萃取序会反转
- **否定条件**：若 5 个配体 × 5 个 pH × 14 金属中，**零个**出现序反转 ⇒ 假设被否证
- **为什么有潜力**：P02 实测发现 D01 与 R06 在 Er/Ho 上**符号相反**
  （+0.50 vs +0.02），Tb/Dy 差 19 倍 —— **这本身可能不是数据错误，而是条件效应**

**H-B：同条件配对 vs 独立预测的精度差（G3）**

- **可证伪预测**：同条件配对的 α 预测精度显著高于「两次独立 D 预测再相减」
- **否定条件**：若两者精度差 < 10%，则该假设无价值
- **为什么有潜力**：P01 深审的 51 篇里只有 22 篇报告了 D 值/分离因子，
  **说明同条件配对是稀缺资源**——若它确实更准，那「如何获得更多配对数据」就是核心问题

## Q8 下一轮任务的资源需求？

| 项 | 需求 |
|---|---|
| **P04 数据收集** | 51 篇全文的逐篇精读（非正则抽取）；预计需 3–5 轮 |
| **P05 清洗** | 依赖 P04 的产出；主要是单位统一与删失处理 |
| **计算资源** | **无需**（P04/P05 纯数据工作） |
| **API 调用** | Europe PMC 全文获取（免费）；**无付费墙需求** |
| **环境依赖** | 现有 numpy/pandas/openpyxl 足够；**P06 需 scipy（缺失）** |
| **人工介入点** | ①决定是否接受 `frozen=false` ②决定是否补阳性对照 ③P03 Schema 是否够用 |

---

## 总结

**P00–P03 四阶段全部完成，但有两个未达标项（P02 的条件覆盖与阳性对照）。**

**下一阶段（P04）可以开始，前提是接受「无阳性对照」这个限制。**

**若必须要有阳性对照**，需先做一件事：从 P01 的 206 篇 CORE 中
筛出报告 α≥10 的有机磷体系。这是唯一能在现有渠道内完成的补救。
""")

    with open(os.path.join(OUT, "PHASE_0_1_RECOMMENDATION.md"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write("".join(R))
    print("PHASE_0_1_RECOMMENDATION.md")

    # ---------------- BLOCKERS ----------------
    B = ["""# PHASE 0–1 BLOCKERS

> 每一条都写明：**是什么、为什么挡着、需要什么才能解开。**

## 口径卡

```
1. 量      ：阻塞项
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数
5. 来源    ：P00–P03 各阶段
6. 独立 n  ：1 项 = 1 条
7. 阈值    ：无法在本项目资源内解决
```

---

## 一、硬阻塞（需外部条件）

### B-1 温度与相比列缺失（D01/MARIS）

- **现象**：`ree_lgD_pH_data_clean.csv` 的 10 列里**没有温度列、没有相比列**
- **性质**：**数据源结构性缺失**，不是下载不全、不是解析失败
- **后果**：D01 的所有配对只能到 `APPROX_condition` 级，不能称「严格同条件」
- **解开方式**：回原始论文逐篇找（但 D01 的 `source_ref` 是图号如 `Fig1_Ce_EHEHPA`，
  不是 DOI ⇒ **追溯路径不通**）
- **结论**：**本项目内无解**

### B-2 无阳性对照体系

- **现象**：R06 全为酰胺类，12 个金属对的 ΔlogD 中位普遍 |Δ| < 0.3
- **后果**：无法验证「方法能识别易分体系」——只能验证「能识别难分体系的细微差别」
- **解开方式**：从 P01 的 206 篇 CORE 中找报告 α≥10 的有机磷体系
- **结论**：**可能可解，但需额外一轮检索与筛选**

### B-3 商业萃取剂无确定结构

- **现象**：Cyanex 272/572/923 是 `PROPRIETARY_BLEND`；D2EHPA/PC88A 是 `ISOMER_MIXTURE`
- **后果**：P07 的分子描述符只能对 TBP 与结构明确的酰胺计算
- **解开方式**：若厂商公布组成；或改用模型化合物代表
- **结论**：**本项目内无解**（不虚构 SMILES 是硬纪律）

### B-4 环境缺关键计算依赖

| 包 | 影响阶段 |
|---|---|
| `rdkit` | **P07 完全阻塞**、P10 候选生成 |
| `scipy` | P06 平衡求解器 |
| `sklearn` | P09 基线模型 |
| `pyscf` / `ase` | P08 量子化学 |

- **解开方式**：安装；或改用 stdlib 手写实现（代价大）
- **结论**：**可控，但需决策**

---

## 二、软阻塞（可绕过，但降低质量）

### B-5 数据集 DOI 级重叠审计只能部分完成

- **现象**：MARIS 不提供源 DOI 清单；R08/R09 付费墙
- **后果**：无法回答「三个数据集能否互为独立验证集」
- **可行部分**：R07 的 45 个来源 DOI 已提取
- **结论**：**P01 PROMPT 的这一项只能标 PARTIAL**

### B-6 公式推导未验证

- **现象**：448 条公式片段，**零条有审计状态**
- **原因**：无 sympy，且推导正确性需领域判断，不能自动判
- **后果**：`theory/` 下的热力学公式全部 `UNVERIFIED`
- **解开方式**：人工或独立 Agent 逐条推导
- **结论**：**P06 的前置条件，但可并行处理**

### B-7 远端 Git 不同步

- **现象**：`git fetch` 失败（`github.com:443` 连接重置），`origin/main` 取不到
- **后果**：无法用 git 核对远端，只能用 GitHub API
- **结论**：**环境限制，记录在案**

---

## 三、计数

| 类别 | 数量 |
|---|---:|
| 硬阻塞 | **4** |
| 软阻塞 | **3** |
| 合计 | **7** |

**其中「本项目内无解」的 2 项**：B-1（温度/相比）、B-3（商业萃取剂结构）。
**这两项必须在后续所有结论里作为前提声明。**
"""]

    with open(os.path.join(OUT, "PHASE_0_1_BLOCKERS.md"), "w",
              encoding="utf-8", newline="\n") as fh:
        fh.write("".join(B))
    print("PHASE_0_1_BLOCKERS.md")

    for f in ["PHASE_0_1_COMPLETION_REPORT.md", "PHASE_0_1_RECOMMENDATION.md",
              "PHASE_0_1_BLOCKERS.md"]:
        p = os.path.join(OUT, f)
        print(f"  {f:42} {os.path.getsize(p):>7} B")


if __name__ == "__main__":
    main()
