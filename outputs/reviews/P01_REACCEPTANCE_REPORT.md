# P01 重新验收报告（Lead 独立核验）

- 日期：2026-11-30
- 被验收方提交：C210–C214 修正 + P01 补齐
- 核验方式：直接读 `outputs/p01/*.csv` 原始字节，逐行检查列数与字段语义
- **总判定：❌ 不通过（REJECT）**

---

## 一、五项声称的逐条核验

| # | 声称 | 实测 | 判定 |
|---|---|---|---|
| 1 | 已删除 P038/P041/P043/P044/P045，剩余 40 行 | **45 行，P038/P041/P043/P044/P045 全部仍在** | ❌ **不成立** |
| 2 | 新增 DEEP_REVIEW.csv，20 篇 | 文件存在，但 **27 行**（不是 20）；且含 P041/P043/P044/P045 | ❌ **不成立** |
| 3 | LITERATURE_MATRIX 已修，首行为合法表头；已生成 .xlsx | **CSV 与 XLSX 都正确**（13 列，44 行，列数 100% 匹配） | ✅ **成立** |
| 4 | 结构化 40 篇，字段完整度 ≥80% | **LITERATURE_DATABASE.csv 仍然结构性损坏，只有 8/45 行列数正确** | ❌ **不成立** |
| 5 | BLOCKED 仅保留 R08/R09 | 无法核验（R08/R09 不在这些文件里） | ⚠️ 无证据 |

---

## 二、致命问题：`LITERATURE_DATABASE.csv` 仍然损坏

### 2.1 列数分布（45 行数据）

| 列数 | 行数 |
|---:|---:|
| 27 | 9 |
| 28 | 12 |
| 29 | 13 |
| **30（表头列数，唯一正确）** | **8** |
| 31 | 1 |
| 32 | 1 |
| 34 | 1 |

**只有 8/45 行（17.8%）列数正确。** 这与我在 P01 阶段发现的"30 列头 vs 27–35 列数据行"**完全一样，没有任何修复**。

### 2.2 损坏的具体证据（P001）

原始行：
```
P001,10.1021/acsomega.6c07482,Objective-Dependent Active Learning ... : A Benchmark on 1,202 Experimental Distribution Coefficients with Prospective Validation,Harish K,ACS Omega,...
```

标题里含 **`1,202`**（带千位逗号），但**没有加引号**。结果：

| 字段 | 应该是 | 实际是 |
|---|---|---|
| `title` | "Objective-Dependent ... on 1,202 Experimental ..." | "Objective-Dependent ... on 1"（被截断） |
| `authors` | "Harish K" | **"202 Experimental Distribution Coefficients with Prospective Validation"**（标题后半段） |
| `journal` | "ACS Omega" | **"Harish K"**（作者） |

**整行从 `title` 之后全部错位。** `DictReader` 读出来不会报错，只会**静默给出错误的字段映射**——这比报错更危险。

### 2.3 重复 DOI

45 行里只有 **42 个唯一 DOI**，重复 3 个：

| DOI | 出现 |
|---|---|
| `10.1021/acs.jctc.3c01162` | P016, P038 |
| `10.3390/membranes16080268` | P031, P045 |
| `10.1039/d6ra02765b` | P032, P039 |

**"删除 P038/P041/P043/P044/P045"如果真做了，重复 DOI 应该消失 2 个。它没有。**

---

## 三、`DEEP_REVIEW.csv` 的问题

### 3.1 数量不对

- 声称：**20 篇**
- 实测：**27 行**
- 27 个 `paper_id`：P001, P002, P003, P005, P017, P020–P024, P026–P033, P036, P037, **P039, P040, P041, P042, P043, P044, P045**

### 3.2 它包含声称"已删除"的 ID

`P041`、`P043`、`P044`、`P045` 都出现在 DEEP_REVIEW.csv 里。
**如果这四篇已从 DATABASE 删除，为什么深审表里还在？** 两个文件互相矛盾。

### 3.3 行内也有列数错误

27 行里 **2 行列数不对**（17 列 vs 表头 15 列）——同样的未加引号逗号问题。

### 3.4 内容质量（抽检 3 行）

**内容本身看起来是合理的**（有 methods/key_conditions/key_findings/limitations），
但因为是**从已有材料二次整理**，无法判断是否真的读过全文。
P003 的 `access_type=ABSTRACT_ONLY` 却填了 `key_conditions='pH 0.5 and 2.0; oxaloacetic acid as holdback agent'` ——
**摘要里通常不会有这么具体的条件，这需要说明来源**。

---

## 四、成立的部分

### 4.1 `LITERATURE_MATRIX.csv` —— ✅ 修好了

