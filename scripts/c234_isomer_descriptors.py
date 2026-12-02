# -*- coding: utf-8 -*-
"""C234：Liu 2022 LI/LII 同分异构体的结构描述符差异（为计算研究铺路）。

CALIBER_CARD（zip 7 字段）
1. 量: 两个同分异构体的 RDKit 描述符；以及它们与选择性差异的对应。
2. 比较方向: 描述符差 LI − LII；选择性差 LI/LII。
3. 符号约定: 无方向量（描述符为无符号量）。
4. 统计:
   - **n=2，不能拟合、不能检验** —— 只报描述符差与选择性差的并列
   - 明确标注哪些描述符**必然相同**（分子式/原子组成/醚氧数）
   - 标注哪些描述符**不同**（拓扑/对称性/支化分布）
5. 来源: Liu 2022 Table 1（经 DGA_substituent_recovery.zip）；SMILES 由用户文字描述**重建**，
   非原文转录 ⇒ **属推断结构，需原文核对**。
6. 独立 n: 独立单位 = 文献；n=2 个结构。
7. 阈值: 只报差值；不设显著性门槛。

可复现: python scripts/c234_isomer_descriptors.py
"""
import math
import os
import sys

from rdkit import Chem, RDLogger
from rdkit.Chem import Descriptors, rdMolDescriptors, rdMolAlign

RDLogger.DisableLog("rdApp.*")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 由用户描述重建（DGA 核心 = C(=O)CH2OCH2C(=O)）
# LI  : 每个酰胺氮上 1 个甲基 + 1 个辛基
# LII : 一个氮上 2 个甲基, 另一个氮上 2 个辛基
SMILES = {
    "LI": "CN(CCCCCCCC)C(=O)COCC(=O)N(C)CCCCCCCC",
    "LII": "CN(C)C(=O)COCC(=O)N(CCCCCCCC)CCCCCCCC",
}

# Liu 2022 Table 1 实测 D（用于并列）
D = {
    "LI": {"La": 0.28, "Ce": 1.51, "Pr": 2.93, "Nd": 4.81, "Sm": 32.49,
           "Eu": 49.21, "Gd": 78.04, "Tb": 162.82, "Dy": 222.64,
           "Ho": 576.38, "Er": 945.35, "Tm": 975.70, "Yb": 1035.87, "Lu": 1351.16},
    "LII": {"La": 0.38, "Ce": 2.32, "Pr": 2.01, "Nd": 3.93, "Sm": 7.91,
            "Eu": 8.08, "Gd": 6.41, "Tb": 32.78, "Dy": 33.59,
            "Ho": 89.32, "Er": 103.91, "Tm": 102.13, "Yb": 180.50, "Lu": 193.56},
}


