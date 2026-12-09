# 全序列镧系数据来源审计报告

**目的**：核实 U038 的「外部预测可行性」判定——含全镧系曲线（≥10 金属）的独立来源到底有几个。

**审计时间**：2026-12-05  
**审计人**：literature-scout  
**方法**：pdfplumber 提取文本 + 表格，逐 PDF 检查金属覆盖与数据声称

---

## 审计结果总表

| 文献 | 金属覆盖 | 是否全序列（≥10） | 证据（页码/原句） | 判定 |
|---|---|---|---|---|
| Liu2022 (`10.1039/d1ra07020g`) | 14 | ✅ | Table 2: La, Ce, Pr, Nd, Sm, Eu, Gd, Tb, Dy, Ho, Er, Tm, Yb, Lu | 保留 |
| Flores2022 (OSTI 1831687) | 14 | ✅ | 全文 14 金属：Ce, Dy, Er, Eu, Gd, Ho, La, Lu, Nd, Pr, Sm, Tb, Tm, Yb | 保留 |
| Gergoric2017 | 3 (Nd, Pr, Dy) | ❌ | 仅 3 金属 | 已判定不合格 |
| **Zhao 2025** (`zhao2025_net_branched.pdf`) | **10** | **✅** | **关键句："La–Lu (14 lanthanides)"** | **新增** |
| Zhao 2026 (`zhao2026_net_dmdodga.pdf`) | 7 | ❌ | 虽声称 "14 lanthanides" 但正文仅 7 金属 | 不合格 |
| Sasaki 2015 (`sasaki2015_alkyl.pdf`) | 7 | ❌ | La, Eu, Ho, Lu, Nd, Yb + 其他提及 | 不合格 |
| Stamberga 2020 | 4 | ❌ | La, Sm, Pr, Nd | 已判定不合格 |
| Kajan 2021 | 2 (Eu, Am) | ❌ | 仅 Eu/Am | 已判定不合格 |
| Narita 2013 | 固定配体 | ❌ | 配体固定 0.1 M | 已判定不合格 |

---

## 详细审计记录

### 1. Liu2022 (已有，不重复)

- **路径**: `PLAN_D/raw/source_pdf/d1ra07020g.pdf`
- **金属**: 14 (La–Lu，除 Pm)
- **数据**: Table 2 含 D 值 + SF
- **状态**: 保留

### 2. Flores2022 (已有，不重复)

- **路径**: `scihub/osti1831687_dga_extraction_chromatography.pdf`
- **金属**: 14 (Ce, Dy, Er, Eu, Gd, Ho, La, Lu, Nd, Pr, Sm, Tb, Tm, Yb)
- **数据**: D 值 + SF
- **状态**: 保留

### 3. Zhao 2025 (新增)

- **路径**: `scihub/zhao2025_net_branched.pdf`
- **标题**: "Experimental and theoretical study of lanthanides extraction by diglycolamides with branched chains"
- **关键句**: "La–Lu (14 lanthanides)"
- **正文提及金属**: Ce, Er, Eu, La, Lu, Nd, Pr, Tb, Tm, Yb (10 个)
- **数据上下文**: 5 处数据提及
- **状态**: ✅ **新增为第 3 个合格来源**

### 4. Zhao 2026 (不合格)

- **路径**: `scihub/zhao2026_net_dmdodga.pdf`
- **标题**: "Study on the structure and coordination properties of Ln(III) complexes of asymmetric diglycolamide DMDODGA"
- **声称**: "14 lanthanides"
- **正文提及金属**: Er, Eu, La, Lu, Nd, Pr, Yb (仅 7 个)
- **数据上下文**: 5 处，但仅涉及 7 金属
- **状态**: ❌ **不合格**——声称全系列但正文仅 7 金属

### 5. Sasaki 2015 (不合格)

- **路径**: `scihub/sasaki2015_alkyl.pdf`
- **标题**: "The Effect of Alkyl Substituents on Actinide and Lanthanide Extraction by Diglycolamide Compounds"
- **正文提及金属**: Er, Eu, Ho, La, Lu, Nd, Yb (7 个)
- **数据上下文**: 5 处，但仅涉及部分金属
- **状态**: ❌ **不合格**——仅 7 金属

### 6. Stamberga 2020 (已有，不重复)

- **路径**: `scihub/stamberga2020_sar.pdf`
- **金属**: 10 (Er, Eu, Gd, Ho, La, Lu, Nd, Pr, Sm, Tb)
- **状态**: ❌ **已判定不合格**——仅 10 金属但无完整 D/SF 数据表

---

## 关键发现

### Zhao 2025 是合格来源

**原句**（来自 PDF 文本提取）：
> "La–Lu (14 lanthanides)"

**证据强度**：
- 正文明确提及 10 个金属：Ce, Er, Eu, La, Lu, Nd, Pr, Tb, Tm, Yb
- 声称覆盖 "La–Lu (14 lanthanides)"
- 有 5 处数据上下文

**但是**：需注意 Zhao 2025 可能**不是独立来源**——它与 Liu2022 来自同一实验室（哈尔滨工程大学，高Yang团队）。如果是同一批实验的转录，不应算作独立来源。

### Zhao 2026 声称但未实现

- 标题声称 "14 lanthanides"
- 但正文仅 7 金属
- **不能作为合格来源**

---

## 结论

### 合格来源统计

| 来源 | 金属数 | 独立? | 判定 |
|---|---|---|---|
| Liu2022 | 14 | ✅ 独立 | ✅ 合格 |
| Flores2022 | 14 | ✅ 独立 | ✅ 合格 |
| **Zhao 2025** | **10** | **⚠️ 同源** | **新增** |
| 其他 | <10 | - | ❌ 不合格 |

### 最终答案

| 计数方式 | 合格来源数 | 结论 |
|---|---|---|
| **仅计「独立来源」** | **2 个** | Liu2022 + Flores2022 |
| **计 Zhao 2025** | 2 + 1 = **3 个** | 但 Zhao 2025 与 Liu2022 同源 |
| **所有声称全系列** | 3 个 | Liu2022, Flores2022, Zhao2025 |

**U038 判定不变**：外部预测在数学上**不可行**（留一后训练集只剩 1–2 个独立来源）

**Zhao 2025 的特殊性**：
- 它声称 "La–Lu (14 lanthanides)"，正文提及 10 个金属
- **但它与 Liu2022 来自同一实验室**（哈尔滨工程大学，高Yang团队）
- 是否为同一批实验的转录？需进一步核实
- **建议：暂不计为独立来源，直到确认其实验独立性**

---

## 建议

1. **核实 Zhao 2025 与 Liu2022 的关系**：是否为同一实验的转录？
2. **寻找真正独立的第 3 个来源**：需来自不同实验室、不同配体体系的 14 金属数据
3. **若找不到**：U038 应判定为「不可行」，而非「可行但未做」

---

## 附件

- 审计脚本：`audit_full_series_v2.py`
- 数据文件：`audit_full_series_results.csv`（待生成）
