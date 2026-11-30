# -*- coding: utf-8 -*-
"""按 R67 的精确样本量重算 C218 的样品数与成本。

CALIBER_CARD
1. 目的: R67 算出 Nd/Dy 效应 0.048 在 RSD 5% 时需 n=4（原设计 n=3 不足）。
        本脚本把「方案 A/B/C」各自的样品数、批次数与相对成本算清。
2. 输入: outputs/c218/EXPERIMENT_MATRIX_DGA.csv（现设计: 3 配体 × 36, reps=3）
3. 输出: outputs/c218/SAMPLE_SIZE_RECALC.csv + 控制台报告
4. 单位: 样品数；成本以「方案 A/B 相对现有设计的倍数」表示（**未询价，仅相对量**）。
5. 口径: 80% power, α=0.05 双侧; SE(logα)=sqrt(2/n)·RSD/ln10; 需 SE ≤ 效应/2.8016
6. 局限: 成本只有相对倍数（`UNKNOWN_NEEDS_QUOTE`）；未含分析耗材与人工。
7. 可复现: python scripts/c218_sample_size_recalc.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 所需重复数 n（整数）；样品数；相对成本倍数。
2. 比较方向: 各方案相对现状的倍数；不反转。
3. 符号约定: log10；SE(logα) = sqrt(2/n)·RSD/ln10。
4. 统计: 80% power、α=0.05 双侧；z 值 1.96 + 0.8416 = 2.8016。
5. 来源: 效应量来自 D16 实测跨来源中位 logα（Nd/Dy 0.048 等）；RSD 假设 2/3/5/10%。
6. 独立 n: 独立单位 = 金属对（3 个）；RSD 档 4 档。
7. 阈值: 预定义判定 SE ≤ 效应/2.8016；**成本为相对量，绝对预算 UNKNOWN_NEEDS_QUOTE（未询价）**。
"""
import csv
import io
import math
import os
from statistics import NormalDist

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Z = NormalDist().inv_cdf(0.975) + NormalDist().inv_cdf(0.80)  # 1.96 + 0.8416

EFFECTS = {
    "Nd/Dy": 0.048,
    "Pr/Nd": 0.055,
    "Gd/Tb": 0.132,
}
RSDS = [0.02, 0.03, 0.05, 0.10]


def n_needed(effect, rsd):
    se_logd = rsd / math.log(10)
    need = effect / Z
    return 2 * se_logd**2 / need**2


def main():
    rows = []
    print("=" * 74)
    print("C218 样本量重算（按实测效应，80% power, α=0.05 双侧）")
    print("=" * 74)
    print()
    print(f"{'金属对(效应)':16s} " + " ".join(f"RSD{r*100:>3.0f}%" for r in RSDS))
    print("-" * 74)
    for mp, eff in EFFECTS.items():
        cells = []
        for rsd in RSDS:
            n = math.ceil(n_needed(eff, rsd))
            cells.append(f"n={n:<5d}")
            rows.append({"metal_pair": mp, "effect_log_alpha": eff,
                         "rsd": rsd, "n_required": n})
        print(f"{mp+'('+f'{eff:.3f}'+')':16s} " + " ".join(cells))
    print()

    # 现有设计: 每配体 36 个条件单元, reps=3
    base_cells = 36
    print("=" * 74)
    print("相对现有设计的样品数倍数（现有: 每配体 36 条件 × 3 重复 = 108 样品）")
    print("=" * 74)
    base = base_cells * 3
    for rsd in [0.02, 0.05, 0.10]:
        for mp in ["Nd/Dy", "Gd/Tb"]:
            n = math.ceil(n_needed(EFFECTS[mp], rsd))
            tot = base_cells * n
            print(f"  RSD {rsd*100:2.0f}% × {mp:6s}: n={n:2d} ⇒ {tot:4d} 样品/配体 "
                  f"({tot/base:.2f}× 现有)")
        print()

    # 方案对比
    print("=" * 74)
    print("三方案对比（3 配体 E1/E3/E2；E2 探索按半量计）")
    print("=" * 74)
    plans = [
        ("现状（RSD 10%, n=3, 仅 Nd/Dy）", 3, 3, "不可行（检出 20–30%）"),
        ("方案 A（RSD 2%, n=1, +Pr/Nd 对照）", 1, 4, "可行"),
        ("方案 B（RSD 5%, n=4, +Pr/Nd 对照）", 4, 4, "可行"),
        ("方案 C（RSD 5%, n=4, 主终点 Gd/Tb）", 4, 4, "可行，效应更大"),
    ]
    for name, n_eff, n_total, verdict in plans:
        samples = base_cells * n_eff * 2 + (base_cells * n_eff) // 2  # E1/E3 全量 + E2 半量
        print(f"  {name:42s} ≈ {samples:4d} 样品   {verdict}")
    print()
    print("注: 成本为相对量，绝对预算 UNKNOWN_NEEDS_QUOTE（未询价）。")

    out = os.path.join(ROOT, "outputs", "c218", "SAMPLE_SIZE_RECALC.csv")
    with io.open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["metal_pair", "effect_log_alpha", "rsd", "n_required"],
                           quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)
    print(f"\n已写 {out}（{len(rows)} 行）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
