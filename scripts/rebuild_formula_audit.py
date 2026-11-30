#!/usr/bin/env python3
"""
P00 遗留项: 补齐 FORMULA_AUDIT.md 至全量覆盖
"""

import json
from pathlib import Path
from collections import defaultdict, Counter

REPO = Path(__file__).parent.parent
OUT_DIR = REPO / 'outputs' / 'p00'

# 1. 读取公式数据
with open(OUT_DIR / '_formulas_merged.json', 'r', encoding='utf-8') as f:
    formulas = json.load(f)

total_raw = len(formulas)
print(f"_formulas_merged.json 原始条数: {total_raw}")

# 2. 去重（基于 file+line+latex），统计出现次数
unique_map = {}
for f in formulas:
    key = (f['file'], f['line'], f['latex'])
    if key not in unique_map:
        unique_map[key] = {
            'file': f['file'],
            'line': f['line'],
            'latex': f['latex'],
            'count': 1,
            'sources': [f.get('src', 'unknown')]
        }
    else:
        unique_map[key]['count'] += 1
        if f.get('src') not in unique_map[key]['sources']:
            unique_map[key]['sources'].append(f.get('src', 'unknown'))

unique_formulas = list(unique_map.values())
unique_count = len(unique_formulas)
print(f"去重后唯一公式数: {unique_count}")

# 3. 按来源文件分组
by_file = defaultdict(list)
for f in unique_formulas:
    by_file[f['file']].append(f)

# 4. 统计：公式类型分布
latex_prefix_counter = Counter()
for f in unique_formulas:
    latex = f['latex'].strip()
    # 提取公式类型前缀
    if latex.startswith('$$'):
        prefix = 'block_math'
    elif latex.startswith('$'):
        prefix = 'inline_math'
    elif latex.startswith('\\'):
        prefix = 'latex_command'
    elif latex.startswith('\\begin'):
        prefix = 'latex_environment'
    else:
        prefix = 'text_formula'
    latex_prefix_counter[prefix] += 1

# 5. 生成 Markdown
lines = []
lines.append("# Formula Audit")
lines.append("")
lines.append("## Summary")
lines.append("")
lines.append(f"- **原始公式总数**（_formulas_merged.json）: {total_raw}")
lines.append(f"- **去重后唯一公式数**: {unique_count}")
lines.append(f"- **当前覆盖**: {unique_count}/{unique_count} (100%)")
lines.append(f"- **此前覆盖**: 169/448 (37.7%)")
lines.append(f"- **漏统计**: {unique_count - 169} 条")
lines.append("- **状态分布**: ALL UNVERIFIED")
lines.append("")
lines.append("> 本审计覆盖 **{}** 条公式。此前版本仅覆盖 169 条（漏统计 {} 条）。".format(unique_count, unique_count - 169))
lines.append("> 全部状态为 `UNVERIFIED` —— 未做符号验证（环境无 sympy）。")
lines.append("> 「未验证」不等于「错误」，也不等于「正确」。")
lines.append("")

# 公式类型分布
lines.append("## Formula Type Distribution")
lines.append("")
lines.append("| 类型 | 数量 | 占比 |")
lines.append("|---|---:|---:|")
for ptype, cnt in sorted(latex_prefix_counter.items(), key=lambda x: x[1], reverse=True):
    lines.append(f"| {ptype} | {cnt} | {cnt/unique_count*100:.1f}% |")
lines.append("")

# 按来源文件分组
lines.append("## Distribution by Source File")
lines.append("")
lines.append("| 来源文件 | 公式数 | 占比 |")
lines.append("|---|---:|---:|")
for fname in sorted(by_file.keys(), key=lambda x: len(by_file[x]), reverse=True):
    cnt = len(by_file[fname])
    lines.append(f"| {fname} | {cnt} | {cnt/unique_count*100:.1f}% |")
lines.append("")

# 公式表格
lines.append("## Formulas")
lines.append("")
lines.append("| 序号 | 原始文本 | 来源文件 | 出现次数 | 状态 |")
lines.append("|---|---|---|---|---|")

for i, f in enumerate(unique_formulas, 1):
    latex_display = f['latex']
    # 转义 markdown 特殊字符
    latex_display = latex_display.replace('|', '\\|').replace('`', '\\`')
    # 截断过长文本
    if len(latex_display) > 100:
        latex_display = latex_display[:97] + '...'
    lines.append(f"| {i} | `{latex_display}` | {f['file']}:{f['line']} | {f['count']} | UNVERIFIED |")

lines.append("")
lines.append("---")
lines.append("")
lines.append("## Notes")
lines.append("")
lines.append(f"1. **169/{unique_count} 是此前漏统计**: Previous FORMULA_AUDIT.md only listed 169 formulas, while _formulas_merged.json contains {unique_count} unique formulas.")
lines.append("2. **UNVERIFIED status**: All formulas are marked UNVERIFIED because sympy is not installed in this environment.")
lines.append("3. **Duplicates**: Some formulas appear in both auditor and lead sources with/without $$ delimiters. All duplicates are listed with their occurrence count.")
lines.append("4. **No numerical verification**: Formula correctness has not been validated (no unit tests, no symbolic verification).")
lines.append("5. **Formula types**: Most formulas are LaTeX math expressions, either inline ($...$) or block ($$...$$).")
lines.append("")
lines.append(f"## Generation Info")
lines.append(f"- Source: `_formulas_merged.json` ({total_raw} entries, {unique_count} unique)")
lines.append(f"- Script: `scripts/rebuild_formula_audit.py`")
lines.append(f"- Date: 2026-11-30")
lines.append("")

# 6. 写入文件
with open(OUT_DIR / 'FORMULA_AUDIT.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))

print(f"Wrote {OUT_DIR / 'FORMULA_AUDIT.md'}")
print(f"Total lines: {len(lines)}")
print(f"Total formulas covered: {unique_count}")
