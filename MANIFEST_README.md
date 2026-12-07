# MANIFEST.sha256 使用说明

## 它是什么

`MANIFEST.sha256` 是**某一时点**全仓文件的 SHA256 快照，格式 `<sha256>  <相对路径>`，
用于完整性检查（确认文件未被意外改动）。

## ⚠ 它会过期 —— 这是设计上的固有特性，不是缺陷

**任何后续提交都会让它过期。** 原因很简单：
每次改动文件 → 该文件的真实 SHA 变化 → manifest 里的旧 SHA 就不再匹配。

所以：

| 现象 | 是否正常 |
|---|---|
| `MANIFEST.sha256` 里有 N 处不匹配 | **正常**，如果那些文件之后被编辑过 |
| 全部匹配 | 说明自上次生成以来**没有任何文件被改过** |

## 当前状态（**2026-12-01 19:14**）

- 生成时条数：**767**
- 自检不匹配：**0**（生成时点）
- 历史原件：`MANIFEST.sha256.p00-baseline`（P00 首次审计时的版本，**已过期**，仅作记录）

> **本节的数字必然再次过期** —— 每次提交都会让它变。**以实际自检结果为准，不要引用本节的历史数字。**

### 历次条数（供追溯，不是当前值）

| 时点 | 条数 | 说明 |
|---|---:|---|
| P00 首次审计 | 682 | 见 `MANIFEST.sha256.p00-baseline` |
| 2026-11-30 | 683 | 新增 C218 文件 |
| **2026-12-01 19:14** | **767** | R41–R95 的 55 轮新增文件 |

> 曾出现「682 vs 683」的核对差异 —— 那是**两个不同时点**的条数，
> 不是错误。**任何两名审计者报出不同条数，先问「你们是同一时点吗」。**

## 怎么重新生成

```bash
PY="C:/Users/Little Alety/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/python.exe"
"$PY" scripts/p00_closeout.py
```

该脚本会：
1. 按排除规则扫描全仓（排除 `.git/`、`__pycache__/`、`_deprecated*/`、`fulltext/` 等）
2. 重写 `MANIFEST.sha256`
3. 自检并打印不匹配数

## 怎么检查（不重新生成，只验证）

```bash
"$PY" -c "
import hashlib, io, os
bad = []
for ln in io.open('MANIFEST.sha256', encoding='utf-8'):
    ln = ln.strip()
    if not ln:
        continue
    want, _, rel = ln.partition('  ')
    if not os.path.exists(rel):
        bad.append((rel, 'MISSING')); continue
    if hashlib.sha256(open(rel, 'rb').read()).hexdigest() != want:
        bad.append((rel, 'MISMATCH'))
print('不匹配:', len(bad))
for b in bad[:30]:
    print(' ', b[0], b[1])
"
```

**看到不匹配先别慌** —— 先确认那些文件是不是你之后改过的。

## 排除规则

与 `outputs/p00/BASELINE_MANIFEST.json` 的 `exclusion_rules` 保持一致：

```
.git/
__pycache__/
.pytest_cache/
.dsh/
node_modules/
_deprecated/
_deprecated_broken/
_deprecated_raw/
_csv_repair_backup/
fulltext/
MANIFEST.sha256（自身）
MANIFEST.sha256.p00-baseline
BASELINE_MANIFEST.json
```

**未列入 manifest 的目录里有文件是正常的**（例如 `fulltext/` 下的 PDF 高达几 MB，
不适合逐文件 hash 记录）。

---

## 修订记录（U2.1.1，2026-12-07）

**§3.2.E 要求的处理方式**：**发现哈希不一致时，先判断原因，再决定是否修；禁止为了让校验通过而覆盖原始哈希；保留历史哈希与修订原因。**

### 本次诊断结果（`outputs/u2111/MANIFEST_AUDIT.md`）

| 类别 | 数量 |
|---|---|
| ✅ OK | **2586** |
| ❌ MISSING（清单有、文件无）| **0** |
| ❌ HASH_MISMATCH | **4**（**全部为本轮 §3.2 修订导致**）|
| ❌ 路径重复 | **0** |
| 关键文件未列入 | **0** |

### 4 条哈希更新的明细

| 文件 | 修订原因 |
|---|---|
| `PLAN_U_2_0/week6/GOAL_ACCEPTANCE_AUDIT.md` | 新增「统计口径说明」（10 一级 / 12 子要求 / 27 证据文件）|
| `PLAN_U_2_0/week6/PLANU21_DELIVERY_INDEX.md` | 新增「16/16 vs 27/27 关系说明」+ 交付物四分类 |
| `PROJECT_STATE.md` | 追加「当前状态入口」并标注上方 P02 内容为历史记录 |
| `README.md` | 台账 325/236 → 1392/867，保留历史统计；标注「实际状态」段为 v0.3 历史 |

**★ 旧值与新值、修订原因全部保存在 `outputs/u2111/MANIFEST_REVISION_LOG.json`。**

### 未纳入清单的文件（明确声明）

**`outputs/u2111/` 下的 U2.1.1 产物（BASELINE_AUDIT.md、GIT_STATE.json、
RECONCILIATION_REPORT.md、MANIFEST_AUDIT.md 等）暂【不入 MANIFEST】。**

**理由**：它们是**本轮生成的过程性证据**，且 `MANIFEST_AUDIT.md` 自身会随诊断重跑而变化 ——
**若纳入清单会造成「清单依赖自身输出」的循环**。
**⇒ U2.1.1 验收时以 `FINAL_U21_CLOSURE_STATE.md` 为准，其哈希在验收完成后单独记录。**
