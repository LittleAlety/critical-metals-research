# -*- coding: utf-8 -*-
"""统计将要上传的文件数与字节数（只读，不上传）。"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDE_TOP = {".git", "datasets/raw", "datasets/processed"}
EXCLUDE_NAMES = {"MANIFEST.sha256.lock"}
EXCLUDE_DIRS = {"__pycache__", "_selftest"}

n = 0
b = 0
big = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
    rel_dir = os.path.relpath(dirpath, ROOT).replace(os.sep, "/")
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
        full = os.path.join(dirpath, fn)
        try:
            sz = os.path.getsize(full)
        except OSError:
            continue
        n += 1
        b += sz
        if sz > 500_000:
            big.append((sz, rel))

sys.stdout.write(f"files={n}  bytes={b:,}\n")
sys.stdout.write("大文件 (>500KB):\n")
for sz, rel in sorted(big, reverse=True)[:15]:
    sys.stdout.write(f"  {sz:>12,}  {rel}\n")
