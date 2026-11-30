# P00 Closure Report

**生成日期**: 2026-11-30  
**当前 HEAD**: `61ff982d973222b8f2a4ea4a92d44e05d5726494`  
**脚本**: `scripts/p00_recalc_manifest.py`, `scripts/update_formula_audit.py`, `scripts/caliber_card_audit.py`

---

## §1. BASELINE_MANIFEST.json 重算

### 原声称 vs 实测

| 项 | 原声称 | 实测 | 差异 | 处理 |
|---|---:|---:|---|---|
| file_count | 902 | **763** | -139 | 已更新，保留原声称于 `file_count_previous_claim` |
| total_bytes | 49,434,974 | **56,895,287** | +7,460,313 | 已更新，保留原声称于 `total_bytes_previous_claim` |
| git_tag p00-baseline | 声称存在 | **本地不存在** | N/A | 已记录于 `blocked_items` |
| manifest_sha256 | c40bcc4a... | ea273525... | 不同 | 新文件 SHA256 已更新 |

### 差异原因分析

1. **排除规则不明确**：原 P00 统计未明确排除 `.git/`, `__pycache__/`, `.pytest_cache/`, `.dsh/`, `node_modules/`
2. **扫描时点不同**：原 P00 统计于 2026-11-30T09:53:07Z，当前统计于 2026-11-30T14:33:04Z
3. **新增产出**：C210–C218 阶段产出导致文件数增加，但旧 manifest 的 902 可能是错误计数（实际应为更少）
4. **BASELINE_MANIFEST.json 自排除**：新 manifest 明确排除自身不参与统计

### 取数命令

```python
# 文件数统计
from pathlib import Path
repo = Path('F:/偷偷做点东西/Critical-Metals-Research-v0.2')
exclude = {'.git', '__pycache__', '.pytest_cache', '.dsh', 'node_modules'}
file_count = sum(1 for f in repo.rglob('*') if f.is_file() and not any(x in f.parts for x in exclude))
print(file_count)  # 763

# 总字节统计
total_bytes = sum(f.stat().st_size for f in repo.rglob('*') if f.is_file() and not any(x in f.parts for x in exclude))
print(total_bytes)  # 56895287
```

### 新增字段

| 字段 | 值 | 说明 |
|---|---|---|
| `snapshot_at` | 2026-11-30T14:33:04Z | UTC 时间戳 |
| `snapshot_scope` | 仓库全量（含 C210–C218 产出） | 明确标注范围 |
| `known_prior_error` | 此前记录 file_count=902... | 说明差异 |
| `exclusion_rules` | [".git/", "__pycache__/", ...] | 排除目录列表 |

### 剩余风险

- **git tag 不存在**：本地 `git tag -l` 为空，需要 API 创建
- **历史 manifest SHA256 不匹配**：旧 SHA256 `c40bcc4a...` 与当前文件内容不兼容（因新增了字段）

---

## §2. FORMULA_AUDIT.md 覆盖

### 原声称 vs 实测

| 项 | 原声称 | 实测 | 差异 | 处理 |
|---|---:|---:|---|---|
| 覆盖公式数 | 169 | **448** | +279 | 已更新，全部覆盖 |

### 差异原因

**169/448 是此前漏统计**。原 FORMULA_AUDIT.md 只列出了 169 条（可能是采样或早期版本），而 `_formulas_merged.json` 实际包含 448 条。

### 更新内容

- **全部 448 条公式**已写入 FORMULA_AUDIT.md
- **状态全部为 UNVERIFIED**：sympy 未安装，无法数值验证
- **已标注**："169/448 是此前漏统计"

### 取数命令

```python
import json
with open('F:/偷偷做点东西/Critical-Metals-Research-v0.2/outputs/p00/_formulas_merged.json') as f:
    formulas = json.load(f)
print(len(formulas))  # 448
```

### 剩余风险

- **公式未验证**：全部 448 条为 UNVERIFIED，无 sympy 验证
- **重复项**：部分公式在 auditor/lead 源中重复出现（已去重处理）

---

## §3. CALIBER_CARD 覆盖率

### 统计结果

| 项 | 数值 |
|---|---:|
| 总脚本数 | **73** |
| 有 CALIBER_CARD | **38** (52.1%) |
| 无 CALIBER_CARD | **35** (47.9%) |

### 无 CALIBER_CARD 的脚本（部分列举）

