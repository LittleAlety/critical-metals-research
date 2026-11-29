#!/usr/bin/env python3
"""
ree_direction.py —— 稀土萃取选择性方向的粗糙判断工具（v1）

## 这是什么

给定一个**酰胺类配体**的 RDKit 描述符，判断它在 Nd/Dy（及另外 5 对）上
偏好**轻稀土**还是**重稀土**。

## 规则（唯一一条）

    fr_amide >= 2 且 fr_ether > 0  →  偏好重稀土（Dy 侧，ΔlogD < 0）
    fr_amide >= 2 且 fr_ether == 0 →  偏好轻稀土（Nd 侧，ΔlogD > 0）

## 适用范围（必须遵守）

✅ 适用：**O 给体的酰胺类配体**（双酰胺、单酰胺）
❌ 不适用：
   - 菲罗啉/BTP 类（芳香 N 给体）——W39 已验证不符
   - 有机磷类（P=O）——无数据
   - 胺类（Aliquat 等）——另一套机制
   - 中性磷类（TBP）——峰型，不是单调

## 证据强度

- 全体关联：64 个双酰胺，6/6 金属对显著（p=0.0010–0.0230）
- 柔性控制：8 对匹配对照，8/8（p=0.0078）
- 只换连接基：1 对同论文对照，4/6 对翻转（n=1）
- 组内一致：12 个同论文组，9 个一致

**⚠ 这是「方向」的判断，不是「幅度」。SF/D 的绝对值不可预测（动力学主导）。**
**⚠ 机制未解释。因果未证明。**

## 用法

    echo '{"fr_amide": 2, "fr_ether": 1}' | python ree_direction.py
    python ree_direction.py --self-test

## 依赖：stdlib only
"""

import json
import sys

# 每个金属对的实测中位 ΔlogD（D16/R06，Nd 侧为正）
PAIR_DIRECTIONS = {
    "Nd/Dy": {"ether": -1.194, "noether": +0.223, "sig": "p=0.0065"},
    "Sm/Eu": {"ether": -0.229, "noether": +0.098, "sig": "p=0.0015"},
    "Eu/Gd": {"ether": -0.119, "noether": +0.119, "sig": "p=0.0015"},
    "La/Ce": {"ether": -0.232, "noether": +0.051, "sig": "p=0.0100"},
    "Pr/Nd": {"ether": -0.222, "noether": +0.000, "sig": "p=0.0010"},
    "Gd/Tb": {"ether": -0.264, "noether": -0.075, "sig": "p=0.0230"},
}

THRESH = 0.02


def classify(fr_amide, fr_ether):
    """返回 (是否适用, 类别, 说明)"""
    if fr_amide >= 2:
        return True, ("有醚" if fr_ether > 0 else "无醚"), "双酰胺"
    if fr_amide == 1:
        # 单酰胺：只有 6 个样本，全无醚，方向 +0.497（100%）
        if fr_ether > 0:
            return False, None, "单酰胺+醚：无数据"
        return True, "无醚", "单酰胺（样本仅 6 个）"
    return False, None, "非酰胺：本规则不适用（W39）"


def predict(fr_amide, fr_ether):
    ok, cls, note = classify(fr_amide, fr_ether)
    if not ok:
        return {
            "applicable": False,
            "reason": note,
            "range": "仅适用 O 给体酰胺类配体",
            "disclaimer": "非酰胺配体（如菲罗啉/BTP、有机磷、胺类）不遵循此规则（W39 已验证）",
        }

    out = {
        "applicable": True,
        "ligand_class": cls,
        "note": note,
        "pairs": {},
        "confidence": "中（描述性规律，非机制）",
        "caveats": [
            "只给方向，不给幅度",
            "机制未解释，因果未证明",
            "单条件验证（多为 4 M HNO3）",
            "分类依赖 RDKit 描述符，未逐篇核对原文",
        ],
    }
    for pair, v in PAIR_DIRECTIONS.items():
        d = v["ether"] if cls == "有醚" else v["noether"]
        if d > THRESH:
            direction = "轻稀土优先"
        elif d < -THRESH:
            direction = "重稀土优先"
        else:
            direction = "近简并（方向不稳）"
        out["pairs"][pair] = {
            "direction": direction,
            "median_dlogD": round(d, 3),
            "significance": v["sig"],
        }
    return out


def self_test():
    """用 R06 的 64 个双酰胺做自评（但规则就是从这里来的 ⇒ 这是训练集精度，不是泛化精度）"""
    import os
    import collections
    import statistics

    here = os.path.dirname(os.path.abspath(__file__))
    xlsx = os.path.join(here, "..", "raw", "D16", "au2c00122_si_002.xlsx")
    if not os.path.exists(xlsx):
        print("跳过自检：找不到 R06 数据集")
        return

    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    rows = []
    for sheet in ["training set", "validation set"]:
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        I = {h: i for i, h in enumerate(hdr) if h}
        for r in it:
            if r[I["log_D"]] is None:
                continue
            d = dict(fp=tuple(r[0:2048]), el=r[I["Atomic Number_metal "]],
                     ref=r[I["reference"]], logD=float(r[I["log_D"]]),
                     acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                     ra=r[I["volume ratio of solvent a"]],
                     rb=r[I["volume ratio of solvent b"]])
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

    print("=" * 80)
    print("自检：用规则回测 R06（注意：这是训练集，不是泛化精度）")
    print("=" * 80)
    for a, b, nm in [(60, 66, "Nd/Dy"), (62, 63, "Sm/Eu"), (63, 64, "Eu/Gd"),
                     (57, 58, "La/Ce"), (59, 60, "Pr/Nd"), (64, 65, "Gd/Tb")]:
        hit = miss = skip = 0
        for k, p in pk.items():
            d0 = fpd.get(k[1])
            if d0 is None or a not in p or b not in p:
                continue
            res = predict(d0["fr_amide"], d0["fr_ether"])
            if not res["applicable"]:
                skip += 1
                continue
            actual = statistics.mean(p[a]) - statistics.mean(p[b])
            pred = res["pairs"][nm]["direction"]
            if pred == "近简并（方向不稳）":
                skip += 1
                continue
            ok = (pred == "重稀土优先" and actual < -THRESH) or \
                 (pred == "轻稀土优先" and actual > THRESH)
            if ok:
                hit += 1
            else:
                miss += 1
        tot = hit + miss
        acc = 100 * hit / tot if tot else 0
        print("  %-8s 命中 %2d / %2d  = %5.1f%%（跳过 %d：不适用或近简并）" % (
            nm, hit, tot, acc, skip))


