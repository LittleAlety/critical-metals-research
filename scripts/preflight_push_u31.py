# -*- coding: utf-8 -*-
"""预演 push_via_api.collect()：确认本轮交付物都会被打包上传"""
import os

ROOT = os.path.abspath('.')
EXCLUDE_TOP = {".git", "datasets/raw", "datasets/processed",
               "outputs/p04/fulltext", "outputs/c213/fulltext",
               "outputs/p04/tables"}
EXCLUDE_NAMES = {"MANIFEST.sha256.lock"}
exclude_DIRS = {"__pycache__"}

out = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d != ".git" and d not in exclude_DIRS]
    rel_dir = os.path.relpath(dirpath, ROOT).replace("\\", "/")
    if rel_dir == ".":
        rel_dir = ""
    if any(rel_dir == x or rel_dir.startswith(x + "/") for x in EXCLUDE_TOP):
        continue
    for fn in filenames:
        if fn in EXCLUDE_NAMES:
            continue
        rel = (rel_dir + "/" + fn) if rel_dir else fn
        if any(rel == x or rel.startswith(x + "/") for x in EXCLUDE_TOP):
            continue
        out.append(rel)
out.sort()

print("total files to upload: %d" % len(out))

PREFIXES = ('outputs/u31/', 'outputs/u051_2/', 'outputs/u055/',
            'outputs/u056/', 'outputs/u058/', 'outputs/u31_review/')
want = [f for f in out if f.startswith(PREFIXES)]
print("\nu31/u051_2/u055/u056/u058/u31_review: %d" % len(want))
for f in want:
    print("   " + f)

KEYS = ('u055', 'u056', 'u054', 'u051_2', 'u058', 'append_dec_u31',
        'append_ledger_u31', 'fix_dec_paths_u31')
scripts = [f for f in out if f.startswith('scripts/') and any(k in f for k in KEYS)]
print("\nscripts: %d" % len(scripts))
for f in scripts:
    print("   " + f)

# 检查关键文件是否被排除规则漏掉
CRITICAL = [
    'outputs/u31/PLAN_U31_FINAL_REPORT.md',
    'outputs/u31/PLAN_U31_FINAL_VERDICT.json',
    'outputs/u31/PLAN_U31_LIMITATIONS.md',
    'outputs/u31/PLAN_U31_REPRODUCIBILITY_REPORT.md',
    'outputs/u31/PLAN_U31_DELIVERABLE_INDEX.md',
    'outputs/u31/PLAN_U31_SHA256SUMS',
    'outputs/u054/U054_THEORY.md',
    'outputs/u054/U054_CROSSOVER_RESOLUTION.md',
    'outputs/u057/U057_VERDICT.json',
    'outputs/u057/U057_CORRECTION_TESTABILITY.md',
    'scripts/cpfe_multimetal.py',
]
print("\ncritical files present in upload set:")
missing = 0
for c in CRITICAL:
    ok = c in out
    print("   %s  %s" % ("OK " if ok else "MISS", c))
    if not ok:
        missing += 1
print("\nmissing critical: %d" % missing)
