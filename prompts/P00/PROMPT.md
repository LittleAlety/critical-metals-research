# P00 执行 Prompt：仓库审计与项目基线冻结

> **你正在执行 Master Research Plan v1.0 的 P00 阶段。**
> 唯一目标是：**确认这个仓库现在究竟有什么**，并把基线冻结下来。
> **不写新研究内容。不做新分析。不美化任何东西。**

---

## 0. 硬性约束（违反即视为任务失败）

1. **不得假装读过任何文件。** 每个结论必须指向具体路径与行号或字段。
2. **不得覆盖、重写、删除任何现有文件。** P00 只做**读取**与**新建 `outputs/p00/`**。
3. **不得把「找不到」写成「不存在」。** 无法访问一律标 `BLOCKED` 并附原因。
4. **不得把模拟数据、教学示例、模型估算标为实验数据。**
5. **不得为了让报告好看而省略缺陷。** 本阶段的价值主要来自**发现仓库的毛病**。
6. 若依赖缺失（如无 rdkit / scipy），**记录缺失清单与后果，不得假装已计算**。

---

## 1. 输入

- 当前仓库根目录（本地 clone 或工作目录）
- 上一版本存在的 `MANIFEST.sha256`（若存在，先验证再审计）

---

## 2. 任务清单（按序执行，不得跳步）

### Task 00-01 · Git 与工程文件审计

逐项记录：

| 检查项 | 要记录什么 |
|---|---|
| 仓库地址 / remote | URL、协议 |
| 默认分支 | 名称 |
| 当前 HEAD | commit hash + 日期 + 消息首行 |
| 最近 20 次提交 | hash / 日期 / 首行 |
| 分支列表 | 全部 |
| 未提交修改 | `git status --short` 原文 |
| README | 存在？行数？是否描述当前状态？ |
| LICENSE | 存在？类型？ |
| `.gitignore` | 存在？忽略了什么？**是否排除了 raw 数据** |
| requirements / environment | 存在？内容？可复现性判断 |
| GitHub Actions | 有无？ |
| 已有测试 | 有无？能跑吗？ |

**若 `git` 不可用或仓库损坏**：记录错误原文，标 `BLOCKED_GIT`，继续用手工方式做 00-02~00-04。

### Task 00-02 · 知识库盘点

对**每一个** Markdown 文件建立一行记录（CSV）：

```
path,lines,main_topics,has_formula,has_reference_list,has_worked_example,
duplicate_of,needs_revision,audit_status
```

- `has_formula`：是否含数学公式（`$$` 或 LaTeX 行内）
- `has_reference_list`：是否有参考文献段
- `has_worked_example`：是否有可复算的数值示例
- `duplicate_of`：与哪个文件重复（无则空）
- `needs_revision`：`YES` / `NO` / `UNKNOWN`
- `audit_status`：`AUDITED` / `UNAUDITED`

**重点核对** `knowledge/` 下与配位化学、热力学、溶液物种平衡、萃取平衡、DFT、MD、机器学习、数据集、文献清单相关的文件。

### Task 00-03 · 公式审计

**枚举**所有出现在 `.md` 中的公式（`$$...$$` 与 `$...$`）。对每个公式给出：

```
formula_id, file, line, latex, derivation_ok, physical_meaning_ok,
variables_defined, units_consistent, standard_state_defined,
applicability_stated, double_counting_risk, numeric_example, status
```

- `status` ∈ `VERIFIED` / `PARTIALLY_VERIFIED` / `UNVERIFIED` / `INVALID`
- **只给 `UNVERIFIED` 时不得暗示它正确**
- **特别注意「重复计算自由能」**：如某处已含溶剂化修正，另一处再加一次

`VERIFIED` 的门槛：**自己独立推一遍，或写一个数值样例并通过**。
（环境里没有 `sympy` 就用 numpy/手算，并在报告中注明所用方式。）

### Task 00-04 · 数据审计

