#!/usr/bin/env python3
"""
REPO_CONSISTENCY_AUDIT.py
全仓一致性自检（只读，不改文件）
"""

import csv
import json
import os
from pathlib import Path
from collections import defaultdict

REPO = Path(__file__).parent.parent
OUT_DIR = REPO / 'outputs'
NOMAP_PATH = OUT_DIR / 'NAMING_MAP.md'

# ============================================================
# 1. CSV 列数一致性
# ============================================================
def audit_csv_column_consistency():
    results = []
    csv_files = sorted(OUT_DIR.rglob('*.csv'))
    for csv_path in csv_files:
        rel = csv_path.relative_to(REPO)
        try:
            with open(csv_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                rows = list(reader)
            if not rows:
                continue
            header_len = len(rows[0])
            n_rows = len(rows) - 1  # exclude header
            bad_rows = 0
            for i, row in enumerate(rows[1:], start=2):
                if len(row) != header_len:
                    bad_rows += 1
            results.append({
                'file': str(rel),
                'header_cols': header_len,
                'n_rows': n_rows,
                'bad_rows': bad_rows,
            })
        except Exception as e:
            results.append({
                'file': str(rel),
                'header_cols': 'ERR',
                'n_rows': 0,
                'bad_rows': f'ERROR: {e}',
            })
    return results


# ============================================================
# 2. MODEL_LADDER.csv 内部一致性
# ============================================================
def audit_model_ladder():
    path = OUT_DIR / 'c217' / 'MODEL_LADDER.csv'
    if not path.exists():
        return {'error': 'MODEL_LADDER.csv not found'}
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    models = sorted(set(r['model_id'] for r in rows))
    splits = sorted(set(r['split'] for r in rows))
    n_total = len(rows)
    expected = len(models) * len(splits)
    # Check N/A rows
    na_rows = [r for r in rows if r['MAE'] == 'N/A']
    # Check B5/B6/B7 N/A consistency
    b5b6b7 = [r for r in rows if r['model_id'] in ('B5', 'B6', 'B7')]
    return {
        'models': models,
        'splits': splits,
        'n_rows': n_total,
        'expected_model_x_split': expected,
        'na_rows': len(na_rows),
        'b5b6b7': [{'model_id': r['model_id'], 'split': r['split'], 'MAE': r['MAE'], 'note': r['note'][:60]} for r in b5b6b7],
    }


# ============================================================
# 3. 跨文件数字一致性
# ============================================================
def audit_number_consistency():
    checks = {
        '4761': ['C211/PAIRS_REBUILT.csv', 'C217/MODEL_LADDER.csv', 'C217/SPLIT_RESULTS.json', 'C218/LIGAND_DESIGN.csv'],
        '0.783': ['C215_exec/LB_SOURCE_LEVEL.csv', 'C217/MODEL_LADDER.csv', 'C217/C217_MODEL_REPORT.md'],
        '168': ['C217/MODEL_LADDER.csv', 'C217/C217_MODEL_REPORT.md'],
        '31': ['C217/MODEL_LADDER.csv', 'C217/SPLIT_RESULTS.json', 'C217/C217_MODEL_REPORT.md'],
    }
    results = []
    for number, files in checks.items():
        for filepath in files:
            full = REPO / 'outputs' / filepath
            found = False
            if full.suffix == '.csv':
                try:
                    with open(full, 'r', encoding='utf-8') as f:
                        content = f.read()
                    found = number in content
                except Exception:
                    found = 'ERR'
            elif full.suffix == '.json':
                try:
                    with open(full, 'r', encoding='utf-8') as f:
                        content = f.read()
                    found = number in content
                except Exception:
                    found = 'ERR'
            elif full.suffix == '.md':
                try:
                    with open(full, 'r', encoding='utf-8') as f:
                        content = f.read()
                    found = number in content
                except Exception:
                    found = 'ERR'
            else:
                found = 'SKIP'
            results.append({
                'number': number,
                'file': filepath,
                'found': found,
            })
    return results


# ============================================================
# 4. NAMING_MAP.md vs 实际目录
# ============================================================
def audit_naming_map():
    if not NOMAP_PATH.exists():
        return {'error': 'NAMING_MAP.md not found'}
    with open(NOMAP_PATH, 'r', encoding='utf-8') as f:
        content = f.read()
    # Extract expected dirs from NAMING_MAP.md
    expected_dirs = []
    for line in content.splitlines():
        line = line.strip()
        if line.startswith('## ') or line.startswith('# '):
            # e.g. "## outputs/c210 — xxx"
            part = line.split('—')[0].strip()
            part = part.lstrip('#').strip()
            if part.startswith('outputs/'):
                expected_dirs.append(REPO / part)
        elif line.startswith('- `outputs/'):
            # e.g. "- `outputs/c210` ..."
            part = line.split('`')[1].strip()
            expected_dirs.append(REPO / part)
    # Deduplicate
    expected_dirs = sorted(set(expected_dirs))
    results = []
    for d in expected_dirs:
        exists = d.exists()
        n_files = len(list(d.rglob('*'))) if exists else 0
        results.append({
            'expected_dir': str(d.relative_to(REPO)),
            'exists': exists,
            'n_files': n_files,
        })
    return results


# ============================================================
# 5. 截断文件检测
# ============================================================
def audit_truncated_files():
    # Get all files in outputs/
    all_files = [p for p in OUT_DIR.rglob('*') if p.is_file()]
    # Group by directory and extension
    by_dir_ext = defaultdict(list)
    for p in all_files:
        by_dir_ext[(p.parent, p.suffix.lower())].append((p.name, p.stat().st_size))
    results = []
    for (dir_path, ext), files in by_dir_ext.items():
        if len(files) < 3:
            continue
        sizes = [s for _, s in files]
        median = sorted(sizes)[len(sizes)//2]
        threshold = max(1024, median * 0.1)  # 10% of median, at least 1KB
        for name, size in files:
            if size < threshold and size > 0:
                results.append({
                    'file': str(dir_path.relative_to(REPO) / name),
                    'size_bytes': size,
                    'median_bytes': median,
                    'ratio': f'{size/median:.2%}' if median > 0 else 'N/A',
                })
    return results


# ============================================================
# Main
# ============================================================
if __name__ == '__main__':
    print("=== CSV Column Consistency ===")
    csv_results = audit_csv_column_consistency()
    bad_csvs = [r for r in csv_results if isinstance(r['bad_rows'], int) and r['bad_rows'] > 0]
    print(f"Total CSVs: {len(csv_results)}")
    print(f"CSVs with column mismatches: {len(bad_csvs)}")
    for r in bad_csvs:
        print(f"  {r['file']}: header={r['header_cols']}, rows={r['n_rows']}, bad={r['bad_rows']}")
    if not bad_csvs:
        print("  (none)")
    # Save full CSV report
    with open(OUT_DIR / 'CSV_COLUMN_AUDIT.json', 'w', encoding='utf-8') as f:
        json.dump(csv_results, f, indent=2, ensure_ascii=False)
    print(f"Wrote outputs/CSV_COLUMN_AUDIT.json")

    print("\n=== MODEL_LADDER.csv Internal Consistency ===")
    ladder = audit_model_ladder()
    print(json.dumps(ladder, indent=2, ensure_ascii=False))

    print("\n=== Cross-file Number Consistency ===")
    num_results = audit_number_consistency()
    inconsistencies = [r for r in num_results if r['found'] is False]
    print(f"Checks: {len(num_results)}, inconsistencies: {len(inconsistencies)}")
    for r in inconsistencies:
        print(f"  Number '{r['number']}' NOT found in {r['file']}")
    if not inconsistencies:
        print("  (all consistent)")

    print("\n=== NAMING_MAP.md vs Actual Dirs ===")
    nomap = audit_naming_map()
    missing = [r for r in nomap if not r['exists']]
    print(f"Expected dirs: {len(nomap)}, missing: {len(missing)}")
    for r in missing:
        print(f"  MISSING: {r['expected_dir']}")
    if not missing:
        print("  (all exist)")

    print("\n=== Truncated Files ===")
    trunc = audit_truncated_files()
    print(f"Suspiciously small files: {len(trunc)}")
    for r in trunc[:20]:
        print(f"  {r['file']}: {r['size_bytes']} bytes (median {r['median_bytes']}, {r['ratio']})")
    if not trunc:
        print("  (none)")

    # Save full audit
    full_audit = {
        'csv_column': csv_results,
        'model_ladder': ladder,
        'number_consistency': num_results,
        'naming_map': nomap,
        'truncated_files': trunc,
    }
    with open(OUT_DIR / 'REPO_CONSISTENCY_AUDIT.json', 'w', encoding='utf-8') as f:
        json.dump(full_audit, f, indent=2, ensure_ascii=False)
    print(f"\nWrote outputs/REPO_CONSISTENCY_AUDIT.json")
    print("\nDone.")
