# -*- coding: utf-8 -*-
"""Lead 独立复算：来源 A（10.1007/BF02349516）的有醚/无醚配对分析。

CALIBER_CARD（zip 7 字段）
1. 量: logD = log10(D)，D 为线性分配比（原始 obsDvaluesValue 是线性 D）；
        对比量 ΔlogD = logD(有醚) − logD(无醚)，同一金属。
2. 比较方向: 正 Δ 表示有醚配体对较轻稀土/该金属的萃取更强。方向不取绝对值、不反转。
3. 符号约定: log10；D = 有机相/水相浓度比；无 logα 反向。
4. 统计: 仅描述统计（中位、范围、符号计数）；二项检验为辅助；**不做推断性强结论**。
5. 来源: F:/偷偷做点东西/关键金属数据资料等24项文件/all_data_<Metal>.csv，
         DOI 子串匹配 10.1007/BF02349516；原始数据未改动。
6. 独立 n: 独立单位 = **金属（14 个镧系）**；每金属 1–3 个测量，非独立实验。
7. 阈值: 无预定义显著性阈值；关键检查是「两组 logD 是否都在可测区间」（地板效应检查）。

可复现: python scripts/c219_lead_srcA_recompute.py
"""
import collections
import csv
import glob
import io
import math
import statistics
import sys

DIR = r"F:/偷偷做点东西/关键金属数据资料等24项文件"
DOI_KEY = "BF02349516"
ETHER = "DMDPDGA"
NOETHER = "N-N-dimethyl-N-N-diphenylpropanediamide"


def s(v):
    return "" if v is None else str(v).strip()


def load():
    rows = []
    for f in sorted(glob.glob(DIR + "/all_data_*.csv")):
        with io.open(f, encoding="utf-8", errors="ignore") as fh:
            rows += [r for r in csv.DictReader(fh) if DOI_KEY in s(r.get("DOI"))]
    return rows


def main():
    rows = load()
    print(f"来源 A 行数: {len(rows)}")

    # 分组：金属 × 组 → logD 列表
    G = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in rows:
        nm = s(r.get("Extractant_Name"))
        v = s(r.get("obsDvaluesValue"))
        if not v or v == "nan":
            continue
        try:
            d = float(v)
        except ValueError:
            continue
        if d <= 0:
            continue
        key = "ether" if nm == ETHER else ("noether" if nm == NOETHER else None)
        if key is None:
            continue
        G[key][s(r.get("Metal_Name"))].append(math.log10(d))

    # ---- 1. 逐金属配对 ----
    print()
    print(f"{'金属':4s} {'n_醚':>4s} {'n_无':>4s} {'logD_醚':>8s} {'logD_无':>8s} {'ΔlogD':>8s}")
    print("-" * 46)
    deltas = []
    for m in sorted(set(G["ether"]) | set(G["noether"])):
        e = G["ether"].get(m, [])
        n = G["noether"].get(m, [])
        if not e or not n:
            print(f"{m:4s} {len(e):4d} {len(n):4d}  NOT_PAIRED")
            continue
        me, mn = statistics.mean(e), statistics.mean(n)
        d = me - mn
        deltas.append((m, d))
        print(f"{m:4s} {len(e):4d} {len(n):4d} {me:8.3f} {mn:8.3f} {d:+8.3f}")

    print("-" * 46)
    if not deltas:
        print("无配对金属")
        return 1
    ds = [d for _, d in deltas]
    med = statistics.median(ds)
    pos = sum(1 for d in ds if d > 0)
    neg = sum(1 for d in ds if d < 0)
    print(f"配对金属 {len(ds)}  中位 ΔlogD {med:+.3f}  范围 [{min(ds):+.3f},{max(ds):+.3f}]")
    print(f"符号: 正 {pos} / 负 {neg}")

    # ---- 2. 地板效应检查（关键）----
    print()
    print("=" * 60)
    print("★ 关键检查：两组的 logD 是否都在可测区间（地板效应）")
    print("=" * 60)
    for key in ("ether", "noether"):
        means = [statistics.mean(v) for v in G[key].values() if v]
        print(f"  {key:8s}: 金属 {len(means)}  logD 中位 {statistics.median(means):+.3f}  "
              f"范围 [{min(means):+.3f},{max(means):+.3f}]  SD {statistics.pstdev(means):.3f}")

    # ---- 3. 主终点 logα(Nd/Dy) ----
    print()
    print("=" * 60)
    print("项目主终点 logα(Nd/Dy) = logD_Nd − logD_Dy")
    print("=" * 60)
    res = {}
    for key in ("ether", "noether"):
        nd, dy = G[key].get("Nd"), G[key].get("Dy")
        if nd and dy:
            v = statistics.mean(nd) - statistics.mean(dy)
            res[key] = v
            print(f"  {key:8s}: logα(Nd/Dy) = {v:+.3f}")
    if len(res) == 2:
        print(f"  **两组差 = {res['ether'] - res['noether']:+.3f}**")

    # ---- 4. 温度检查 ----
    print()
    print("==" * 30)
    print("温度检查（是否两组条件不同）")
    print("=" * 60)
    for key, name in (("ether", ETHER), ("noether", NOETHER)):
        ts = collections.Counter(s(r.get("obsTempsValue")) for r in rows
                                 if s(r.get("Extractant_Name")) == name)
        print(f"  {key:8s}: 温度 {dict(ts)}")

    # ---- 5. 二项检验 ----
    print()
    n = len(ds)
    p = sum(math.comb(n, i) for i in range(max(pos, neg), n + 1)) / (2 ** n)
    print(f"二项检验（H0 正负各半）: 单尾 p = {p:.6f}  （n={n}）")
    print()
    print("⚠ 注意：上表 14/14 同号，但**两组 logD 量级差 2–3 个数量级**")
    print("   且无醚组 logD 集中在 0.002–0.065（接近地板）⇒ 需检查是否为检测下限效应")
    return 0


if __name__ == "__main__":
    sys.exit(main())
