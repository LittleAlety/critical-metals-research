#!/usr/bin/env python3
# REV-16 审计：详细检查 Nd/Dy LORO 的每个 ref 预测
import os, collections, statistics
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")
THRESH = 0.02

def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    rows = []
    for sheet in ["training set", "validation set"]:
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        I = {h: i for i, h in enumerate(hdr) if h}
        for r in it:
            if r[I["log_D"]] is None:
                continue
            d = dict(
                fp=tuple(r[0:2048]),
                ref=r[I["reference"]],
                acid=r[I["acid c.c./M"]],
                T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]],
                rb=r[I["volume ratio of solvent b"]],
                logD=float(r[I["log_D"]]),
                el=int(r[I["Atomic Number_metal "]]),
            )
            for k in ["fr_amide", "fr_ether"]:
                v = r[I[k]] if k in I else 0
                try:
                    d[k] = float(v) if v is not None else 0.0
                except (TypeError, ValueError):
                    d[k] = 0.0
            rows.append(d)
    
    fpd = {}
    for r in rows:
        fpd.setdefault(r["fp"], r)
    
    pk = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        k = (r["ref"], r["fp"], r["acid"], r["T"], r["ra"], r["rb"])
        pk[k][r["el"]].append(r["logD"])
    
    # Nd/Dy
    a, b = 60, 66
    obs = []
    for k, p in pk.items():
        d0 = fpd.get(k[1])
        if d0 is None or d0["fr_amide"] < 1 or a not in p or b not in p:
            continue
        cls = "ether" if d0["fr_ether"] > 0 else "noether"
        obs.append((k[0], cls, statistics.mean(p[a]) - statistics.mean(p[b])))
    
    refs = sorted(set(r for r, _, _ in obs))
    
    print("=" * 80)
    print("Nd/Dy LORO 逐 ref 分析")
    print("=" * 80)
    
    total_hit = total_miss = total_skip = 0
    
    for held in refs:
        train = [(c, d) for r, c, d in obs if r != held]
        test = [(c, d) for r, c, d in obs if r == held]
        
        # 定符号
        signs = {}
        for cls in ("ether", "noether"):
            v = [d for c, d in train if c == cls]
            if len(v) >= 3:
                m = statistics.median(v)
                signs[cls] = "neg" if m < -THRESH else ("pos" if m > THRESH else "flat")
        
        # 预测
        hits = misses = skips = 0
        details = []
        for c, d in test:
            if c not in signs or signs[c] == "flat":
                skips += 1
                pred = "跳过（符号不确定）"
            else:
                pred_sign = signs[c]
                ok = (pred_sign == "neg" and d < -THRESH) or (pred_sign == "pos" and d > THRESH)
                if ok:
                    hits += 1
                else:
                    misses += 1
                pred = f"{'✓' if ok else '✗'} {pred_sign}"
            details.append(f"    {c}: Δ={d:+.3f} → {pred}")
        
        total_hit += hits
        total_miss += misses
        total_skip += skips
        
        status = ""
        if hits + misses > 0:
            status = f"  命中 {hits}/{hits+misses}"
        elif skips > 0:
            status = f"  全部跳过（{skips}）"
        
        print(f"\nRef {held}（{len(test)} 个观测）{status}")
        for det in details:
            print(det)
        if signs:
            print(f"    训练集符号: ether={'neg' if signs.get('ether') == 'neg' else 'pos' if signs.get('ether') == 'pos' else 'flat'}, "
                  f"noether={'neg' if signs.get('noether') == 'neg' else 'pos' if signs.get('noether') == 'pos' else 'flat'}")
    
    print(f"\n{'=' * 80}")
    print(f"总计: 命中 {total_hit} / {total_hit + total_miss} = {100*total_hit/(total_hit+total_miss):.1f}%（跳过 {total_skip}）")
    
    # 检查是否有 ref 贡献过多
    print(f"\n{'=' * 80}")
    print("Ref 贡献度分析")
    print(f"{'=' * 80}")
    ref_contrib = collections.Counter(r for r, _, _ in obs)
    total = len(obs)
    for ref, cnt in sorted(ref_contrib.items(), key=lambda x: -x[1])[:10]:
        pct = 100 * cnt / total
        print(f"  ref {ref}: {cnt}/{total} = {pct:.1f}%")
    
    # 检查 ref 45（最大贡献者）
    print(f"\n{'=' * 80}")
    print("Ref 45 详细（最大贡献者，11 个观测）")
    print(f"{'=' * 80}")
    ref45 = [(c, d) for r, c, d in obs if r == 45]
    print(f"  类别: {collections.Counter(c for c, _ in ref45)}")
    print(f"  ΔlogD 范围: {min(d for _, d in ref45):.3f} ~ {max(d for _, d in ref45):.3f}")
    print(f"  ΔlogD 中位: {statistics.median(d for _, d in ref45):.3f}")

if __name__ == "__main__":
    main()
