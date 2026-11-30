# Repository Cleanup Plan

**Date:** 2026-11-30  
**Status:** PROPOSAL — 未经用户批准，不执行任何移动或删除

---

## 执行摘要

扫描发现以下**需要用户决策**的候选文件：
- **ARCHIVE**: 1 个（`EXPERIMENT_MATRIX_v2.csv` — 部分写入的 DoE 尝试）
- **DELETE**: 3 个（提取失败的图像文件、空表、pdftotext 页眉输出）
- **UNSURE**: 1 个（`C218_PROGRESS_SUMMARY.md` — 内容已恢复，建议保留）

**建议操作顺序**: 先 ARCHIVE `EXPERIMENT_MATRIX_v2.csv`，再评估 DELETE 候选，最后确认 `C218_PROGRESS_SUMMARY.md` 状态。

---

## 扫描结果表

| 路径 | 大小 | mtime | 问题 | 建议 | 理由 |
|------|------|-------|------|------|------|
| `outputs/c218/_deprecated/EXPERIMENT_MATRIX_v2.csv` | 2005 B | 2026-11-30 23:10 | **部分写入**：仅 13 行（表头+12 示例），权威版本为 `EXPERIMENT_MATRIX.csv`（361 行） | **ARCHIVE** → `_deprecated/` | DoE 部分写入尝试，已废弃 |
| `outputs/c218/fulltext/art32_img1.jpg` | 17066 B | 2026-11-30 21:30 | **提取失败**：从 PDF 提取的 JPEG 截断/损坏（17 KB，正常应 >100 KB） | **DELETE** | 无法解码，无保留价值 |
| `outputs/c218/fulltext/scielo_art32.txt` | 357 B | 2026-11-30 21:30 | **pdftotext 页眉输出**：扫描件 PDF 无文本层，仅提取到页眉 | **DELETE** | 内容为空（仅页眉），已记录在 `T2-C1_basualto2013_alternative_sources.md` |
| `outputs/p04/tables/PMC13261875_tables.txt` | 0 B | 2026-11-30 16:56 | **零字节文件** | **DELETE** | 空文件，无保留价值 |
| `outputs/p04/tables/PMC13629374_tables.txt` | 0 B | 2026-11-30 16:56 | **零字节文件** | **DELETE** | 空文件，无保留价值 |
| `outputs/p04/tables/PMC13725688_sentences.txt` | 0 B | 2026-11-30 16:56 | **零字节文件** | **DELETE** | 空文件，无保留价值 |
| `outputs/p04/tables/PMC13725688_tables.txt` | 0 B | 2026-11-30 16:56 | **零字节文件** | **DELETE** | 空文件，无保留价值 |
| `outputs/p04/fulltext/pmc13756713.xml` | 120691 B | 2026-11-30 18:02 | **大小写不一致**：应为 `PMC13756713.xml`（大写 PMC） | **ARCHIVE** 或 **RENAME** | 命名不规范，但内容完整 |
| `outputs/c218/C218_PROGRESS_SUMMARY.md` | 1645 B | 2026-11-30 21:06 | **曾被覆盖**（原 8476 B → 1645 B → 1538 B → 1645 B） | **UNSURE** → 详见下文 | 内容已恢复，但需确认是否完整 |

---

## 详细分析

### 1. EXPERIMENT_MATRIX_v2.csv（建议 ARCHIVE）

**文件状态：**
- 大小：2005 B（13 行）
- 对比：主版本 `EXPERIMENT_MATRIX.csv` 为 66093 B（361 行）
- mtime：2026-11-30 23:10

**问题：**
这是 DoE 设计的**部分写入尝试**，内容不完整（仅表头 + 12 行示例数据）。根据 zip 提供的判据，这属于「doe 的部分写入尝试」。

**建议：**
```bash
# 移动至废弃目录
mkdir -p outputs/c218/_deprecated/
mv outputs/c218/_deprecated/EXPERIMENT_MATRIX_v2.csv outputs/c218/_deprecated/
```

**理由：**
- 非权威版本
- 已有完整版本 `EXPERIMENT_MATRIX.csv`
- 保留审计痕迹（移动到 `_deprecated/` 而非删除）

---

### 2. art32_img1.jpg（建议 DELETE）

**文件状态：**
- 大小：17066 B（17 KB）
- 类型：JPEG image data
- 来源：从 `scielo_art32.pdf` 提取的图像

**问题：**
用户报告此文件为「提取失败截断的 JPEG（17 KB，无法解码）」。正常 PDF 页面图像应 >100 KB。

**建议：**
```bash
rm outputs/c218/fulltext/art32_img1.jpg
```

**理由：**
- 文件已损坏/截断
- 无法用于任何分析
- 原始 PDF（`scielo_art32.pdf`，4.3 MB）仍保留

---

### 3. scielo_art32.txt（建议 DELETE）

**文件状态：**
- 大小：357 B
- 类型：ISO-8859 text
- 来源：`pdftotext -layout scielo_art32.pdf` 输出

**问题：**
扫描件 PDF 无文本层，`pdftotext` 仅提取到页眉（页码、期刊名等），无实质内容。

**建议：**
```bash
rm outputs/c218/fulltext/scielo_art32.txt
```

**理由：**
- 内容为空（仅页眉）
- 状态已在 `T2-C1_basualto2013_alternative_sources.md` 中记录
- 原始 PDF 仍保留

---

