#!/usr/bin/env python3
# G2-① 方向 A pilot：按 G2_direction_A_prereg.md 预注册的判据执行
# 关键：必须同时报告 R06 的 4 个前瞻新配体（真·样本外）
#
# 依赖：numpy + stdlib

import os
import math
import collections
import statistics

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(HERE, "..", "raw", "D16", "au2c00122_si_002.xlsx")

TARGET = (60, 66, "Nd/Dy")          # 预注册目标
CONTROL = (59, 60, "Pr/Nd")         # 对照（G1 原目标）


def load(sheet_names):
    import openpyxl
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    out = {}
    for sheet in sheet_names:
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        I = {h: i for i, h in enumerate(hdr) if h}
        rows = []
        for r in it:
            if r[I["log_D"]] is None:
                continue
            try:
                logD = float(r[I["log_D"]])
            except (TypeError, ValueError):
                continue
            # new ligands sheet 无 reference 列（2292 列 vs 2293）；ref 记为占位
            ref = r[I["reference"]] if "reference" in I else "__new_ligands__"
            rows.append(dict(
                fp=tuple(r[0:2048]), lig=r[I["ligand c.c./mM"]],
                acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                ra=r[I["volume ratio of solvent a"]], rb=r[I["volume ratio of solvent b"]],
                logD=logD, ref=ref, el=r[I["Atomic Number_metal "]]))
        out[sheet] = rows
    return out


def binom_sf(k, n, p):
    if k <= 0:
        return 1.0
    return sum(math.comb(n, i) * p**i * (1 - p)**(n - i) for i in range(k, n + 1))


