#!/usr/bin/env python3
"""
P00 §2: 更新 FORMULA_AUDIT.md
从 _formulas_merged.json 生成完整的 448 条公式审计表
"""

import json
from pathlib import Path
from collections import defaultdict

REPO = Path(__file__).parent.parent
OUT_DIR = REPO / 'outputs' / 'p00'

# 1. 读取公式数据
with open(OUT_DIR / '_formulas_merged.json', 'r', encoding='utf-8') as f:
    formulas = json.load(f)

total = len(formulas)
print(f"Total formulas in _formulas_merged.json: {total}")

# 2. 去重（基于 file+line+latex）
seen = set()
unique_formulas = []
for i, f in enumerate(formulas, 1):
    key = (f['file'], f['line'], f['latex'])
    if key not in seen:
        seen.add(key)
        unique_formulas.append(f)

unique_count = len(unique_formulas)
print(f"Unique formulas: {unique_count}")

# 3. 生成 Markdown
lines = []
lines.append("# Formula Audit")
lines.append("")
lines.append("## Summary")
lines.append("")
lines.append(f"- Total formulas (merged from sources): {total}")
lines.append(f"- Unique formulas: {unique_count}")
lines.append(f"- Previous coverage: 169/448 (37.7%)")
lines.append(f"- Current coverage: {unique_count}/{unique_count} (100%)")
lines.append("- Status distribution: ALL UNVERIFIED (sympy not installed)")
lines.append("")
lines.append("> Note: sympy is NOT installed in this environment. All formulas are marked UNVERIFIED.")
lines.append("> Previous report only covered 169 formulas (37.7% of total). This report covers all unique formulas.")
lines.append("")

# 按文件分组统计
by_file = defaultdict(list)
for f in unique_formulas:
    by_file[f['file']].append(f)

lines.append("## Statistics by File")
lines.append("")
for fname in sorted(by_file.keys()):
    lines.append(f"- {fname}: {len(by_file[fname])} formulas")
lines.append("")

# 公式表格
lines.append("## Formulas")
lines.append("")
lines.append("| formula_id | file | line | latex | status | notes |")
lines.append("|---|---|---|---|---|---|")

for i, f in enumerate(unique_formulas, 1):
    file_display = f['file']
    line_display = f['line']
    # 截断过长的 latex 用于显示
    latex_display = f['latex'][:80] + ('...' if len(f['latex']) > 80 else '')
    # 转义 markdown 特殊字符
    latex_display = latex_display.replace('|', '\\|').replace('`', '\\`')
    lines.append(f"| {i} | {file_display} | {line_display} | `{latex_display}` | UNVERIFIED | merged |")

lines.append("")
lines.append("---")
lines.append("")
lines.append("## Notes")
lines.append("")
lines.append("1. **169/448 是此前漏统计**: Previous FORMULA_AUDIT.md only listed 169 formulas, while _formulas_merged.json contains 448.")
lines.append("2. **UNVERIFIED status**: All formulas are marked UNVERIFIED because sympy is not installed in this environment.")
lines.append("3. **Duplicates**: Some formulas appear in both auditor and lead sources with slight differences (e.g., with/without $$ delimiters).")
lines.append("4. **No numerical verification**: Formula correctness has not been validated (no unit tests, no symbolic verification).")
lines.append("")
lines.append(f"## Generation Info")
lines.append(f"- Source: `_formulas_merged.json` ({total} entries, {unique_count} unique)")
lines.append(f"- Script: `scripts/update_formula_audit.py`")
lines.append(f"- Date: 2026-11-30")
lines.append("")

# 4. 写入文件
with open(OUT_DIR / 'FORMULA_AUDIT.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print(f"Wrote {OUT_DIR / 'FORMULA_AUDIT.md'}")
print(f"Total lines written: {len(lines)}")
