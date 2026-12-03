#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
update_manifest.py — 重建 MANIFEST.sha256
======================================
CALIBER_CARD
  C  Context      : 项目完整性清单，每次批量改动后需重建。
  A  Assumption   : 清单覆盖仓库内全部文件（排除 .git / __pycache__ / 自身）。
  L  Limitation   : 不记录目录；不记录 git 状态（git 状态另见 BASELINE_MANIFEST）。
  I  Input        : 仓库工作区
  B  Bounds       : 覆盖写 MANIFEST.sha256
  E  Expectation  : 每行 "sha256  path"，按 path 排序。
  R  Reproduce    : python scripts/update_manifest.py
"""
import os
import hashlib

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".review-tmp"}
SELF = "MANIFEST.sha256"


def main():
    rows = []
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fn in files:
            if fn == SELF:
                continue
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, ".").replace(os.sep, "/")
            try:
                with open(full, "rb") as f:
                    h = hashlib.sha256(f.read()).hexdigest()
            except OSError:
                continue
            rows.append((h, rel))
    rows.sort(key=lambda x: x[1])
    with open(SELF, "w", encoding="utf-8", newline="\n") as f:
        for h, p in rows:
            f.write("%s  %s\n" % (h, p))
    print("MANIFEST 条目: %d" % len(rows))


if __name__ == "__main__":
    main()
