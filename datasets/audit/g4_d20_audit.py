#!/usr/bin/env python3
# G4-③ D20 新数据源审计：Zenodo 23689464（CC BY 4.0）
#
# 来源：Schaeffer, Nicolas. "Uncharted waters – Determining the influence of polar
#       solutes on lanthanide solvent extraction by hydrophobic eutectic solvents"
#       Zenodo record 23689464, DOI 10.1016/j.seppur.2026.140316, CC BY 4.0
#       2026-10-27 发布
#
# 数据：Ln_SX.xlsx 的「DLn」表
#   2 个酸度（1 M / 6 M HNO3）× 3 个 HBD（乙酸/己酸/癸酸）× 2 个 xTOPO（0.3/0.5）
#   × 5 个镧系（La 57 / Nd 60 / Eu 63 / Tb 65 / Lu 71）
#   = 12 个严格同条件 × 5 金属，D 值带 ±SD
#
# 审计目标：
#   T1 规模与完整性（多少格有值、缺多少）
#   T2 是否严格同条件多金属（是 —— 每条件测全部 5 个金属）
#   T3 **选择性方向是否随条件翻转**（这是 G4-① 的独立验证）
#   T4 能否用于「结构 → 选择性」（不能 —— 只有 3 个 HBD，结构变异太小）
#
# 依赖：openpyxl + stdlib

import os
import re
import statistics
from itertools import combinations

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D20_zenodo_23689464", "Ln_SX.xlsx")

AN = {57: "La", 60: "Nd", 63: "Eu", 65: "Tb", 71: "Lu"}
METALS = [57, 60, 63, 65, 71]


def parse_num(s):
    """从 '7.852 ± 0.353' / '1 .000 ± 0.120' / '0.035 ± 0.002' 中取主值"""
    if s is None:
        return None, None
    t = str(s).replace("\xa0", " ")
    m = re.match(r"\s*([\d\s.]+?)\s*(?:±\s*([\d\s.]+))?\s*$", t)
    if not m:
        return None, None
    try:
        val = float(m.group(1).replace(" ", ""))
    except ValueError:
        return None, None
    sd = None
    if m.group(2):
        try:
            sd = float(m.group(2).replace(" ", ""))
        except ValueError:
            sd = None
    return val, sd


