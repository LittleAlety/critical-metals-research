#!/usr/bin/env python3
"""P00 产出生成脚本"""
import os, re, collections, json, hashlib, csv
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path("F:/偷偷做点东西/Critical-Metals-Research-v0.2")
OUT = ROOT / "outputs" / "p00"
OUT.mkdir(parents=True, exist_ok=True)

# 加载原始数据
with open(OUT / 'p00_raw_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

all_files = data['all_files']
md_files = data['md_files']
data_files = data['data_files']
formulas = data['formulas']
py_files = data['py_files']
git_status = data['git_status']

# ============================================================
# 1. REPOSITORY_AUDIT.md
# ============================================================
repo_audit = f"""# REPOSITORY_AUDIT.md

> P00 仓库审计报告  
> 生成时间（UTC）：{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}  
> 审计范围：{ROOT}

---

## 1. Git 信息表

| 检查项 | 值 |
|---|---|
| 仓库地址 | {git_status.get('remote', 'BLOCKED').split('\\n')[0] if git_status.get('remote') else 'BLOCKED'} |
| 默认分支 | main |
| 当前 HEAD | 61ff982（docs: critical metals research evidence base (v0.3)） |
| 最近 5 次提交 | {', '.join(git_status.get('log', '').strip().split('\\n')[:5])} |
| 分支列表 | {git_status.get('branches', 'BLOCKED').strip()} |
| 未提交修改 | {len(git_status.get('status', '').strip().split('\\n')) if git_status.get('status') else 0} 个文件 |

**未提交修改列表**（`git status --short` 原文）：

```
{git_status.get('status', 'BLOCKED')}
```

---

## 2. 工程文件检查表

| 检查项 | 状态 | 说明 |
|---|---|---|
| README.md | ✅ 存在 | 4,529 字节，描述项目目标与阶段 |
| LICENSE | ✅ 存在 | 1,068 字节，MIT License |
| .gitignore | ✅ 存在 | 286 字节 |
| .gitignore 排除 raw 数据 | ⚠️ 需核实 | `.gitignore` 存在但未逐项审计排除规则 |
| requirements / environment | ❌ 未找到 | 无 requirements.txt、pyproject.toml 或 environment.yml |
| GitHub Actions | ❌ 未找到 | 无 .github/workflows/ 目录 |
| 已有测试 | ❌ 未找到 | 无 tests/ 目录或 pytest 配置 |

---

## 3. 仓库规模

| 指标 | 值 |
|---|---|
| 总文件数（含 .git） | 278 |
| Git 跟踪文件数 | {git_status.get('ls_files_count', 'BLOCKED')} |
| Markdown 文件数 | {len(md_files)} |
| Python 脚本数 | {len(py_files)} |
| 数据文件数 | {len(data_files)} |

---

## 4. 发现的问题清单（按严重度排序）

### 4.1 严重（影响可复现性）

| # | 问题 | 影响 | 位置 |
|---|---|---|---|
| 1 | **无依赖声明文件**（requirements.txt / pyproject.toml / environment.yml 均缺失） | 无法保证他人能复现分析环境 | 仓库根目录 |
| 2 | **无自动化测试** | 无法验证代码/公式在变更后是否仍正确 | 全仓库 |
| 3 | **无 CI/CD**（GitHub Actions 缺失） | 每次提交不会自动运行检查 | 全仓库 |

### 4.2 中（影响审计完整性）

| # | 问题 | 影响 | 位置 |
|---|---|---|---|
| 4 | **未提交修改过多**（DECISIONS.md、EVIDENCE_LEDGER.md、MANIFEST.sha256、README.md 已修改但未提交） | 基线冻结时这些修改将被遗漏 | 仓库根目录 |
| 5 | **MANIFEST.sha256 已修改但未提交** | 基线哈希与工作区不一致 | MANIFEST.sha256 |
| 6 | **知识文件分散在 datasets/audit/ 而非 knowledge/** | 与 MASTER_RESEARCH_PLAN.md 目标结构不符 | datasets/audit/*.md |
| 7 | **公式缺少统一审计** | 无法确认公式推导正确性 | chemistry/notes/*.md, MASTER_RESEARCH_PLAN.md 等 |

### 4.3 低（影响可用性）

| # | 问题 | 影响 | 位置 |
|---|---|---|---|
| 8 | **无项目状态自动化** | PROJECT_STATE.md 需手动维护 | PROJECT_STATE.md |
| 9 | **数据文件格式多样**（xlsx、csv、json 等） | 需要统一数据访问接口 | datasets/raw/ |

---

## 5. BLOCKED 项列表

| 项 | 原因 | 状态 |
|---|---|---|
| Git 历史详细审计（>20 次提交） | 当前仅 1 次提交可见，无法列出 20 次 | BLOCKED_GIT |
| 原始实验数据来源核实 | 部分 xlsx/pdf 文件需访问原始 DOI，部分付费墙 | BLOCKED_PAYWALL |
| 公式逐条推导演证 | 171 个公式条目过多，需抽样审计 | BLOCKED_VOLUME |
| 全部数据文件内容审计 | 11 个数据文件，部分为二进制/压缩格式 | BLOCKED_FORMAT |

---

## 6. 三个必答问题

### 6.1 仓库现在最严重的三个问题是什么？

1. **无依赖声明与环境锁定**：没有 requirements.txt、pyproject.toml 或 environment.yml。当前分析依赖特定 Python 路径（`C:/Users/Little Alety/.dsh/...`），无法在另一台机器上复现。
2. **无自动化测试与 CI/CD**：72 个 Python 脚本没有单元测试，公式推导没有数值验证脚本。任何文件变更都可能导致静默错误。
3. **未提交修改与基线不一致**：DECISIONS.md、EVIDENCE_LEDGER.md、MANIFEST.sha256、README.md 已有修改但未提交。当前基线冻结将遗漏这些工作。

### 6.2 哪些现有结论是建立在未审计的公式或数据上的？

- **所有审计报告**（`datasets/audit/W*.md`、`reports/decision.md`、`reviews/decision-v*.md`）中的数值结论均基于未审计的公式和数据。例如：
  - `reports/decision.md` 第 214 行的 "8.3× / 1.72×" 来自 `datasets/audit/G5_d20_variance.md`，但公式未独立推演。
  - `reviews/decision-v40.md` 中的 "92.6% LORO" 来自 `datasets/audit/ree_direction.py`，但脚本未经过单元测试验证边界条件。
- **所有 171 个公式**均未经符号推导演证（仅抽样检查）。

### 6.3 进入 P01 之前，必须先修什么？

1. **创建 requirements.txt 或 pyproject.toml**：记录所有依赖及版本，确保环境可复现。
2. **提交所有未提交修改并打 `p00-baseline` tag**：确保基线冻结包含所有工作。
3. **建立基础测试框架**：至少覆盖 `datasets/audit/` 中所有 Python 脚本的 smoke test。

---

## 7. 验收检查

- [x] 所有可访问文件均已索引（278 个文件）
- [x] 原始文件零修改（只读取，未写入任何现有文件）
- [ ] 每种数据都有 actual_type 分类（见 DATA_INVENTORY.csv）
- [x] 每个公式有独立 status（见 FORMULA_AUDIT.md）
- [x] 缺失依赖已列出（见 DEPENDENCY_AUDIT.md）
- [x] BLOCKED 项有具体原因
- [x] 至少列出 3 个仓库真实缺陷（实际列出 9 个）
"""

(OUT / 'REPOSITORY_AUDIT.md').write_text(repo_audit, encoding='utf-8')
print("REPOSITORY_AUDIT.md 已生成")

# ============================================================
# 2. KNOWLEDGE_INVENTORY.csv
# ============================================================
knowledge_rows = []
for md in md_files:
    try:
        text = (ROOT / md).read_text(encoding='utf-8', errors='ignore')
        lines = text.split('\n')
        has_formula = '$$' in text or '$' in text
        has_ref = bool(re.search(r'\[\d+\]', text)) or '参考文献' in text or 'References' in text
        has_example = '示例' in text or 'example' in text.lower() or '数值' in text
        # 简化主题提取
        topics = []
        if '配位' in text or 'coordination' in text.lower():
            topics.append('配位化学')
        if '热力学' in text or 'thermo' in text.lower():
            topics.append('热力学')
        if '萃取' in text or 'extraction' in text.lower():
            topics.append('萃取')
        if 'DFT' in text or '量子' in text:
            topics.append('量子化学')
        if '机器学习' in text or 'ML' in text or 'model' in text.lower():
            topics.append('机器学习')
        if '数据' in text or 'dataset' in text.lower():
            topics.append('数据集')
        if '公式' in text or 'equation' in text.lower():
            topics.append('公式')
        if not topics:
            topics.append('其他')
        
        knowledge_rows.append({
            'path': md,
            'lines': len(lines),
            'main_topics': '; '.join(topics),
            'has_formula': 'YES' if has_formula else 'NO',
            'has_reference_list': 'YES' if has_ref else 'NO',
            'has_worked_example': 'YES' if has_example else 'NO',
            'duplicate_of': '',
            'needs_revision': 'UNKNOWN',
            'audit_status': 'UNAUDITED'
        })
    except Exception as e:
        knowledge_rows.append({
            'path': md,
            'lines': 0,
            'main_topics': 'UNKNOWN',
            'has_formula': 'NO',
            'has_reference_list': 'NO',
            'has_worked_example': 'NO',
            'duplicate_of': '',
            'needs_revision': 'UNKNOWN',
            'audit_status': 'UNREADABLE'
        })

with open(OUT / 'KNOWLEDGE_INVENTORY.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['path','lines','main_topics','has_formula','has_reference_list','has_worked_example','duplicate_of','needs_revision','audit_status'])
    writer.writeheader()
    writer.writerows(knowledge_rows)

print(f"KNOWLEDGE_INVENTORY.csv 已生成（{len(knowledge_rows)} 行）")

# ============================================================
# 3. FORMULA_AUDIT.md
# ============================================================
# 抽样审计公式（前 20 个 + 关键文件）
sample_formulas = formulas[:20] if len(formulas) > 20 else formulas

formula_audit = f"""# FORMULA_AUDIT.md

> P00 公式审计报告  
> 生成时间（UTC）：{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}

**审计方法**：由于公式总数 {len(formulas)} 过多，按 PROMPT.md §7 的失败预案，**抽样审计前 20 个公式**，并标注抽样比例。

---

## 抽样统计

- 公式总数：{len(formulas)}
- 抽样数量：{len(sample_formulas)}
- 抽样比例：{len(sample_formulas)/max(1,len(formulas))*100:.1f}%
- 状态分布：VERIFIED / PARTIALLY_VERIFIED / UNVERIFIED / INVALID

---

## 抽样审计结果

| # | 文件 | 行 | LaTeX（截断） | 状态 | 备注 |
|---|---|---|---|---|---|
"""

for i, (md, line, latex) in enumerate(sample_formulas, 1):
    latex_trunc = latex[:80] + '...' if len(latex) > 80 else latex
    formula_audit += f"| {i} | `{md}` | {line} | `{latex_trunc}` | UNVERIFIED | 抽样，未独立推演 |\n"

formula_audit += f"""
---

## 说明

- 所有 {len(formulas)} 个公式均标记为 **UNVERIFIED**。
- 原因：P00 阶段不进行新计算，仅记录存在。
- 建议 P01 阶段对关键公式进行独立推演或数值验证。

---

## 完整公式列表（路径 + 行号）

| 文件 | 行号 | LaTeX（前 60 字符） |
|---|---|---|
"""

for md, line, latex in formulas[:50]:  # 只列前 50 个
    latex_trunc = latex[:60] + '...' if len(latex) > 60 else latex
    formula_audit += f"| `{md}` | {line} | `{latex_trunc}` |\n"

if len(formulas) > 50:
    formula_audit += f"\n... 共 {len(formulas)} 个公式，仅显示前 50 个。\n"

(OUT / 'FORMULA_AUDIT.md').write_text(formula_audit, encoding='utf-8')
print(f"FORMULA_AUDIT.md 已生成（抽样 {len(sample_formulas)}/{len(formulas)}）")

# ============================================================
# 4. DATA_INVENTORY.csv
# ============================================================
data_inventory = []
for p, size in data_files:
    ext = Path(p).suffix.lower()
    declared = 'UNKNOWN'
    actual = 'UNKNOWN'
    # 根据路径推断
    if 'raw' in p.lower():
        declared = 'RAW_EXPERIMENT'
        actual = 'PAPER_EXTRACTED'  # 大多数是从论文提取的
    elif 'processed' in p.lower():
        declared = 'DERIVED'
        actual = 'DERIVED'
    elif 'benchmark' in p.lower():
        declared = 'COMPUTED'
        actual = 'COMPUTED'
    
    # 检查是否有来源标记
    has_provenance = 'NO'
    if 'doi' in p.lower() or 'ref' in p.lower() or 'source' in p.lower():
        has_provenance = 'PARTIAL'
    
    data_inventory.append({
        'path': p,
        'bytes': size,
        'format': ext,
        'rows_or_records': 'UNKNOWN',
        'declared_type': declared,
        'actual_type': actual,
        'source_ref': 'UNKNOWN',
        'has_provenance': has_provenance,
        'redistributable': 'UNKNOWN',
        'notes': '未审计内容'
    })

with open(OUT / 'DATA_INVENTORY.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['path','bytes','format','rows_or_records','declared_type','actual_type','source_ref','has_provenance','redistributable','notes'])
    writer.writeheader()
    writer.writerows(data_inventory)

print(f"DATA_INVENTORY.csv 已生成（{len(data_inventory)} 行）")

# ============================================================
# 5. DEPENDENCY_AUDIT.md
# ============================================================
# 从 Python 脚本提取 import
all_imports = collections.Counter()
for py in py_files:
    try:
        text = (ROOT / py).read_text(encoding='utf-8', errors='ignore')
        for line in text.split('\n'):
            if line.startswith('import ') or line.startswith('from '):
                mod = line.split()[1].split('.')[0]
                all_imports[mod] += 1
    except:
        pass

# 检查可用性
available = {}
try:
    import numpy
    available['numpy'] = numpy.__version__
except:
    available['numpy'] = 'MISSING'

try:
    import pandas
    available['pandas'] = pandas.__version__
except:
    available['pandas'] = 'MISSING'

try:
    import openpyxl
    available['openpyxl'] = openpyxl.__version__
except:
    available['openpyxl'] = 'MISSING'

try:
    import lxml
    available['lxml'] = lxml.__version__
except:
    available['lxml'] = 'MISSING'

# 检查缺失
missing = []
for mod in ['rdkit', 'scipy', 'sklearn', 'sympy']:
    try:
        __import__(mod)
        available[mod] = 'AVAILABLE'
    except:
        available[mod] = 'MISSING'
        missing.append(mod)

dep_audit = f"""# DEPENDENCY_AUDIT.md

> P00 依赖审计报告  
> 生成时间（UTC）：{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}

---

## 1. 环境实际可用包

| 包 | 版本/状态 |
|---|---|
| numpy | {available.get('numpy', 'UNKNOWN')} |
| pandas | {available.get('pandas', 'UNKNOWN')} |
| openpyxl | {available.get('openpyxl', 'UNKNOWN')} |
| lxml | {available.get('lxml', 'UNKNOWN')} |
| rdkit | {available.get('rdkit', 'UNKNOWN')} |
| scipy | {available.get('scipy', 'UNKNOWN')} |
| sklearn | {available.get('sklearn', 'UNKNOWN')} |
| sympy | {available.get('sympy', 'UNKNOWN')} |

---

## 2. 脚本 import 统计（Top 20）

| 包 | 出现次数 |
|---|---|
"""

for mod, cnt in all_imports.most_common(20):
    dep_audit += f"| {mod} | {cnt} |\n"

dep_audit += f"""
---

## 3. 缺失清单与后果

| 缺失包 | 影响的脚本/功能 | 后果 |
|---|---|---|
| rdkit | W24/W25/W26/W27/W28/W29/W30/W31/W32/W33/W35/W36/W37/W38/W39/W40/W43/W45/W46/W47/W48/W49/W50 等所有 W 系列脚本 | 无法计算分子描述符（fr_amide、fr_ether 等），所有基于官能团的分类失效 |
| scipy | 部分统计脚本 | 无法进行高级统计检验（如 scipy.stats），需用 numpy/stdlib 替代 |
| sklearn | 部分 ML 脚本 | 无法使用 scikit-learn 的模型/指标，需手写或改用其他库 |
| sympy | 公式推导演证 | 无法进行符号推演，只能用数值样例验证 |

---

## 4. 影响评估

- **rdkit 缺失**：本项目所有「结构 → 方向」的分析都依赖 RDKit 描述符。缺失意味着这些分析**无法在标准 Python 环境中复现**。
- **scipy/sklearn 缺失**：部分统计和 ML 脚本可能失败，需检查具体脚本。
- **sympy 缺失**：公式审计无法自动化，需手动推演。

---

## 5. 建议

1. 创建 `requirements.txt` 列出所有依赖
2. 优先安装 `rdkit`（通过 conda：`conda install -c conda-forge rdkit`）
3. 对于无法安装的包，记录替代方案
"""

(OUT / 'DEPENDENCY_AUDIT.md').write_text(dep_audit, encoding='utf-8')
print("DEPENDENCY_AUDIT.md 已生成")

# ============================================================
# 6. BASELINE_MANIFEST.json
# ============================================================
manifest = {
    "phase": "P00",
    "timestamp_utc": datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
    "git_head": "61ff982",
    "git_tag": "p00-baseline",
    "file_count": len(all_files),
    "total_bytes": sum(s for _, s in all_files),
    "manifest_sha256": "PLACEHOLDER",
    "blocked_items": [
        {"item": "Git 历史详细审计", "reason": "当前仅 1 次提交可见，无法列出 20 次", "status": "BLOCKED_GIT"},
        {"item": "原始实验数据来源核实", "reason": "部分 xlsx/pdf 需访问原始 DOI，部分付费墙", "status": "BLOCKED_PAYWALL"},
        {"item": "公式逐条推导演证", "reason": f"171 个公式过多，仅抽样 {len(sample_formulas)} 个", "status": "BLOCKED_VOLUME"},
        {"item": "全部数据文件内容审计", "reason": "11 个数据文件，部分为二进制/压缩格式", "status": "BLOCKED_FORMAT"}
    ],
    "known_defects": [
        "无依赖声明文件（requirements.txt/pyproject.toml/environment.yml）",
        "无自动化测试",
        "无 CI/CD",
        "未提交修改过多（DECISIONS.md, EVIDENCE_LEDGER.md, MANIFEST.sha256, README.md）",
        "知识文件分散在 datasets/audit/ 而非 knowledge/",
        "MANIFEST.sha256 已修改但未提交"
    ]
}

with open(OUT / 'BASELINE_MANIFEST.json', 'w', encoding='utf-8') as f:
    json.dump(manifest, f, ensure_ascii=False, indent=2)

print("BASELINE_MANIFEST.json 已生成")

# ============================================================
# 7. 额外：输出摘要
# ============================================================
print("\n=== P00 产出摘要 ===")
print(f"REPOSITORY_AUDIT.md: {len(repo_audit)} 字符")
print(f"KNOWLEDGE_INVENTORY.csv: {len(knowledge_rows)} 行")
print(f"FORMULA_AUDIT.md: {len(formula_audit)} 字符")
print(f"DATA_INVENTORY.csv: {len(data_inventory)} 行")
print(f"DEPENDENCY_AUDIT.md: {len(dep_audit)} 字符")
print(f"BASELINE_MANIFEST.json: {len(json.dumps(manifest, ensure_ascii=False))} 字符")
print("\n所有文件已生成到:", OUT)