def loro_cv():
    """留一文献交叉验证：规则只用一个符号（有醚/无醚），
    所以「训练」只是确定符号。这里检验：在每个 ref 上，符号是否一致。

    更诚实的做法：用「除该 ref 外的其余 ref」确定符号，再预测该 ref。
    """
    import os
    import collections
    import statistics

    here = os.path.dirname(os.path.abspath(__file__))
    xlsx = os.path.join(here, "..", "raw", "D16", "au2c00122_si_002.xlsx")
    if not os.path.exists(xlsx):
        print("跳过：找不到 R06")
        return

    import openpyxl
    wb = openpyxl.load_workbook(xlsx, read_only=True, data_only=True)
    rows = []
    for sheet in ["training set", "validation set"]:
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        I = {h: i for i, h in enumerate(hdr) if h}
        for r in it:
            if r[I["log_D"]] is None:
                continue
            d = dict(fp=tuple(r[0:2048]), el=r[I["Atomic Number_metal "]],
                     ref=r[I["reference"]], logD=float(r[I["log_D"]]),
                     acid=r[I["acid c.c./M"]], T=r[I["temperature"]],
                     ra=r[I["volume ratio of solvent a"]],
                     rb=r[I["volume ratio of solvent b"]])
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

    print("=" * 80)
    print("留一文献交叉验证（LORO）：用其余 ref 定符号，预测留出的 ref")
    print("=" * 80)
    for a, b, nm in [(60, 66, "Nd/Dy"), (62, 63, "Sm/Eu"), (63, 64, "Eu/Gd"),
                     (57, 58, "La/Ce"), (59, 60, "Pr/Nd"), (64, 65, "Gd/Tb")]:
        # 每个观测：(ref, class, delta)
        obs = []
        for k, p in pk.items():
            d0 = fpd.get(k[1])
            if d0 is None or d0["fr_amide"] < 1 or a not in p or b not in p:
                continue
            cls = "ether" if d0["fr_ether"] > 0 else "noether"
            obs.append((k[0], cls, statistics.mean(p[a]) - statistics.mean(p[b])))
        refs = sorted(set(r for r, _, _ in obs))
        hit = miss = skip = 0
        for held in refs:
            train = [(c, d) for r, c, d in obs if r != held]
            test = [(c, d) for r, c, d in obs if r == held]
            if len(test) < 1:
                continue
            # 用训练集定每个类的符号（中位）
            signs = {}
            for cls in ("ether", "noether"):
                v = [d for c, d in train if c == cls]
                if len(v) >= 3:
                    m = statistics.median(v)
                    signs[cls] = "neg" if m < -THRESH else ("pos" if m > THRESH else "flat")
            for c, d in test:
                if c not in signs or signs[c] == "flat":
                    skip += 1
                    continue
                ok = (signs[c] == "neg" and d < -THRESH) or                      (signs[c] == "pos" and d > THRESH)
                if ok:
                    hit += 1
                else:
                    miss += 1
        tot = hit + miss
        acc = 100 * hit / tot if tot else 0
        print("  %-8s 命中 %2d / %2d  = %5.1f%%（跳过 %d）" % (nm, hit, tot, acc, skip))


def main():
    if "--self-test" in sys.argv:
        self_test()
        return

    if "--loro" in sys.argv:
        loro_cv()
        return

    if "--predict" in sys.argv:
        try:
            raw = sys.stdin.read().strip()
            d = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            print("输入必须是 JSON，如 {\"fr_amide\": 2, \"fr_ether\": 1}")
            sys.exit(1)
        fa = float(d.get("fr_amide", 0))
        fe = float(d.get("fr_ether", 0))
        print(json.dumps(predict(fa, fe), ensure_ascii=False, indent=2))
        return

    # 默认：显示说明
    print(__doc__)
    print()
    print("=" * 80)
    print("示例")
    print("=" * 80)
    for fa, fe, label in [(2, 1, "DGA 型（双酰胺 + 醚）"),
                          (2, 0, "丙二酰胺型（双酰胺，无醚）"),
                          (1, 0, "单酰胺（无醚）"),
                          (0, 0, "非酰胺")]:
        r = predict(fa, fe)
        print("\n%s：fr_amide=%d fr_ether=%d" % (label, fa, fe))
        if not r["applicable"]:
            print("  ⇒ 不适用：%s" % r["reason"])
        else:
            print("  类别：%s（%s）" % (r["ligand_class"], r["note"]))
            for pair, v in r["pairs"].items():
                print("    %-8s %s（ΔlogD=%+.3f, %s）" % (
                    pair, v["direction"], v["median_dlogD"], v["significance"]))


if __name__ == "__main__":
    main()
