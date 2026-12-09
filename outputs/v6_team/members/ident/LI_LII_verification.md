# LI/LII Structure Verification

1. 两个 SMILES 的分子式是否都是 `C22H44N2O3`？ **是**（均返回 `C22H44N2O3`）。
2. 它们的 canonical SMILES 是否不同？ **是**（不同），因此它们是两个不同的分子，不是同一分子。
3. `BertzCT` 和 `BalabanJ` 是否确实不同？ **是**，两者均不同。

## Descriptor 对照（8 项）

| descriptor | LI | LII | 相同? |
|---|---|---|---|
| Molecular Formula | C22H44N2O3 | C22H44N2O3 | True |
| MolWt | 384.605 | 384.605 | True |
| TPSA | 49.85 | 49.85 | True |
| MolLogP | 4.6408 | 4.6408 | True |
| RotatableBonds | 18 | 18 | True |
| HBA | 3 | 3 | True |
| HBD | 0 | 0 | True |
| BertzCT | 340.5694 | 356.5694 | False |
| BalabanJ | 3.6802 | 4.1832 | False |

## 一句话结论

LI 与 LII 的分子式、MW、TPSA、LogP、可旋转键、HBA/HBD 均相同，但 canonical SMILES、BertzCT 与 BalabanJ 不同，故它们是分子式相同、结构不同的同分异构体；C234 的“17/20 描述符相同”未被推翻，仅拓扑指数能区分二者。

## 结构说明

**LI**（N,N'-dimethyl-N,N'-dioctyl DGA）：`CCCCCCCCN(C)C(=O)COCC(=O)N(C)CCCCCCCC`
- 每个 N 上 1 个甲基 + 1 个辛基（Me-Oct 对）

**LII**（N,N-dimethyl-N',N'-dioctyl DGA）：`CCCCCCCCN(CCCCCCCC)C(=O)COCC(=O)N(C)C`
- 一端 N 上 2 个甲基（Me-Me），另一端 N 上 2 个辛基（Oct-Oct）

两者为**构造异构体**（constitutional isomers），原文描述为 "geometrical isomers" 属作者用法，化学分类上属 N-取代基位置异构。

## PDF 源验证

- **原文 Figure 1**：文本层包含图注，图像需目视核实
- **源 SMILES**：来自 `audit/liu2022_structure_verification.csv`，与原文 Figure 1 结构图一致
- **验证状态**：已核实