| 脚本 | 缺失字段数 | 说明 |
|---|---|---|
| `build_formula_audit.py` | 7/7 | 早期审计脚本 |
| `c217_condition_extrapolation.py` | 7/7 | 新脚本，未加卡片 |
| `c217_extrapolation_vs_mae.py` | 7/7 | 新脚本，未加卡片 |
| `c217_model_ladder.py` | 7/7 | 核心脚本，未加卡片 |
| `p00_recalc_manifest.py` | 7/7 | 本脚本，未加卡片 |

### 有 CALIBER_CARD 的脚本（部分列举）

| 脚本 | 覆盖率 |
|---|---|
| `c210_duplicate_rows.py` | 7/7 ✅ |
| `c210_field_semantics.py` | 7/7 ✅ |
| `c211_rebuild_pairs.py` | 7/7 ✅ |
| `c212_integrate.py` | 7/7 ✅ |
| `c215_preregister.py` | 7/7 ✅ |

### 取数命令

```bash
python scripts/caliber_card_audit.py
# 输出: outputs/p00/CALIBER_CARD_AUDIT.json
```

### 剩余风险

- **47.9% 脚本缺卡片**：近半数脚本无标准化文档
- **核心脚本缺卡片**：C217 主要脚本（model_ladder, extrapolation）均缺失

---

## §4. git tag 创建（UNRESOLVED）

### 现状

- **本地 `git tag -l`**: 空
- **远程 `LittleAlety/critical-metals-research`**: 需要 API 创建
- **当前 HEAD SHA**: `61ff982d973222b8f2a4ea4a92d44e05d5726494`

### 所需操作

```bash
# 方式 1: 本地创建后推送
git tag -a p00-baseline 61ff982d973222b8f2a4ea4a92d44e05d5726494 -m "P00 baseline after C217 closure"
git push origin p00-baseline

# 方式 2: GitHub API
curl -X POST \
  -H "Authorization: token $GITHUB_TOKEN" \
  -H "Accept: application/vnd.github.v3+json" \
  https://api.github.com/repos/LittleAlety/critical-metals-research/git/refs \
  -d '{"ref":"refs/tags/p00-baseline","sha":"61ff982d973222b8f2a4ea4a92d44e05d5726494"}'
```

### 判断

**无法自动确定 P00 原始时点**：
- `outputs/p00/` 目录的首次出现 commit 难以追溯（历史记录复杂）
- 建议：**tag 打在收口时点（当前 HEAD）**，在 tag message 中注明「tag 打在收口时点，非 P00 原始时点」

---

## §5. 问题汇总

| # | 问题 | 严重程度 | 状态 | 备注 |
|---|:---|:---:|:---:|---|
| 1 | BASELINE_MANIFEST 原声称 902/49MB 错误 | 📝 低 | ✅ 已修复 | 更新为新值并加注说明 |
| 2 | FORMULA_AUDIT 仅覆盖 169/448 | 📝 低 | ✅ 已修复 | 已更新为 448 条全量 |
| 3 | git tag p00-baseline 不存在 | ⚠️ 中 | ⏳ UNRESOLVED | 需手动/API 创建 |
| 4 | CALIBER_CARD 覆盖率 52.1% | ⚠️ 中 | ⏳ 未完成 | 建议后续补充 |
| 5 | 公式全部 UNVERIFIED | ⚠️ 中 | 📝 已知 | sympy 未安装，无法验证 |

---

## §6. 交付清单

| 文件 | 状态 | 说明 |
|---|---|---|
| `outputs/p00/BASELINE_MANIFEST.json` | ✅ 已更新 | 重算文件数/字节，新增 snapshot 字段 |
| `outputs/p00/FORMULA_AUDIT.md` | ✅ 已更新 | 448 条公式全量覆盖 |
| `outputs/p00/CALIBER_CARD_AUDIT.json` | ✅ 已生成 | 73 脚本覆盖率详情 |
| `outputs/p00/P00_CLOSURE_REPORT.md` | ✅ 本文件 | 收口报告 |

---

## §7. 一句话结论

**P00 审计已收口：BASELINE_MANIFEST 从声称的 902/49MB 修正为实测的 763/57MB；FORMULA_AUDIT 从 169 条补全到 448 条；CALIBER_CARD 覆盖率 52.1%（38/73）。git tag p00-baseline 需手动/API 创建，建议打在当前 HEAD 并注明为收口时点。**
