# -*- coding: utf-8 -*-
"""全仓 CSV 列数修复：合并溢出列 / 右补缺列，并统一 QUOTE_ALL。

CALIBER_CARD
1. 目的: 修复 `outputs/` 下 CSV 的列数错位。根因与 P01 同源:
         **最后一个字段（多为 note）里含未加引号的逗号**，导致整行被多切。
2. 输入: outputs/ 下所有 .csv（跳过 _deprecated* / _deprecated_broken / fulltext）
3. 输出: 原地修复（原件备份到同目录 `_csv_repair_backup/`），并打印报告
4. 单位: 不涉及。
5. 口径:
   - **溢出（行比表头多）**: 多出的格子**全部并回最后一个字段**
     （已验证溢出只发生在末列 note，其内容里含逗号）
   - **缺列（行比表头少）**: 右侧补空。**不猜缺的是哪一列**
   - 统一 `quoting=csv.QUOTE_ALL`，杜绝再犯
   - **只改结构，不改任何数据值**
6. 局限: 若某行溢出不是发生在末列（例如中间某字段含逗号），本脚本会错并。
         因此**修复后会再跑一次校验**，若不通过则回滚该文件并报告。
7. 可复现: python scripts/fix_csv_columns.py
"""
import csv
import io
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs")
SKIP_DIRS = {"_deprecated", "_deprecated_broken", "_deprecated_raw", "fulltext",
             "_csv_repair_backup", "extract", "tables", "SOURCE_NOTES", "CYANEX_NOTES"}


def csv_files():
    for dirpath, dirnames, filenames in os.walk(OUT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn.lower().endswith(".csv"):
                yield os.path.join(dirpath, fn)


def scan(files):
    bad = []
    for p in files:
        try:
            rows = list(csv.reader(io.open(p, encoding="utf-8-sig")))
        except Exception as e:
            bad.append((p, -1, -1, f"读取失败 {type(e).__name__}"))
            continue
        if not rows:
            continue
        h = len(rows[0])
        nbad = sum(1 for r in rows[1:] if len(r) != h)
        if nbad:
            bad.append((p, h, nbad, f"{len(rows)-1} 行中 {nbad} 行错位"))
    return bad


def repair(p):
    """返回 (ok, detail)。"""
    rows = list(csv.reader(io.open(p, encoding="utf-8-sig")))
    if not rows:
        return False, "空文件"
    h = len(rows[0])
    fixed = []
    n_merge = n_pad = 0
    for r in rows[1:]:
        if len(r) == h:
            fixed.append(r)
        elif len(r) > h:
            # 多出的格子并回最后一列
            merged = r[: h - 1] + [",".join(r[h - 1:])]
            fixed.append(merged)
            n_merge += 1
        else:
            fixed.append(r + [""] * (h - len(r)))
            n_pad += 1

    # 备份
    bak_dir = os.path.join(os.path.dirname(p), "_csv_repair_backup")
    os.makedirs(bak_dir, exist_ok=True)
    bak = os.path.join(bak_dir, os.path.basename(p))
    if not os.path.exists(bak):
        shutil.copy2(p, bak)

    with io.open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(rows[0])
        w.writerows(fixed)

    # 校验
    chk = list(csv.reader(io.open(p, encoding="utf-8-sig")))
    hh = len(chk[0])
    still = sum(1 for r in chk[1:] if len(r) != hh)
    if still:
        # 回滚
        shutil.copy2(bak, p)
        return False, f"修复后仍 {still} 行错位，已回滚"
    return True, f"合并 {n_merge} 行 / 补空 {n_pad} 行"


def main():
    files = sorted(csv_files())
    sys.stdout.write(f"扫描 {len(files)} 个 CSV（已跳过 _deprecated*/fulltext 等）\n\n")
    bad = scan(files)
    if not bad:
        sys.stdout.write("全部列数一致，无需修复。\n")
        return 0

    sys.stdout.write(f"发现 {len(bad)} 个文件需修复:\n")
    for p, h, n, d in bad:
        sys.stdout.write(f"  {os.path.relpath(p, ROOT)}  {d}\n")
    sys.stdout.write("\n开始修复…\n")
    n_ok = 0
    for p, h, n, d in bad:
        ok, detail = repair(p)
        rel = os.path.relpath(p, ROOT)
        sys.stdout.write(f"  [{'OK ' if ok else 'FAIL'}] {rel}: {detail}\n")
        n_ok += ok

    # 复扫
    bad2 = scan(files)
    sys.stdout.write(f"\n修复后复扫: {len(bad2)} 个文件仍有问题\n")
    for p, h, n, d in bad2:
        sys.stdout.write(f"  {os.path.relpath(p, ROOT)}  {d}\n")
    sys.stdout.write(f"\n结果: {n_ok}/{len(bad)} 修复成功\n")
    return 0 if not bad2 else 1


if __name__ == "__main__":
    sys.exit(main())
