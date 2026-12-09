#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_verify.py — 核对 PLAN E v7 数据包的完整性声明与关键数值
====================================================================
CALIBER_CARD
  C  Context      : PLAN E v7 数据包由用户生成，声称 34 项 SHA256 通过、
                    28 条方程残差、7/7 MolGen 重叠、Kajan 230 项长表。
                    本脚本独立核验每一条声明，不接受"包内自己说通过"。
  A  Assumption   : SHA256SUMS.txt 中每行格式 "<64hex>  <相对路径>"（路径可带 * 前缀）。
                    方程残差表应与本项目 printed_equations.csv 的 28 条一一对应。
  L  Limitation   : 只核验声明与数值，不重新推导物理结论。
  I  Input        : PLAN E v7 解包目录 + 本项目 PLAN_D 产物
  B  Bounds       : 只读
  E  Expectation  : 逐项核验结果
  R  Reproduce    : python scripts/pe_verify.py <解包根目录>
"""
import csv
import hashlib
import os
import re
import sys
import collections


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else None
    if not root:
        print("用法: pe_verify.py <解包根目录>")
        return 1
    root = os.path.abspath(root)
    print("=" * 84)
    print("PLAN E v7 数据包核验")
    print("=" * 84)
    print("根目录: %s" % root)

    # ---------- 1. SHA256 ----------
    print("\n【1】SHA256SUMS.txt 逐项校验")
    sp = os.path.join(root, "SHA256SUMS.txt")
    ok = bad = miss = 0
    bads = []
    misses = []
    if os.path.exists(sp):
        for line in open(sp, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+)$", line)
            if not m:
                continue
            h, p = m.group(1).lower(), m.group(2).strip()
            p = p.replace("DGA_PLAN_E_Data_Pack_v7/", "").replace("\\", "/")
            fp = os.path.join(root, p)
            if not os.path.exists(fp):
                misses.append(p)
                miss += 1
                continue
            if sha256(fp) == h:
                ok += 1
            else:
                bads.append(p)
                bad += 1
    print("  通过 %d  不符 %d  缺失 %d" % (ok, bad, miss))
    for p in bads[:6]:
        print("    ★不符: %s" % p)
    for p in misses[:6]:
        print("    ★缺失: %s" % p)

    # ---------- 2. 声明的行数 vs 实际 ----------
    print("\n【2】各文件的实际行数")
    claims = {
        "audit/PE00_28_equation_table_residuals.csv": 28,
        "audit/molgen_sample_overlap.csv": 7,
        "normalized/kajan_numeric_long.csv": 230,
        "repo_snapshot/kajan_slopes.csv": 46,
        "repo_snapshot/kajan_thermodynamics.csv": 184,
        "repo_snapshot/liu_printed_equations.csv": 28,
        "external/MolGen_DGA_inspected_sample.csv": 7,
        "external/FreeSolv_selected_references.csv": 9,
        "sources/resource_registry.csv": 18,
        "hypotheses/H01_H17_PLAN_D_frozen.csv": 17,
    }
    for rel, claim in sorted(claims.items()):
        fp = os.path.join(root, rel)
        if not os.path.exists(fp):
            print("  %-52s 声称 %-4s 【文件缺失】" % (rel[:52], claim))
            continue
        with open(fp, encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        n = len(rows)
        flag = "OK" if n == claim else ("★数据行 %d" % n)
        print("  %-52s 声称 %-4s 实际数据行 %-4d %s" % (rel[:52], claim, n, flag))

    # ---------- 3. MolGen 重叠 ----------
    print("\n【3】MolGen 重叠审计（声称 7/7 有重叠候选）")
    p = os.path.join(root, "audit/molgen_sample_overlap.csv")
    if os.path.exists(p):
        rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
        cols = list(rows[0].keys()) if rows else []
        print("  列: %s" % cols)
        hitcol = None
        for c in cols:
            if "overlap" in c.lower() or "hit" in c.lower() or "match" in c.lower():
                hitcol = c
                break
        if hitcol:
            hits = sum(1 for r in rows if str(r.get(hitcol, "")).strip()
                       not in ("", "NO", "no", "False", "false", "0"))
            print("  判为有重叠候选: %d/%d" % (hits, len(rows)))
        for r in rows[:3]:
            print("    %s" % {k: v[:40] for k, v in list(r.items())[:6]})

    # ---------- 4. 方程残差与本项目一致性 ----------
    print("\n【4】28 条方程残差表 vs 本项目 printed_equations.csv")
    pe = os.path.join(root, "audit/PE00_28_equation_table_residuals.csv")
    mine = "PLAN_D/normalized/printed_equations.csv"
    if os.path.exists(pe) and os.path.exists(mine):
        per = list(csv.DictReader(open(pe, encoding="utf-8-sig")))
        print("  包内列: %s" % list(per[0].keys()))
        mrows = list(csv.DictReader(open(mine, encoding="utf-8-sig")))
        mmap = {}
        for r in mrows:
            mmap[(r["source"], r["metal"])] = (float(r["slope_n"]),
                                              float(r["intercept_b"]))
        print("  本项目 printed_equations.csv: %d 行" % len(mrows))
        # 尝试匹配
        matched = 0
        mism = []
        for r in per:
            src = next((r[k] for k in r if "source" in k.lower() or "fig" in k.lower()), "")
            metal = next((r[k] for k in r if "metal" in k.lower()), "")
            sp_ = next((r[k] for k in r if "slope" in k.lower()), "")
            ip_ = next((r[k] for k in r if "intercept" in k.lower()), "")
            key = None
            for k2, v2 in mmap.items():
                if k2[1] == metal and (("Liu2020" in str(src) and k2[0] == "Liu2020")
                                      or ("Liu2022" in str(src) and k2[0] == "Liu2022")):
                    key = k2
                    break
            if key is None:
                continue
            try:
                if abs(float(sp_) - mmap[key][0]) < 0.005 and \
                   abs(float(ip_) - mmap[key][1]) < 0.005:
                    matched += 1
                else:
                    mism.append((key, float(sp_), mmap[key][0], float(ip_), mmap[key][1]))
            except ValueError:
                continue
        print("  可匹配并完全一致: %d；不一致: %d" % (matched, len(mism)))
        for x in mism[:5]:
            print("    ★%s 包(%s,%s) vs 本项目(%s,%s)" % (x[0], x[1], x[3], x[2], x[4]))
    else:
        print("  【缺少可比文件】")

    # ---------- 5. 假设登记表 ----------
    print("\n【5】H01–H17 冻结表")
    p = os.path.join(root, "hypotheses/H01_H17_PLAN_D_frozen.csv")
    if os.path.exists(p):
        rows = list(csv.DictReader(open(p, encoding="utf-8-sig")))
        print("  列: %s" % list(rows[0].keys()))
        vc = next((c for c in rows[0] if "verdict" in c.lower() or "status" in c.lower()), None)
        if vc:
            cnt = collections.Counter(r[vc] for r in rows)
            for k, v in sorted(cnt.items()):
                print("    %-28s %d" % (k[:28], v))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
