#!/usr/bin/env python3
"""P00 数据收集脚本"""
import os, re, collections, json, hashlib
from pathlib import Path

ROOT = Path("F:/偷偷做点东西/Critical-Metals-Research-v0.2")
OUT = ROOT / "outputs" / "p00"
OUT.mkdir(parents=True, exist_ok=True)

# 1. 所有文件（排除 .git）
all_files = []
for root, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d != '.git']
    for f in files:
        p = Path(root) / f
        rel = p.relative_to(ROOT)
        all_files.append((str(rel), p.stat().st_size))

all_files.sort()
print(f"总文件数: {len(all_files)}")

# 2. Markdown 文件
md_files = [p for p, s in all_files if p.endswith('.md')]
print(f"Markdown 文件数: {len(md_files)}")

# 3. 数据文件
data_exts = {'.csv', '.tsv', '.json', '.xlsx', '.xls', '.sdf', '.mol', '.cif', '.xyz', '.out', '.log', '.zip'}
data_files = [(p, s) for p, s in all_files if Path(p).suffix.lower() in data_exts]
print(f"数据文件数: {len(data_files)}")

# 4. 公式收集
formulas = []
for md in md_files:
    try:
        text = (ROOT / md).read_text(encoding='utf-8', errors='ignore')
        lines = text.split('\n')
        for i, line in enumerate(lines, 1):
            if '$$' in line or '$' in line:
                formulas.append((md, i, line.strip()))
    except Exception as e:
        print(f"  读取 {md} 失败: {e}")

print(f"公式数: {len(formulas)}")

# 5. Python 脚本
py_files = [p for p, s in all_files if p.endswith('.py')]
print(f"Python 脚本数: {len(py_files)}")

# 6. Git 状态
git_status = {}
try:
    import subprocess
    result = subprocess.run(['git', 'status', '--short'], cwd=ROOT, capture_output=True, text=True, timeout=10)
    git_status['status'] = result.stdout.strip()
    result = subprocess.run(['git', 'log', '--oneline', '-5'], cwd=ROOT, capture_output=True, text=True, timeout=10)
    git_status['log'] = result.stdout.strip()
    result = subprocess.run(['git', 'branch', '-a'], cwd=ROOT, capture_output=True, text=True, timeout=10)
    git_status['branches'] = result.stdout.strip()
    result = subprocess.run(['git', 'remote', '-v'], cwd=ROOT, capture_output=True, text=True, timeout=10)
    git_status['remote'] = result.stdout.strip()
    result = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True, timeout=10)
    git_status['ls_files_count'] = len(result.stdout.strip().split('\n')) if result.stdout.strip() else 0
except Exception as e:
    git_status['error'] = str(e)

print("Git 状态已收集")

# 保存原始数据
with open(OUT / 'p00_raw_data.json', 'w', encoding='utf-8') as f:
    json.dump({
        'all_files': all_files,
        'md_files': md_files,
        'data_files': data_files,
        'formulas': formulas,
        'py_files': py_files,
        'git_status': git_status
    }, f, ensure_ascii=False, indent=2)

print("原始数据已保存到 p00_raw_data.json")
