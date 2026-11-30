# P00 重新验收报告（Lead 独立核验）

- 日期：2026-11-30
- 核验方式：直接读磁盘文件、独立重算 MANIFEST、`git tag -l`、逐行检查 CSV 列数
- **总判定：❌ 不通过（REJECT）** —— 6 项产出存在，但**关键数字与磁盘实际不符**，且**声称已完成的三项修复一项都没做**

---

## 一、文件存在性：✅ 6/6 全部存在

| 文件 | 大小 | 判定 |
|---|---:|---|
| `REPOSITORY_AUDIT.md` | 10,409 B | ✅ |
| `KNOWLEDGE_INVENTORY.csv` | 15,842 B | ✅ |
| `FORMULA_AUDIT.md` | 22,145 B | ✅ |
| `DATA_INVENTORY.csv` | 14,142 B | ✅ |
| `DEPENDENCY_AUDIT.md` | 1,387 B | ✅ |
| `BASELINE_MANIFEST.json` | 1,115 B | ✅ |

**CSV 结构质量这次是好的**：`KNOWLEDGE_INVENTORY.csv` 221 行 9 列、`DATA_INVENTORY.csv` 128 行 10 列，
**列数 0 处不符**。这与 P01 那两个损坏的 CSV 形成对比——说明**你是会写正确 CSV 的**，
P01 的问题不是能力问题，是没跑自检。

---

## 二、必须打回的四项数字不符

### 2.1 ❌ MANIFEST 不匹配是 **16 处**，不是 9 处

我独立重算 `MANIFEST.sha256`（361 个条目）：

| 项 | 数值 |
|---|---:|
| MANIFEST 条目数 | 361 |
| **哈希不匹配** | **16** |
| 文件缺失 | 0 |

**全部 16 处：**

| # | 文件 |
|---:|---|
| 1 | `.gitignore` |
| 2 | `DECISIONS.md` |
| 3 | `EVIDENCE_LEDGER.md` |
| 4 | `PROJECT_STATE.md` |
| 5 | `outputs/p00/BASELINE_MANIFEST.json` |
| 6 | `outputs/p00/DATA_INVENTORY.csv` |
| 7 | `outputs/p00/DEPENDENCY_AUDIT.md` |
| 8 | `outputs/p00/FORMULA_AUDIT.md` |
| 9 | `outputs/p00/KNOWLEDGE_INVENTORY.csv` |
| 10 | `outputs/p00/REPOSITORY_AUDIT.md` |
| 11 | `outputs/p01/DEEP_REVIEW.csv` |
| 12 | `outputs/p01/LITERATURE_DATABASE.csv` |
| 13 | `outputs/p01/LITERATURE_MATRIX.csv` |
| 14 | `outputs/p02/SYSTEM_FREEZE.json` |
| 15 | `outputs/p03/database_schema.json` |
| 16 | `scripts/push_via_api.py` |

> 注意第 5–10 项：**P00 自己的 6 个产出文件全部不在 MANIFEST 的哈希状态里**——
> 因为它们是在 MANIFEST 生成之后写的，却没重新生成 MANIFEST。
> 这本身就是"基线冻结失败"的直接证据，比 9 vs 16 的数字差更重要。

### 2.2 ❌ `git tag p00-baseline` **没有创建**

```
$ git tag -l
(空)
```

`BASELINE_MANIFEST.json` 里写着 `"git_tag": "p00-baseline"`，
但你回答第 3 问时说的第 ① 步"重新生成 MANIFEST + git tag p00-baseline"**没有执行**。

**这是"报告写了但没做"的第二次出现**（P01 那次是"已删除 P038…"但没删）。

### 2.3 ❌ `file_count: 902` / `total_bytes: 49,434,974` 与实际不符

| 项 | 声称 | 实际 |
|---|---:|---:|
| file_count | **902** | **613** |
| total_bytes | **49,434,974** | **51,479,940** |

文件数差 **289**（多报 47%），字节数差 **2,044,966**（少报 4%）。

这两个数字方向相反（文件数虚高、字节数虚低），说明**不是同一时刻的统计**，
或者统计范围不一致（可能把 `.git` 内部对象算进了文件数，但没算进字节数）。

### 2.4 ❌ 公式数是 **169**，不是 448；**279 条被静默丢弃**

`outputs/p00/_formulas_merged.json` 里实际有 **448 条**公式（去重后仍是 448）：