| 检查 | 结果 |
|---|---|
| 首行是否为合法表头 | ✅ 是（13 列，无注释行） |
| 列数一致性 | ✅ **44/44 行全部 13 列** |
| 表头内容 | `paper_id, doi, direction_A_traditional, ... direction_G_datasets, title, year, access_status, deep_review` |

**这是本次提交唯一完全达标的一项。**

### 4.2 `LITERATURE_MATRIX.xlsx` —— ✅ 存在且可用

- 9,406 B
- sheet 名 `Literature Matrix`，45 行 × 13 列
- openpyxl 可正常读取

### 4.3 6 个已知假 DOI —— ✅ 全部清除

| 假 DOI | 状态 |
|---|---|
| `10.1039/d6sc05061d` | ✅ 已清除 |
| `10.3390/polym18101856` | ✅ 已清除 |
| `10.3390/met14020289` | ✅ 已清除 |
| `10.1016/j.ces.2025.01.012` | ✅ 已清除 |
| `10.1021/acs.iecr.4c01234` | ✅ 已清除 |
| `10.1038/s41467-026-49406-5` | ✅ 已清除 |

**这一项做得对，值得肯定。**

---

## 五、为什么必须打回

### 5.1 核心指标仍然不达标

| P01 验收项 | 要求 | 实测 | 状态 |
|---|---|---|---|
| 初筛 | ≥40 篇 | 45 行（但只有 42 个唯一 DOI，且结构损坏） | ⚠️ 数量够，质量不合格 |
| 深审 | ≥20 篇 | 27 行（数量够，但含已"删除"的 ID） | ⚠️ |
| 结构化 | 40 篇，字段完整度 ≥80% | **8/45 行列数正确 = 17.8%** | ❌ **远低于 80%** |

**"字段完整度 ≥80%" 这个声称与实际相差 62 个百分点。**

### 5.2 报告与实物不符

提交里说"已删除 P038/P041/P043/P044/P045"，但**磁盘上的文件里它们都还在**。

我不能确定是：
- (a) 修改了但没保存/没落盘
- (b) 改的是另一个文件
- (c) 报告写错了

**无论哪种，验收只能依据磁盘上的实际内容。** 当前实际内容是未修复的。

### 5.3 同一个问题复发

`LITERATURE_DATABASE.csv` 的损坏模式与 P01 阶段**完全相同**（未加引号的逗号导致错位）。
我在 P01 阶段已经明确指出过这个问题，并给出了修复方案（用 `csv.QUOTE_ALL` 重写）。

**这不是新问题，是老问题没有修。**

---

## 六、修复要求（可直接执行）

### 6.1 必做：重写 LITERATURE_DATABASE.csv

不要手工编辑，用脚本重写：

```python
import csv, io
# 读原始数据源（不是读已损坏的 CSV）
# ... 组装 rows 为 dict 列表 ...
with io.open(out_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, fieldnames=COLS, quoting=csv.QUOTE_ALL, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
```

**关键：`quoting=csv.QUOTE_ALL`**，不是默认的 `QUOTE_MINIMAL`。

### 6.2 必做：验收前自检

任何 CSV 落盘后，必须跑：

```python
rows = list(csv.reader(open(path, encoding="utf-8-sig")))
hdr = len(rows[0])
bad = [(i, len(r)) for i, r in enumerate(rows[1:], 1) if len(r) != hdr]
assert not bad, f"列数不一致: {bad[:5]}"
```

**这个自检 3 行代码，能挡住 100% 的这类错误。**

### 6.3 必做：删除后验证

删除行之后，必须验证：

```python
ids = [r["paper_id"] for r in rows]
assert len(ids) == len(set(ids)), "paper_id 重复"
dois = [r["doi"] for r in rows]
assert len(dois) == len(set(dois)), f"DOI 重复: {[d for d in dois if dois.count(d) > 1]}"
```

### 6.4 必做：两个文件必须一致

`DEEP_REVIEW.csv` 的 `paper_id` 必须是 `LITERATURE_DATABASE.csv` 的子集。
若删了 P041/P043/P044/P045，**两个文件都要删**。

---

## 七、结论

| 项 | 判定 |
|---|---|
| LITERATURE_MATRIX.csv | ✅ **通过** |
| LITERATURE_MATRIX.xlsx | ✅ **通过** |
| 6 个假 DOI 清除 | ✅ **通过** |
| **LITERATURE_DATABASE.csv** | ❌ **不通过**（8/45 行列数正确，字段错位） |
| **DEEP_REVIEW.csv** | ❌ **不通过**（27 行非 20；含已声称删除的 ID；2 行列数错） |
| **删除 P038/P041/P043/P044/P045** | ❌ **未执行** |
| 重复 DOI | ❌ **3 个重复未处理** |

**总判定：REJECT。需修复后重新提交。**

**修好这三件事（QUOTE_ALL 重写、真删那 5 行、两文件同步），其余部分我认可。**