扫描所有数据文件：`.csv .tsv .json .xlsx .xls .sdf .mol .cif .xyz .out .log .zip`

对每个文件：

```
path,bytes,format,rows_or_records,declared_type,actual_type,
source_ref,has_provenance,redistributable,notes
```

- `declared_type` / `actual_type` ∈ `RAW_EXPERIMENT` / `PAPER_EXTRACTED` / `COMPUTED` / `TEACHING_EXAMPLE` / `SIMULATED` / `DERIVED` / `UNKNOWN`
- **`declared_type != actual_type` 一律记为缺陷**
- `has_provenance`：能否指到具体论文/DOI/页码
- `redistributable`：`YES` / `NO` / `UNKNOWN`（涉及第三方版权时 `NO` 或 `UNKNOWN`）

**对 `datasets/raw/` 下的第三方文件**：只登记，**不做内容再分发**。

---

## 3. 输出文件（全部新建在 `outputs/p00/`）

### `REPOSITORY_AUDIT.md`
含：Git 信息表、工程文件检查表、**发现的问题清单（按严重度排序）**、`BLOCKED` 项列表。

### `KNOWLEDGE_INVENTORY.csv`
字段见 Task 00-02。

### `FORMULA_AUDIT.md`
- 汇总表（每个公式一行）
- **逐条说明**：每个 `INVALID` / `PARTIALLY_VERIFIED` 具体错在哪
- 统计：各状态计数

### `DATA_INVENTORY.csv`
字段见 Task 00-04。

### `DEPENDENCY_AUDIT.md`
- 脚本用到的第三方包清单（从 import 语句提取）
- 环境实际可用的包与版本
- **缺失清单 + 对哪些脚本/结论有影响**

### `BASELINE_MANIFEST.json`
```json
{
  "phase": "P00",
  "timestamp_utc": "...",
  "git_head": "...",
  "git_tag": "p00-baseline",
  "file_count": 0,
  "total_bytes": 0,
  "manifest_sha256": "...",
  "blocked_items": [],
  "known_defects": []
}
```

---

## 4. 验收清单（逐项打勾，缺一不得声称完成）

- [ ] 所有**可访问**文件均已索引（给出文件总数，与 `git ls-files` 或 `glob` 计数一致）
- [ ] 原始文件**零修改**（用 `git status` 证明，或提供修改前后哈希）
- [ ] 每种数据都有 `actual_type` 分类
- [ ] 每个公式有独立 `status`
- [ ] 缺失依赖已列出且说明了后果
- [ ] `BLOCKED` 项有具体原因，不是「没找到」
- [ ] `BASELINE_MANIFEST.json` 可被下一个阶段机器读取
- [ ] **至少列出 3 个仓库真实缺陷**（若一个都没有，说明审计不够深）

---

## 5. 失败预案

| 情形 | 处置 |
|---|---|
| `git` 命令失败 | 记录 stderr 原文；改用手工文件树审计；标 `BLOCKED_GIT` |
| 文件编码无法解码 | 记录编码猜测与字节数；标 `UNREADABLE`；不猜内容 |
| xlsx/pdf 无法解析 | 记录文件大小与魔数（前 8 字节 hex）；标 `UNPARSABLE` |
| 公式太多无法逐个审计 | **按重要性抽样但明确标注抽样比例**，不得声称全审 |
| 环境缺包 | 记录；改用 stdlib 等价实现；在报告中注明精度影响 |

---

## 6. 完成后必须回答的三个问题（写在 `REPOSITORY_AUDIT.md` 末尾）

1. **这个仓库现在最严重的三个问题是什么？**
2. **哪些现有结论是建立在未审计的公式或数据上的？**
3. **进入 P01 之前，必须先修什么？**

---

## 7. 禁止事项

- ❌ 写新的研究分析
- ❌ 修改 `knowledge/`、`reports/`、`datasets/` 下任何现有文件
- ❌ 用「大概」「应该」「可能是」替代具体路径与数字
- ❌ 把审计写成自我表扬
