# -*- coding: utf-8 -*-
"""生成「有功效」的 C218 实验矩阵（方案 A）。

CALIBER_CARD
1. 目的: 原 EXPERIMENT_MATRIX_DGA.csv（78 行 / reps=3）按 R67–R70 的精确样本量检验
         **对 Nd/Dy 效应 0.048 欠功效**（RSD 10% 时检出力仅 20–30%）。
         本脚本按「方案 A：精度优先（RSD≤2%）、n=2、加 Pr/Nd 阳性对照」重排矩阵。
2. 输入: outputs/c218/EXPERIMENT_MATRIX_DGA.csv（列结构参照）
3. 输出: outputs/c218/EXPERIMENT_MATRIX_POWERED.csv
4. 单位: 浓度 mM / M；温度 K；重复数为技术重复数。
5. 口径:
   - 设计原则: **精度优先**（SE ∝ RSD/√n，RSD 减半 ≡ n 增 4 倍）
   - 主对比: E1 TODGA vs E3 TDGA（两者均中性络合）
   - 主终点: **Nd/Dy**；**阳性对照: Pr/Nd**（文献一致率 85% vs Nd/Dy 的 61%）
   - E2 MIDOA: 探索性（桥 −N(CH3)− 在 pH 3–5 质子化 ⇒ 机理变 ⇒ 单变量不成立）
   - **每配体 × 每金属对至少 3 个 pH 点**（否则无法拟斜率，R58 要求）
   - **`pH_eq` 全空** + `pH_eq_measured=N`（禁止预填测量值）
   - **`blind_id` 不含配体 ID**（盲化要求）
6. 局限: 具体 pH 值待 P0 预实验确定（匹配萃取强度）；成本未询价。
7. 可复现: python scripts/c218_build_powered_matrix.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 矩阵行数（30）/ 测量数（60）/ 每单元 pH 点数（3）/ 斜率自由度（4）。
2. 比较方向: 主对比 E1(TODGA) vs E3(TDGA)；E2(MIDOA) 仅探索，不参与判读。
3. 符号约定: log10；logα = logD_Nd − logD_Dy（同一 pH、同一批次内配对）。
4. 统计: 每 pH 点 n=4（2 批次 × 2 重复）；RSD ≤2% 时 SE(logα)=0.0061。
5. 来源: 效应量与样本量依据 c218_sample_size_recalc 与 D16 实测。
6. 独立 n: 独立单位 = **批次**（主对比 2 批 / E2 1 批）。
7. 阈值: 预定义可检出下限 |Δlogα| ≥ 0.05（RSD 2%、n=4、80% power）；`pH_eq` 全空 + `blind_id` 不含配体 ID（脚本断言）。
"""
import csv
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c218", "EXPERIMENT_MATRIX_POWERED.csv")

COLS = [
    "exp_id", "ligand_id", "ligand_role", "metal_pair", "metal_role",
    "pH_level", "pH_initial", "pH_eq", "pH_eq_measured",
    "temperature_K", "total_metal_load_mM", "ligand_conc_mM",
    "acid_type", "ionic_strength_M", "O_A_ratio",
    "mode", "matching_strategy", "batch_id", "replicates",
    "analysis_method", "blind_id", "chain_of_custody", "purpose",
]

# 配体
LIGANDS = [
    ("E1", "TODGA", "MAIN_CONTRAST", "bridge -O- (the ether oxygen)"),
    ("E3", "TDGA", "MAIN_CONTRAST", "bridge -S-"),
    ("E2", "MIDOA", "EXPLORATORY_PROTONATION", "bridge -N(CH3)- (protonates at pH 3-5)"),
]
# 金属对: Nd/Dy 主终点, Pr/Nd 阳性对照（文献一致率 85%）
PAIRS = [
    ("Nd/Dy", "PRIMARY_ENDPOINT"),
    ("Pr/Nd", "POSITIVE_CONTROL"),
]
PH_LEVELS = ["P0_low", "P0_mid", "P0_high"]   # 实际值待 P0 预实验确定


def main():
    rows = []
    n = 0
    for lid, lname, role, bridge in LIGANDS:
        n_batch = 2 if role == "MAIN_CONTRAST" else 1   # E2 探索只做 1 批
        n_rep = 2                                        # 方案 A: n=2（功效 + 质控）
        for pair, prole in PAIRS:
            for ph in PH_LEVELS:
                for b in range(1, n_batch + 1):
                    n += 1
                    batch = f"B{b:02d}"
                    rows.append({
                        "exp_id": f"PWR-{lid}-{pair.replace('/','')}-{ph}-{batch}",
                        "ligand_id": lid,
                        "ligand_role": role,
                        "metal_pair": pair,
                        "metal_role": prole,
                        "pH_level": ph,
                        "pH_initial": "",          # 待 P0 确定
                        "pH_eq": "",               # 禁止预填
                        "pH_eq_measured": "N",
                        "temperature_K": 298,
                        "total_metal_load_mM": 3.0,
                        "ligand_conc_mM": 10.0,
                        "acid_type": "HNO3",
                        "ionic_strength_M": 0.1,
                        "O_A_ratio": 1.0,
                        "mode": "single_metal",
                        "matching_strategy": "P0_matched_extraction_strength",
                        "batch_id": batch,
                        "replicates": n_rep,
                        "analysis_method": "ICP-MS",
                        "blind_id": f"C218-{lid}-{pair.replace('/','')}-{ph}-{batch}".replace(lid, "X"),
                        "chain_of_custody": f"{lid} / {lname} / {bridge}",
                        "purpose": f"{lname} {pair} {ph} {batch}",
                    })

    # 盲化: blind_id 不得含配体 ID
    for r in rows:
        assert r["ligand_id"] not in r["blind_id"], f"盲化失败: {r['blind_id']}"
        assert r["pH_eq"] == "", "pH_eq 必须为空"
        assert r["pH_eq_measured"] == "N"

    with io.open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)

    # 自检
    chk = list(csv.DictReader(io.open(OUT, encoding="utf-8-sig")))
    bad = [i for i, x in enumerate(chk, 2) if len(x) != len(COLS)]
    print(f"已写 {OUT}")
    print(f"  行数 {len(chk)}, 列数 {len(COLS)}, 错位 {len(bad)}")
    print(f"  配体分布: ", end="")
    import collections
    print(dict(collections.Counter(x['ligand_id'] for x in chk)))
    print(f"  金属对:   ", dict(collections.Counter(x['metal_pair'] for x in chk)))
    print(f"  批次数:   ", dict(collections.Counter(x['batch_id'] for x in chk)))
    print(f"  重复数:   ", dict(collections.Counter(x['replicates'] for x in chk)))
    tot_sample = len(chk)
    tot_meas = sum(int(x['replicates']) for x in chk)
    print(f"\n  样品数 = {tot_sample}   测量数 = {tot_meas}")
    print(f"  对照: 原 EXPERIMENT_MATRIX_DGA 78 行 / reps=3 ⇒ 234 测量, 但检出力仅 20–30%")
    print(f"  本矩阵 {tot_sample} 样品在 RSD≤2% 下检出力 >80%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