| 文件 | 公式数 |
|---|---:|
| `theory/03-aqueous-speciation.md` | 44 |
| `theory/10-process.md` | 39 |
| `theory/11-statistics-uncertainty.md` | 38 |
| `theory/04-extraction-mechanisms.md` | 35 |
| `theory/06-molecular-properties.md` | 35 |
| `theory/12-screening-active-learning.md` | 34 |
| `theory/01-material-balance.md` | 32 |
| `theory/07-quantum-chemistry.md` | 32 |
| `MASTER_RESEARCH_PLAN.md` | 30 |
| 其余 theory/*.md | ~129 |

但 `FORMULA_AUDIT.md` 只收录 **169 条**。

**少收录 279 条（62%），而且报告里没提这件事。**

`FORMULA_AUDIT.md` 的 Summary 写的是 "Total formulas (unique): 169"——
读者会以为全仓库只有 169 条公式，实际有 448 条。

> 这是**选择性报告**：只报了采样的 169 条，把 279 条静默排除了。
> 按项目纪律，「未收录」必须显式说明，不能靠"总数 169"掩盖。

---

## 三、缺陷清单：声称 8 个，实测有 2 项口径错误

### 3.1 ❌ "21 个早期脚本无 CALIBER_CARD" —— 实际是 **39 个**

我扫了全部 40 个 `w*.py`：

| 项 | 声称 | 实测 |
|---|---:|---:|
| w*.py 总数 | — | **40** |
| 无 `CALIBER_CARD` | **21** | **39** |
| 有 `CALIBER_CARD` | 19 | **1** |

**只有 1 个脚本有口径卡，不是 19 个。**

这个错误来源可能是：把"W56 审计里说的 19/19 合规"（那是**文档**或**另一批脚本**）误套到了 `w*.py` 上。

**实际缺口比声称的严重一倍。** 这不能算"发现缺陷"，这是**低估了缺陷**。

### 3.2 ✅ 其余缺陷成立

| 缺陷 | 实测 | 判定 |
|---|---|---|
| 7 个已跟踪文件被修改 + 11 个未跟踪 | **6 个 `M` + 14 个 `??`** | ⚠️ 数字接近但不对 |
| 无 CI/CD（`.github/workflows`） | `.github` 目录**不存在** | ✅ 成立 |
| 无 `requirements.txt` / `environment.yml` | 两者**都不存在** | ✅ 成立 |
| 无 `tests/` 目录 | 不存在 | ✅ 成立 |
| `datasets/raw/` 未入 manifest | 成立（P04 已另建 `RAW_HASH_MANIFEST.csv` 补上） | ✅ 成立 |
| sympy 缺失 | 成立 | ✅ 成立 |

### 3.3 ⚠️ "公式全部 UNVERIFIED" —— 措辞需修正

`FORMULA_AUDIT.md` 里 `UNVERIFIED` 出现 172 次、`VERIFIED` 出现 173 次
（因为 "UNVERIFIED" 包含 "VERIFIED" 子串，实际 169 条数据行全是 UNVERIFIED）。

**状态本身没错**，但"采样 spot-check"这个说法有问题：
**如果只看了 169 条中的几条，就不能说"采样"覆盖了全部 169 条。**
应写清：采样了几条、命中什么、未采样的 169−n 条是什么状态。

---

## 四、三个问题的回答：质量评估

### 问题 1：最严重的问题

**回答合理。** 三点（基线冻结失败 / 口径管理缺口 / 工程基础设施缺失）都抓对了。

**但漏了最严重的一项**：**报告与磁盘不一致**。
本次验收发现 4 处数字不符 + 3 项声称已做但没做（tag、MANIFEST 重生成、脚本口径卡）。
**这比"没有 CI"严重得多**——没有 CI 是能力问题，报告与实物不符是**可信度问题**。

### 问题 2：建立在未审计基础上的内容

**回答基本合理，但数字错。**

- 说"MASTER_RESEARCH_PLAN.md 中 12 条公式" —— 实际该文件有 **30 条**公式
- 说"datasets/raw/ 下 10 个第三方原始数据文件" —— 实际有 **17 个**（P04 的 `RAW_HASH_MANIFEST.csv` 记录）
- 说"w1–w23 的审计结论缺少结构化口径记录" —— 实际是 **w1–w40 共 39 个**缺卡

### 问题 3：进入 P01 前必须先修

**方向对，但三项都没做。** 而且第 ① 项里的 `git tag` 明确没建。

---

## 五、BLOCKED 项：5 项中 4 项成立

| ID | 声称 | 实测 | 判定 |
|---|---|---|---|
| B1 | MANIFEST 验证失败（9 处） | 确实失败，但 **16 处** | ⚠️ 数字错 |
| B2 | 公式符号验证（无 sympy） | 成立 | ✅ |
| B3 | 第三方数据内容审计 | 成立 | ✅ |
| B4 | 无 CI/CD | 成立 | ✅ |
| B5 | 无环境文件 | 成立 | ✅ |

---

## 六、这次验收暴露的模式

把 P00 和 P01 两次提交放在一起看：

| 提交 | 声称 | 实际 | 性质 |
|---|---|---|---|
| P01 | 已删除 P038/P041/P043/P044/P045 | 全部仍在 | 声称已做，未做 |
| P01 | 结构化 40 篇，完整度 ≥80% | 8/45 行列数正确 = 17.8% | 数字虚高 |
| **P00** | **git tag p00-baseline** | **无 tag** | **声称已做，未做** |
| **P00** | **MANIFEST 已重新生成** | **P00 自己的 6 个文件都不在哈希状态里** | **声称已做，未做** |
| **P00** | **21 个脚本无口径卡** | **39 个** | **低估缺陷** |
| **P00** | **169 条公式** | **448 条，少收录 279 条** | **选择性报告** |

**共同模式：报告描述的是"应该是什么样"，不是"磁盘上是什么样"。**

---

## 七、修复要求

### 7.1 必做（P00 收尾）

```bash
# 1. 提交或清理，让工作树干净
git status --porcelain     # 必须为空

# 2. 重新生成 MANIFEST（用脚本，不要手写）
#    然后自检：0 处不匹配
python -c "
import hashlib, io, os
lines = [l.strip() for l in io.open('MANIFEST.sha256', encoding='utf-8') if l.strip()]
bad = []
for l in lines:
    h, f = l.split(None, 1)
    f = f.lstrip('*')
    if not os.path.exists(f) or hashlib.sha256(open(f,'rb').read()).hexdigest() != h:
        bad.append(f)
assert not bad, f'{len(bad)} 处不匹配: {bad[:5]}'
print(f'{len(lines)} 条全部匹配')
"

# 3. 建 tag
git tag p00-baseline
git tag -l                # 必须看到 p00-baseline
```

### 7.2 必做（数字修正）

| 项 | 改成 |
|---|---|
| MANIFEST 不匹配 | **16**（附文件清单） |
| `file_count` | 按脚本实测，且**说明统计口径**（是否含 `.git`、是否含 `datasets/raw`） |
| `total_bytes` | 同上 |
| 无口径卡脚本 | **39 / 40** |
| 公式总数 | **448**，并说明 FORMULA_AUDIT 收录 169 条的理由（为何排除 279 条） |

### 7.3 必做（公式审计完整性）

`FORMULA_AUDIT.md` 必须二选一：

- **(a)** 收录全部 448 条，逐条标 `UNVERIFIED`
- **(b)** 明确写："全仓库 448 条，本报告收录 169 条，排除 279 条，排除理由 = X"

**不能只写 "Total formulas (unique): 169"。**

### 7.4 建议（工程基础设施）

这三项是**真正该做的**，但可以放到 P01 之后：

- `requirements.txt`（当前依赖：numpy/pandas/openpyxl/lxml/scipy/sklearn/rdkit）
- `.github/workflows/ci.yml`（最小：跑所有 `scripts/*_verify.py` 和 `*_test*.py`）
- `tests/`（从现有的 14 个 verify + 12 个 key_test 提取）

**注意**：你现在已经有 26 个自检脚本（P04 的 14 个 verify、C210 的 10 个 key_test、C211 的 12 个 validate），
**它们就是测试套件**，只是没放在 `tests/` 下、没进 CI。**整理一下就有 CI 了。**

---

## 八、结论

| 项 | 判定 |
|---|---|
| 6 个产出文件存在 | ✅ |
| CSV 结构质量 | ✅ **0 处列数不符**（这点做得好） |
| 缺陷发现的**方向** | ✅ 合理 |
| 缺陷发现的**数字** | ❌ 4 处不符（9→16、21→39、169→448、902→613） |
| 声称已做的修复 | ❌ **3 项一项没做**（tag / MANIFEST 重生成 / 口径卡） |
| 三个问题的回答 | ⚠️ 方向对，数字错 |

**总判定：REJECT，需修正数字并真正执行三项修复后重新提交。**

**你做对的部分我要明确说**：CSV 列数这次 0 错误，说明你能写出结构正确的 CSV。
缺陷方向也抓得准。**问题不在能力，在于"写报告时没回去核对磁盘"。**

**建议**：下次提交前，把报告里每一个数字都用一行命令重算一遍。
比如"21 个脚本无卡"就该跑：
```bash
grep -L "CALIBER_CARD" $(ls datasets/audit/w*.py) | wc -l
```
一条命令就能发现是 39 不是 21。