def build():
    d = load(["training set", "validation set", "new ligands 1-4 as the test set"])
    main_rows = d["training set"] + d["validation set"]
    new_rows = d["new ligands 1-4 as the test set"]

    def lig_delta(rows, a, b):
        pk = collections.defaultdict(lambda: collections.defaultdict(list))
        for r in rows:
            k = (r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
            pk[k][r["el"]].append(r["logD"])
        ds = [statistics.mean(p[a]) - statistics.mean(p[b])
              for p in pk.values() if a in p and b in p]
        return statistics.mean(ds) if ds else None

    return main_rows, new_rows, lig_delta


def main():
    main_rows, new_rows, lig_delta = build()
    print(f"main rows (train+val): {len(main_rows)}")
    print(f"new-ligand rows (真·前瞻): {len(new_rows)}")

    fp2main = collections.defaultdict(list)
    for r in main_rows:
        fp2main[r["fp"]].append(r)
    fp2new = collections.defaultdict(list)
    for r in new_rows:
        fp2new[r["fp"]].append(r)
    print(f"main ligands: {len(fp2main)}   new ligands: {len(fp2new)}")

    ligs = list(fp2main.keys())
    n = len(ligs)
    X = np.array(ligs, dtype=np.float64)
    S = np.zeros((n, n))
    sums = X.sum(axis=1); D = np.dot(X, X.T)
    for i in range(n):
        for j in range(i, n):
            u = sums[i] + sums[j] - D[i, j]
            S[i, j] = S[j, i] = D[i, j] / u if u > 0 else 0.0

    def tanimoto_to(afp, B):
        a = np.array(afp, dtype=np.float64)
        inter = B @ a
        union = a.sum() + B.sum(axis=1) - inter
        return np.where(union > 0, inter / union, 0.0)

    def run_pair(a, b, name):
        print(f"\n{'='*70}\n### {name}\n{'='*70}")
        vals = {}
        for i, fp in enumerate(ligs):
            d = lig_delta(fp2main[fp], a, b)
            if d is not None:
                vals[i] = d
        if len(vals) < 10:
            print(f"FAIL: 可用配体只有 {len(vals)}，不足以检验")
            return None
        idxs = np.array(sorted(vals))
        y = np.array([vals[i] for i in idxs])
        S_sub = S[np.ix_(idxs, idxs)]
        refs = [{r["ref"] for r in fp2main[ligs[i]]} for i in idxs]
        nkeys = [len({(r["ref"], r["lig"], r["acid"], r["T"], r["ra"], r["rb"])
                      for r in fp2main[ligs[i]]}) for i in idxs]

        pos = int((y > 0.02).sum()); neg = int((y < -0.02).sum())
        base = max(pos, neg) / (pos + neg) if (pos + neg) else float("nan")

        def acc_generic(Sm, yy, k, allowed=None):
            m = len(yy); h = t = 0
            for p in range(m):
                cand = [q for q in range(m) if q != p and (allowed is None or allowed(p, q))]
                if len(cand) < 3:
                    continue
                cand = np.array(cand)
                sims = Sm[p, cand]
                o = np.argsort(-sims)[:k]
                w = sims[o]
                pred = float(np.dot(w, yy[cand][o]) / w.sum()) if w.sum() > 0 else yy[cand].mean()
                if abs(pred) > 0.02 and abs(yy[p]) > 0.02:
                    t += 1
                    if np.sign(pred) == np.sign(yy[p]):
                        h += 1
            return (h / t if t else 0.0), t

        # 主判据 1-2
        best = None
        for k in (1, 3, 5):
            acc, t = acc_generic(S_sub, y, k)
            if best is None or acc > best[1]:
                best = (k, acc, t)
        k, acc, t = best
        imp = acc - base
        print(f"[判据1] 方向准确率 = {acc:.1%}   (需 >70%)          → {'PASS' if acc > 0.70 else 'FAIL'}")
        print(f"         多数类基线 = {base:.1%}  (正{pos}/负{neg}/零{len(y)-pos-neg})")
        print(f"[判据2] 超基线 = {imp:+.1%}          (需 >=+10pp)      → {'PASS' if imp >= 0.10 else 'FAIL'}")

        # 判据 3：置换
        rng = np.random.default_rng(20261128)
        null = []
        for _ in range(500):
            perm = rng.permutation(len(y))
            a2, _t = acc_generic(S_sub[np.ix_(perm, perm)], y, k)
            null.append(a2)
        null = np.array(null)
        pv = float((null >= acc).mean())
        print(f"[判据3] 置换检验 p = {pv:.3f}  (零均值 {null.mean():.1%}, π95 {np.percentile(null,95):.1%}) "
              f"(需 <0.05)  → {'PASS' if pv < 0.05 else 'FAIL'}")

        # 判据 4：留一文献
        allow = lambda p, q: not (refs[p] & refs[q])
        best2 = None
        for k2 in (1, 3, 5):
            a2, t2 = acc_generic(S_sub, y, k2, allow)
            if best2 is None or a2 > best2[1]:
                best2 = (k2, a2, t2)
        k2, acc2, t2 = best2
        print(f"[判据4] 留一文献准确率 = {acc2:.1%} (n={t2}, k={k2})   (需 >65%)  → {'PASS' if acc2 > 0.65 else 'FAIL'}")

        # 敏感性：只用 >=2 键配体
        multi = [p for p in range(len(y)) if nkeys[p] >= 2]
        if len(multi) >= 10:
            ysub = y[multi]
            Ssub = S_sub[np.ix_(multi, multi)]
            b3 = None
            for k3 in (1, 3, 5):
                a3, t3 = acc_generic(Ssub, ysub, k3)
                if b3 is None or a3 > b3[1]:
                    b3 = (k3, a3, t3)
            k3, acc3, t3 = b3
            print(f"[敏感] 仅≥2键配体 n={len(multi)} 准确率 = {acc3:.1%} (k={k3})   (需 >60%)  → {'PASS' if acc3 > 0.60 else 'FAIL'}")
        else:
            acc3 = None
            print(f"[敏感] ≥2键配体只有 {len(multi)} 个 → INCONCLUSIVE 条件之一")

        # 前瞻新配体（真·样本外）
        print(f"\n--- R06 的 4 个前瞻新配体（不参与任何建模）---")
        newvals = {}
        for fp, rs in fp2new.items():
            d = lig_delta(rs, a, b)
            if d is not None:
                newvals[fp] = d
        print(f"新配体中可算 ΔlogD 的: {len(newvals)}/{len(fp2new)}")
        if newvals:
            # 关键：训练池必须限定在「有该对 ΔlogD 的那 58 个配体」，
            # 否则 y[o] 的索引越界（y 只有 58 个元素，X 是 93 个）。
            Xtrain = np.array([ligs[i] for i in idxs], dtype=np.float64)  # 与 y 同序
            yn = np.array(list(newvals.values()))
            Xnew = np.array(list(newvals.keys()), dtype=np.float64)
            for kk in (1, 3, 5):
                h = t = 0
                preds = []
                for p in range(len(yn)):
                    sims = tanimoto_to(Xnew[p], Xtrain)
                    o = np.argsort(-sims)[:kk]
                    w = sims[o]
                    pred = float(np.dot(w, y[o]) / w.sum()) if w.sum() > 0 else y.mean()
                    preds.append(pred)
                    if abs(pred) > 0.02 and abs(yn[p]) > 0.02:
                        t += 1
                        if np.sign(pred) == np.sign(yn[p]):
                            h += 1
                print(f"  k={kk}: 方向准确 {h}/{t} = {h/t if t else float('nan'):.0%}   "
                      f"预测={[f'{x:+.2f}' for x in preds]}  真值={[f'{v:+.2f}' for v in yn]}")
        else:
            print("  ⚠ 4 个新配体都没有该金属对的数据（前瞻测试集只测了部分金属）")

        # 汇总判定
        crit = [acc > 0.70, imp >= 0.10, pv < 0.05, acc2 > 0.65]
        if acc3 is not None:
            crit.append(acc3 > 0.60)
        verdict = "PASS" if all(crit) else ("INCONCLUSIVE" if len(multi) < 10 else "FAIL")
        print(f"\n>>> {name} 判定: **{verdict}**  (通过 {sum(crit)}/{len(crit)} 条)")
        return verdict

    v1 = run_pair(*TARGET)
    v2 = run_pair(*CONTROL)

    print(f"\n{'='*70}\n### 总结\n{'='*70}")
    print(f"预注册目标 {TARGET[2]}: {v1}")
    print(f"G1 原目标 {CONTROL[2]}: {v2}")
    print("\n注：若两者判定相同，则「换目标」不影响结论，目标变更是清白的。")


if __name__ == "__main__":
    main()
