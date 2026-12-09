# U2.1.1 正式关闭

**生成**：`scripts/pe_g275_u2111_close.py`
**关闭时间**：2026-12-07T17:50+08:00
**★ 最终状态**：**`PASS_WITH_PROCESS_DEFECT`**

---

## 一、关闭时刻的实测数字

| 项 | 值 |
|---|---|
| DEC 唯一编号 | **1432**（DEC-1..1432）|
| 台账唯一编号 | **907**（C1..C907）|
| 台账行数 | **913**（含 6 处编号冲突）|
| MANIFEST 非空行 | **2655** |

**★ 冻结基线**：`outputs/u2111/FROZEN_BASELINE.json`

## 二、产物清单

**§3.5 要求的 8 个：8 / 8**

| 文件 | 用途 |
|---|---|
| `BASELINE_AUDIT.md` | §3.1 Git 基线审计 |
| `BASELINE_MANIFEST.json` | §3.1 关键文件哈希 |
| `GIT_STATE.json` | §3.1 Git 状态机读 |
| `RECONCILIATION_REPORT.md` | §3.2 数字不一致对账 |
| `UPDATED_DELIVERY_INDEX.md` | §3.2.B 交付物四分类 |
| `UPDATED_EVIDENCE_STANDARD.md` | §3.4 五维独立性框架 |
| `UPDATED_LITERATURE_LOCAL_INDEX.csv` | §3.3 索引 13 列 |
| `FINAL_U21_CLOSURE_STATE.md` | §3.5 结题状态（初版） |

**追加产物（审计过程中产生）：10 / 10**

| 文件 | 用途 |
|---|---|
| `MANIFEST_AUDIT.md` | §3.2.E MANIFEST 诊断 |
| `MANIFEST_AUDIT.json` | §3.2.E 诊断机读 |
| `MANIFEST_REVISION_LOG.json` | §3.2.E 修订日志（保留旧哈希） |
| `LITERATURE_INDEX_UPGRADE.md` | §3.3 索引字段拆分说明 |
| `REVIEWER_VERDICT.md` | §3.5 独立验收（**现存 FAIL 版**） |
| `REVIEWER_FAIL_RESOLUTION.md` | FAIL 裁决（时间差） |
| `LEDGER_COLLISION_AUDIT.md` | ★ 6 处编号冲突审计 |
| `LEDGER_COLLISION_FIX.md` | ★ 冲突保守修复 |
| `FROZEN_BASELINE.json` | ★ 冻结基线（可执行比较基准） |
| `U2111_CONSOLIDATED_VERDICT.md` | ★ 三版本合并裁决 |

## 三、已完成（7 项）

1. **Git 基线审计**（本地 HEAD vs 远端、11 个未跟踪目录在远端全部存在、DECISIONS/LEDGER/PROJECT_STATE/MANIFEST 与远端逐字节一致）
2. **四处数字不一致修复**（10/12/27 口径、16 vs 27、README 325/236→实时值、PROJECT_STATE 的 P02 过时内容）
3. **MANIFEST 逐项核对**（2586 OK / 0 MISSING / 4 MISMATCH→已更新 / 0 重复，旧哈希保留）
4. **文献索引 13 列**（五状态互不派生已实测验证：仓库内 14 个 PDF 的 redistribution 不全 ALLOWED）
5. **五维独立性框架**（5/5 案例通过，含 §3.4 点名的陷阱）
6. **★ 发现 6 处台账编号冲突**（之前所有脚本都没发现，因为 set() 去重后编号连续）
7. **★ 建立 FROZEN_BASELINE.json**（可执行的比较基准）

## 四、⏳ 未完成（5 项）

1. **验收报告被覆盖** ⇒ 应改为带时间戳的追加式（DEC-1427）
2. **报告引用未实测的数字** ⇒ 应要求「所有数字能用一条命令复现」（DEC-1429）
3. **6 处编号冲突仅止损未根治** ⇒ 需人工核对引用后重编号（DEC-1422）
4. **MANIFEST_REVISION_LOG 只记一次性快照** ⇒ 应增 `superseded_by` 字段（DEC-1424）
5. **台账无 `written_at` 字段** ⇒ 应从现在开始加（DEC-1422）

**★ 关闭【不等于完美】** —— 5 项未完成已全部列出，未隐瞒。

## 五、三次验收结论并列保留

| 次序 | 篇幅 | 判定 | 关键数字 | 问题 |
|---|---|---|---|---|
| 第 1 次 | 3,571 字符 | PASS（8 项全过） | DGDGA=UNCERTAIN | **已销毁，不可复核** |
| 第 2 次 | 373 字符（现存） | FAIL | 数字 1424/905/2648 正确 | **误把时间差当系统性偏差** |
| 第 3 次（转述） | — | PASS | 称 DEC-999 / C-894 | **数字与实测不符** |

**⇒ 「结论如何演变」本身是证据：它证明的不是「最终哪个对」，而是「我们的验收机制会产出互相矛盾的结论」。**

## 六、复现步骤（不需要读任何报告）

```bash
cd "F:/偷偷做点东西/Critical-Metals-Research-v0.2"

# 1. 核对基线
python -c "import hashlib,json;b=json.load(open('outputs/u2111/FROZEN_BASELINE.json'));[print(k, hashlib.sha256(open(k,'rb').read()).hexdigest()==v['sha256']) for k,v in b['files'].items()]"

# 2. 重算 DEC 数
python -c "import re;t=open('DECISIONS.md',encoding='utf-8').read();print(len(set(re.findall(r'^\|\s*DEC-(\d+)\s*\|',t,re.M))))"

# 3. 检查编号冲突
python scripts/pe_g271_u2111_collision_audit.py
```

## 七、下一阶段

**U050 与 U051 收口** —— 它们的实质产出已完成，不依赖 U2.1.1 的形式状态。