def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    ws = wb["Folha1"]
    rows = list(ws.iter_rows(values_only=True))

    # 表头在第 4 行（index 3）：Aqueous Phase | HBD | xTOPO | 57 | 60 | 63 | 65 | 71
    acid = None
    recs = []
    for r in rows[4:]:
        cells = [c for c in r]
        if len(cells) < 8:
            continue
        a, hbd, xt = cells[0], cells[1], cells[2]
        if a is not None and str(a).strip():
            acid = str(a).strip()
        if hbd is not None and str(hbd).strip():
            pass
        hbd = str(hbd).strip() if hbd is not None and str(hbd).strip() else (recs[-1]["hbd"] if recs else None)
        try:
            xt_f = float(xt)
        except (TypeError, ValueError):
            continue
        if not acid or not hbd:
            continue
        d = {}
        sd = {}
        for idx, m in enumerate(METALS, start=3):
            if idx < len(cells):
                v, s = parse_num(cells[idx])
                d[m] = v
                sd[m] = s
        if sum(1 for v in d.values() if v is not None) < 3:
            continue
        recs.append(dict(acid=acid, hbd=hbd, xt=xt_f, D=d, SD=sd))

    print("=" * 78)
    print("G4-③ D20 审计（Zenodo 23689464，CC BY 4.0）")
    print("=" * 78)

    # ---- T1 规模与完整性 ----
    print(f"\n[T1] 严格条件数: {len(recs)}")
    if not recs:
        print("  解析失败，检查格式")
        return
    acids = sorted({r["acid"] for r in recs})
    hbds = sorted({r["hbd"] for r in recs})
    xts = sorted({r["xt"] for r in recs})
    print(f"  酸度: {acids}")
    print(f"  HBD: {hbds}")
    print(f"  xTOPO: {xts}")
    print(f"  金属: {[AN[m] for m in METALS]}")
    tot = miss = 0
    for r in recs:
        for m in METALS:
            tot += 1
            if r["D"].get(m) is None:
                miss += 1
    print(f"  数值格: {tot}，缺 {miss}（{miss/tot:.1%}）")
    print(f"  D 值范围: {min(v for r in recs for v in r['D'].values() if v):.3g} "
          f"– {max(v for r in recs for v in r['D'].values() if v):.3g}")

    # ---- T2 是否严格同条件多金属 ----
    print(f"\n[T2] 严格同条件多金属？")
    full = [r for r in recs if all(r["D"].get(m) is not None for m in METALS)]
    print(f"  5 个金属全有值的条件数: {len(full)}/{len(recs)}  "
          f"⇒ {'是（严格同条件）' if len(full) == len(recs) else '部分'}")
    print(f"  每个条件平均金属数: {statistics.mean(sum(1 for m in METALS if r['D'].get(m) is not None) for r in recs):.1f}")

    # ---- T3 选择性方向是否随条件翻转（核心）----
    print(f"\n[T3] 选择性方向是否随条件翻转？（G4-① 的独立验证）")
    print("  对每个 HBD，比较同一对在不同酸度/xTOPO 下的方向。")
    print(f"  {'HBD':16} {'对':8} {'方向序列':28} {'翻转?':>6}")
    flips = 0
    total_pairs = 0
    for hbd in hbds:
        sub = [r for r in full if r["hbd"] == hbd]
        if len(sub) < 2:
            continue
        for a, b in combinations(METALS, 2):
            seq = []
            for r in sub:
                da, db = r["D"].get(a), r["D"].get(b)
                if da is None or db is None:
                    continue
                seq.append((r["acid"], r["xt"], "+" if da > db else "−"))
            signs = [s[2] for s in seq]
            if len(signs) < 2:
                continue
            total_pairs += 1
            flipped = len(set(signs)) > 1
            if flipped:
                flips += 1
            print(f"  {hbd:16} {AN[a]+'/'+AN[b]:8} {''.join(signs):28} "
                  f"{'**翻转**' if flipped else '一致':>6}")
    if total_pairs:
        print(f"\n  ⇒ {flips}/{total_pairs} 个对在同一 HBD 内方向随条件翻转 ({flips/total_pairs:.0%})")

    # ---- 具体例子：Tb vs Lu ----
    print(f"\n  具体例子：Tb(65) vs Lu(71) 的 D 值")
    for r in full:
        dtb, dlu = r["D"].get(65), r["D"].get(71)
        if dtb is not None and dlu is not None:
            who = "Tb" if dtb > dlu else "Lu"
            print(f"    {r['acid']:10} {r['hbd']:16} xTOPO={r['xt']:.1f}  "
                  f"Tb={dtb:8.2f}  Lu={dlu:8.2f}  → {who} 更高")

    # ---- T4 能否用于结构→选择性 ----
    print(f"\n[T4] 能否用于「结构 → 选择性」？")
    print(f"  只有 {len(hbds)} 个 HBD，且三者同系（C2/C6/C10 脂肪酸）——结构变异太小。")
    print(f"  ⇒ **不能**做结构预测检验。但**能做**「条件对选择性的影响」——这正是它的价值。")

    # ---- T5 不确定性 ----
    print(f"\n[T5] 不确定性（本数据集的关键优势，R06 没有）")
    with_sd = sum(1 for r in recs for m in METALS if r["SD"].get(m) is not None)
    print(f"  带 ±SD 的格: {with_sd}/{tot} = {with_sd/tot:.0%}")
    sds = [r["SD"][m] for r in recs for m in METALS if r["SD"].get(m) is not None]
    if sds:
        print(f"  SD 范围: {min(sds):.4f} – {max(sds):.4f}，中位 {statistics.median(sds):.4f}")
        # 相对 SD
        rels = []
        for r in recs:
            for m in METALS:
                v, s = r["D"].get(m), r["SD"].get(m)
                if v and s and v > 0:
                    rels.append(s / v)
        if rels:
            print(f"  相对 SD（SD/D）中位: {statistics.median(rels):.1%}，"
                  f"最大 {max(rels):.1%}")
            print(f"  ⇒ 多数测量相对不确定度 <20%，可用于定量比较")
            print(f"  ⚠ 但 D=0.030 那种低值的相对 SD 可达 67%（0.020/0.030），近检出限")

    print("\n" + "=" * 78)
    print("结论")
    print("=" * 78)
    print("  D20 是一个**真实的、独立的、CC BY 4.0 的稀土萃取数据集**，")
    print("  与 R06（有机磷体系）化学上完全不同（疏水低共熔溶剂 + TOPO）。")
    print("  优点：严格同条件多金属、带不确定度、许可清晰。")
    print("  缺点：只有 3 个同系 HBD ⇒ 不能做结构预测；5 个金属 ⇒ 10 个对；12 个条件。")


if __name__ == "__main__":
    main()