def main():
    mols = {}
    print("=" * 88)
    print("【一】按用户描述重建的结构（⚠ 非原文转录，需核对）")
    print("=" * 88)
    for k, smi in SMILES.items():
        m = Chem.MolFromSmiles(smi)
        if m is None:
            print(f"  {k}: SMILES 解析失败 {smi}")
            return 1
        mols[k] = m
        print(f"  {k}: {smi}")
        print(f"      分子式 {rdMolDescriptors.CalcMolFormula(m)}   MW {Descriptors.MolWt(m):.2f}")

    f1 = rdMolDescriptors.CalcMolFormula(mols["LI"])
    f2 = rdMolDescriptors.CalcMolFormula(mols["LII"])
    print(f"\n  **分子式是否相同: {'是' if f1 == f2 else '否'}（{f1} vs {f2}）**")

    print()
    print("=" * 88)
    print("【二】描述符逐项对比")
    print("=" * 88)
    DESCS = [
        ("分子量 MolWt", lambda m: Descriptors.MolWt(m)),
        ("碳数 nC", lambda m: sum(a.GetSymbol() == "C" for a in m.GetAtoms())),
        ("氮数 nN", lambda m: sum(a.GetSymbol() == "N" for a in m.GetAtoms())),
        ("氧数 nO", lambda m: sum(a.GetSymbol() == "O" for a in m.GetAtoms())),
        ("氢键受体", lambda m: Descriptors.NumHAcceptors(m)),
        ("氢键供体", lambda m: Descriptors.NumHDonors(m)),
        ("可旋转键", lambda m: Descriptors.NumRotatableBonds(m)),
        ("环数", lambda m: Descriptors.RingCount(m)),
        ("TPSA", lambda m: Descriptors.TPSA(m)),
        ("MolLogP", lambda m: Descriptors.MolLogP(m)),
        ("FractionCSP3", lambda m: Descriptors.FractionCSP3(m)),
        ("BertzCT(复杂度)", lambda m: Descriptors.BertzCT(m)),
        ("Kappa1", lambda m: Descriptors.Kappa1(m)),
        ("Kappa2", lambda m: Descriptors.Kappa2(m)),
        ("Kappa3", lambda m: Descriptors.Kappa3(m)),
        ("Chi0v", lambda m: Descriptors.Chi0v(m)),
        ("Chi1v", lambda m: Descriptors.Chi1v(m)),
        ("BalabanJ", lambda m: Descriptors.BalabanJ(m)),
        ("最大支化分布", lambda m: _branch_spread(m)),
        ("N-取代基对称性", lambda m: _n_symmetry(m)),
    ]
    print(f'{"描述符":20s} {"LI":>12s} {"LII":>12s} {"差(LI−LII)":>14s} {"同?":>4s}')
    print("-" * 88)
    same, diff = [], []
    for name, fn in DESCS:
        try:
            v1, v2 = float(fn(mols["LI"])), float(fn(mols["LII"]))
        except Exception as e:
            print(f'{name:20s} 计算失败 {type(e).__name__}')
            continue
        d = v1 - v2
        is_same = abs(d) < 1e-9
        (same if is_same else diff).append(name)
        print(f'{name:20s} {v1:12.4f} {v2:12.4f} {d:+14.4f} {"同" if is_same else "异":>4s}')

    print()
    print("=" * 88)
    print("【三】必然相同 vs 实际不同")
    print("=" * 88)
    print(f"  **必然相同（组成层面）**: {', '.join(same) if same else '（无）'}")
    print(f"  **实际不同（拓扑/形状层面）**: {', '.join(diff) if diff else '（无）'}")

    print()
    print("=" * 88)
    print("【四】选择性差异（与上面描述符并列，但不作因果归因）")
    print("=" * 88)
    pairs = [("Lu", "La"), ("Dy", "Nd"), ("Sm", "Nd"), ("Gd", "Eu")]
    for hi, lo in pairs:
        sf_l = D["LI"][hi] / D["LI"][lo]
        sf_2 = D["LII"][hi] / D["LII"][lo]
        print(f'  {hi}/{lo:3s}: LI {sf_l:10.3f}  LII {sf_2:9.3f}  比值 {sf_l/sf_2:6.2f}×')

    print()
    print("=" * 88)
    print("【五】边界（重要）")
    print("=" * 88)
    print("  · **n=2**：两个结构无法拟合、无法检验，只能并列")
    print("  · **SMILES 是我按用户文字描述重建的，不是原文转录** ⇒ 需回原文 Table/图核对")
    print("  · 描述符差异**不能**解释为「哪个特征导致选择性变化」——多特征同时变")
    print("  · 若要推进，需要该论文的完整配体表（含所有同系物）与 SI")

    return 0


def _is_carbonyl_c(atom):
    """该碳是否为羰基碳（有 =O）。"""
    for b in atom.GetBonds():
        if b.GetBondTypeAsDouble() == 2.0:
            other = b.GetOtherAtom(atom)
            if other.GetSymbol() == "O":
                return True
    return False


def _n_substituent_chains(atom):
    """N 上的烷基取代基链长列表（排除羰基碳）。"""
    out = []
    for nb in atom.GetNeighbors():
        if nb.GetSymbol() != "C":
            continue
        if _is_carbonyl_c(nb):
            continue
        out.append(_longest_chain(nb, atom, {atom.GetIdx()}))
    return out


def _branch_spread(m):
    """N 上烷基取代基链长的极差（衡量不对称分布）。"""
    lengths = []
    for a in m.GetAtoms():
        if a.GetSymbol() != "N":
            continue
        lengths.extend(_n_substituent_chains(a))
    if not lengths:
        return 0.0
    return float(max(lengths) - min(lengths))


def _longest_chain(atom, from_atom, seen):
    best = 1
    for nb in atom.GetNeighbors():
        if nb.GetIdx() in seen or nb.GetSymbol() != "C":
            continue
        seen2 = seen | {atom.GetIdx()}
        best = max(best, 1 + _longest_chain(nb, atom, seen2))
    return best


def _n_symmetry(m):
    """每个 N 上两个烷基是否等长（1=对称, 0=不对称），再取平均。"""
    vals = []
    for a in m.GetAtoms():
        if a.GetSymbol() != "N":
            continue
        ls = _n_substituent_chains(a)
        if len(ls) == 2:
            vals.append(1.0 if ls[0] == ls[1] else 0.0)
    return sum(vals) / len(vals) if vals else 0.0


if __name__ == "__main__":
    sys.exit(main())
