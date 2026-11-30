# -*- coding: utf-8 -*-
"""恢复 EXPERIMENT_MATRIX.csv：把旧版 180 行数据迁移到新版 23 列表头。

CALIBER_CARD
1. 目的: doe 改矩阵表头（21 → 23 列，新增 `NaCl_conc_M` / `batch_id`）时**丢失了 180 行数据**,
         文件只剩表头（289 字节）。本脚本从 git 历史取回 21 列版本, 按列名映射到 23 列。
2. 输入: `_matrix_old.csv`（从远端 commit `7286afab56` 取回的 21 列 180 行版本）,
         当前 `outputs/c218/EXPERIMENT_MATRIX.csv` 的 23 列表头
3. 输出: `outputs/c218/EXPERIMENT_MATRIX.csv`（23 列 × 180 行）
4. 单位: 按原列。
5. 口径:
   - **按列名映射**, 不按位置 —— 位置会因插列而错位
   - 新增列 `batch_id`: **每个条件在 B01 和 B02 各出现一次**（行数 180 → 360）。
     **不能用「前 90 行 B01 / 后 90 行 B02」** —— 那会把批次与条件完全混淆，
     批次效应无法与条件效应分离
   - 新增列 `NaCl_conc_M` 按 **0.09** 填（把 I 从 0.01 提到 0.1 所需, 见 DEC-451）
   - **`pH_eq` 保持全空**（它是结果字段, 不得预填）
   - `pH_eq_measured` 保持 `N`
   - **不改任何原有数值**
6. 局限: `batch_id` 的交替分配是设计决定（非实测）; 若实际执行时按别的规则分批, 以实际为准。
7. 可复现: python scripts/c218_restore_matrix.py
"""
import csv
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c218", "EXPERIMENT_MATRIX.csv")
OLD = os.path.join(ROOT, "_matrix_old.csv")
NACL = "0.09"   # 0.01 M HCl + 0.09 M NaCl => I ≈ 0.1 M


def main():
    if not os.path.exists(OLD):
        sys.stdout.write(f"[FATAL] 找不到 {OLD}\n")
        return 1

    new_hdr = next(csv.reader(io.open(OUT, encoding="utf-8-sig")))
    old_rows = list(csv.DictReader(io.open(OLD, encoding="utf-8-sig")))
    sys.stdout.write(f"新版表头 {len(new_hdr)} 列\n")
    sys.stdout.write(f"旧版数据 {len(old_rows)} 行, 列: {len(old_rows[0])}\n")

    if not old_rows:
        sys.stdout.write("[FATAL] 旧版无数据\n")
        return 1

    missing = [c for c in new_hdr
               if c not in old_rows[0] and c not in ("NaCl_conc_M", "batch_id")]
    if missing:
        sys.stdout.write(f"[FATAL] 新版表头有旧版没有且脚本不会填的列: {missing}\n")
        return 1

    out = []
    for r in old_rows:
        for batch in ("B01", "B02"):
            row = {}
            for c in new_hdr:
                if c == "NaCl_conc_M":
                    row[c] = NACL
                elif c == "batch_id":
                    row[c] = batch
                elif c == "pH_eq":
                    row[c] = ""            # 结果字段, 必须空
                elif c == "pH_eq_measured":
                    row[c] = "N"
                else:
                    row[c] = r.get(c, "")
            out.append(row)

    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=new_hdr, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(out)

    # 自检
    chk = list(csv.reader(io.open(OUT, encoding="utf-8-sig")))
    h = len(chk[0])
    bad = [i for i, r in enumerate(chk[1:], 2) if len(r) != h]
    ph_eq_nonempty = sum(1 for r in out if r["pH_eq"].strip())
    batches = sorted({r["batch_id"] for r in out})
    assert not bad, f"列数不符 {len(bad)} 行"
    assert ph_eq_nonempty == 0, f"pH_eq 非空 {ph_eq_nonempty} 行"

    sys.stdout.write(f"\n恢复完成: {h} 列 × {len(out)} 行, 列数错位 0\n")
    sys.stdout.write(f"  pH_eq 非空: {ph_eq_nonempty} (应为 0)\n")
    sys.stdout.write(f"  批次: {batches}\n")
    sys.stdout.write(f"  NaCl_conc_M: {NACL} (把 I 从 0.01 提到约 0.1)\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