### 4. 零字节文件（建议 DELETE）

**文件列表：**
- `outputs/p04/tables/PMC13261875_tables.txt` (0 B)
- `outputs/p04/tables/PMC13629374_tables.txt` (0 B)
- `outputs/p04/tables/PMC13725688_sentences.txt` (0 B)
- `outputs/p04/tables/PMC13725688_tables.txt` (0 B)

**建议：**
```bash
rm outputs/p04/tables/PMC13261875_tables.txt
rm outputs/p04/tables/PMC13629374_tables.txt
rm outputs/p04/tables/PMC13725688_sentences.txt
rm outputs/p04/tables/PMC13725688_tables.txt
```

**理由：**
- 无内容，无保留价值
- 提取失败记录已在其他日志中

---

### 5. pmc13756713.xml（建议 ARCHIVE 或 RENAME）

**文件状态：**
- 大小：120691 B（内容完整）
- 路径：`outputs/p04/fulltext/pmc13756713.xml`（小写 pmc）

**问题：**
命名不规范。其他 PMC 文件均为大写 `PMCxxxx.xml`。

**建议选项：**
```bash
# 选项 A: 重命名
mv outputs/p04/fulltext/pmc13756713.xml outputs/p04/fulltext/PMC13756713.xml

# 选项 B: 归档（如果不确定是否重复）
mkdir -p outputs/p04/_deprecated/
mv outputs/p04/fulltext/pmc13756713.xml outputs/p04/_deprecated/
```

**检查：**
需确认是否存在 `PMC13756713.xml`（大写）。若存在，则小写版本为重复，应 DELETE；若不存在，应 RENAME。

---

### 6. C218_PROGRESS_SUMMARY.md（UNSURE — 需用户判断）

**文件状态：**
- 当前大小：1645 B
- mtime：2026-11-30 21:06
- 覆盖历史：8476 → 1645 → 1538 → 1645 B

**内容检查：**
当前内容共 35 行，包含：
- 标题和关键发现声明
- Cyanex 272/302/301 系列表格
- 二酰胺系列化学不可行的结论
- 建议采用 Cyanex 系列的说明

**完整性评估：**
- 内容**看似完整**，涵盖了主要结论
- 但用户提示「被覆盖过 3 次」，可能存在内容丢失
- 原 8476 B 版本可能包含更多细节（如详细检索过程、候选列表等）

**建议：**
1. **若当前内容满足需求**：KEEP（标记为最终版本）
2. **若需恢复早期版本**：从 git 历史恢复 commit `33952f01` 之前的版本

```bash
# 检查 git 历史
git log --oneline -- outputs/c218/C218_PROGRESS_SUMMARY.md

# 恢复早期版本（若需要）
git show 33952f01^:outputs/c218/C218_PROGRESS_SUMMARY.md > outputs/c218/C218_PROGRESS_SUMMARY_v1.md
```

**当前建议：** KEEP，但建议在文件头部添加注释说明覆盖历史。

---

## 汇总统计

| 类别 | 数量 | 操作 |
|------|------|------|
| **KEEP** | 1 | `C218_PROGRESS_SUMMARY.md`（建议添加注释说明覆盖历史） |
| **ARCHIVE** | 1 | `EXPERIMENT_MATRIX_v2.csv` → `_deprecated/` |
| **DELETE** | 6 | `art32_img1.jpg`, `scielo_art32.txt`, 4 个零字节表文件 |
| **UNSURE/需检查** | 1 | `pmc13756713.xml`（需确认是否重复） |

---

## 执行建议

### 阶段 1：可立即执行（低风险）

```bash
# ARCHIVE 部分写入文件
mkdir -p outputs/c218/_deprecated/
mv outputs/c218/_deprecated/EXPERIMENT_MATRIX_v2.csv outputs/c218/_deprecated/

# DELETE 损坏/空文件
rm outputs/c218/fulltext/art32_img1.jpg
rm outputs/c218/fulltext/scielo_art32.txt
rm outputs/p04/tables/PMC13261875_tables.txt
rm outputs/p04/tables/PMC13629374_tables.txt
rm outputs/p04/tables/PMC13725688_sentences.txt
rm outputs/p04/tables/PMC13725688_tables.txt
```

### 阶段 2：需用户批准

1. **检查 `pmc13756713.xml`**：
   - 是否存在 `PMC13756713.xml`（大写）？
   - 若存在 → DELETE 小写版本
   - 若不存在 → RENAME 小写为大写

2. **确认 `C218_PROGRESS_SUMMARY.md` 状态**：
   - 当前 35 行内容是否足够？
   - 是否需要从 git 恢复早期版本？

---

## 附录：已知保留的审计痕迹

以下文件/目录**不应清理**，需保留：

| 路径 | 理由 |
|------|------|
| `outputs/c218/_csv_repair_backup/` | CSV 修复备份，审计痕迹 |
| `outputs/p01/_deprecated/` | 废弃数据版本，审计痕迹 |
| `outputs/p01/_deprecated_broken/` | 损坏数据版本，审计痕迹 |
| `outputs/p04/extract/_deprecated_raw/` | 原始提取尝试，审计痕迹 |
| `outputs/reviews/` | 所有审查记录，审计痕迹 |
| `outputs/p04/tables/` 中非零文件 | 有效提取的表数据 |

---

## 签署

**Lead Agent:** 2026-11-30  
**Status:** PROPOSAL — 等待用户批准执行
