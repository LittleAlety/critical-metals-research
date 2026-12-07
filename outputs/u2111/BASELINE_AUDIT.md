# U2.1.1 §3.1 Git 基线审计

**生成**：`scripts/pe_g252_u2111_baseline.py`
**★ 所有数字均为本次实测，不引用历史叙述。**

---

## 一、Git 状态

| 项 | 值 |
|---|---|
| 本地 HEAD | `61ff982 docs: critical metals research evidence base (v0.3)` |
| 远端 main | `c02c99575aca docs: critical metals research evidence base (v0.3` |
| 分支数 | 8 |
| 未提交/未跟踪条目 | **32** |
| MANIFEST 条目 | **2590** |

## 二、★★★ 未跟踪目录（关键发现）

| 目录 | 本地未跟踪 | 远端是否存在 |
|---|---|---|
| `PLAN_C` | YES | **YES** |
| `PLAN_D` | YES | **YES** |
| `PLAN_E` | YES | **YES** |
| `PLAN_U` | YES | **YES** |
| `PLAN_U_2_0` | YES | **YES** |
| `datasets` | YES | **YES** |
| `outputs` | YES | **YES** |
| `prompts` | YES | **YES** |
| `reports` | YES | **YES** |
| `scihub` | YES | **YES** |
| `scripts` | YES | **YES** |

**⇒ 判定规则**：远端存在 ⇒ 本地只是【落后】；远端不存在 ⇒ 【真正未推送】。

**远端已含**：['PLAN_C', 'PLAN_D', 'PLAN_E', 'PLAN_U', 'PLAN_U_2_0', 'datasets', 'outputs', 'prompts', 'reports', 'scihub', 'scripts']

**远端缺失（真未推送）**：无

## 三、★★★ 版权暴露面

| 位置 | PDF 数 |
|---|---|
| 本地 `scihub/` | **2** |
| 远端 `/scihub` | **见 §4 输出** |

**★ PLAN U 3.0 §3.3 明确禁止把受版权限制的第三方 PDF 纳入仓库分发。**

**⇒ 本地 2 个 PDF 不应批量入库；远端已有的少量需单独评估（见 RECONCILIATION_REPORT）。**

## 四、治理文件

| 文件 | 状态 |
|---|---|
| LICENSE | 存在 |
| DATA_NOTICE.md | 存在 |
| MANIFEST.sha256 | 存在 |
| MANIFEST_README.md | 存在 |
| RESEARCH_SCOPE.md | 存在 |
| STATUS_VOCABULARY.md | 存在 |

## 五、与 PLAN U 3.0 §2 历史基线的比对

| 项 | 历史记录 | **本次实测** | 一致？ |
|---|---|---|---|
| MANIFEST 条目 | 2590 | **2590** | ✅ |
| 本地 PDF | 52 | **2** | ❌ 需核对 |

**⇒ 不一致项已进入 RECONCILIATION_REPORT 处理清单。**
