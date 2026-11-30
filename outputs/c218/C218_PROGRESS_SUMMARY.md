# C218 进度摘要

> **⚠ 配体方案已变更（2026-12-01）**：本文档写于「Cyanex 方案」时期。**Lead 裁定已改为 DGA 系列（TODGA vs TDGA）** —— 因 **Cyanex 不含醚氧，无法检验 H_ether 假说**。正文中「Cyanex / 272 / 302 / 301」应读作历史对照；**现行方案见 `LEAD_RULING_LIGAND_SERIES.md`、`EXPERIMENT_MATRIX_POWERED.csv`、`PREREGISTRATION_C218.md`**。



## 关键发现（2026-11-30 修正版）

**结论：二酰胺单原子桥替换化学不可行（会水解），真正的三配体系列是 Cyanex 272/302/301 磷系。**

## 已验证的系列

### 0. 硫代二乙三酰胺系列（TODGA → TDGA）—— C213 R2 新发现
- **TODGA** (N,N,N',N'-tetraoctyl-diglycolamide): O,O,O-donor tridentate
- **TDGA(C8)** (N,N,N',N'-tetraoctyl-thiodiglycolamide): S,O,S-donor tridentate
- **单原子替换**：醚氧 O → 硫醚 S（非链延伸！）
- **MW 差**：~+16（O 16 → S 32）
- **rot 差**：相同骨架，rot 不变
- **来源**：Sasaki et al. 2019, Solvent Extraction Research and Development Japan, Vol. 26, pp. 21-34
- **数据**：17 种金属（Sr, Nd, Pu, Zr, Ta, Mo, Tc, Ru, Ir, Pd, Ag, Au, Hg, In, Pb, Bi, Te）
- **获取**：OA PDF via J-STAGE (1.45 MB, DOI 10.15261/serdj.26.21)
- **提取状态**：PDF 已下载，Table 1 已提取，Figure 2 数据待 OCR

**注意**：这是 DGA 骨架的单原子替换（O→S），与 malonamide → DOODA 的链延伸不同。

### 1. Cyanex 272/302/301 系列（推荐）
| 配体 | SMILES | 分子式 | MW | rot |
|---|---|---:|---:|---:|
| Cyanex 272 | `CC(C)(C)CC(C)CP(=O)(O)CC(C)CC(C)(C)C` | C16H35O2P | 290.43 | 6 |
| Cyanex 302 | `CC(C)(C)CC(C)CP(=O)(S)CC(C)CC(C)(C)C` | C16H35OPS | 306.50 | 6 |
| Cyanex 301 | `CC(C)(C)CC(C)CP(=S)(S)CC(C)CC(C)(C)C` | C16H35PS2 | 322.56 | 6 |

- **MW 差验证**：
  - 302 − 272 = **+16.07**（期望 O→S = +16.06）
  - 301 − 302 = **+16.07**（期望 O→S = +16.06）
- **rot 差**：6/6/6，**差 = 0**
- **商业可得**：全部 YES
- **边界**：变的是给体原子硬软度（O→S），不是「醚氧是否存在」

### 2. 二酰胺系列（TODGA/...）—— 化学不可行
- malonamide (−CH2−CH2−) 桥换 −O− → 酸酐 `R−CO−O−CO−R`
- malonamide 桥换 −S− → 硫代酸酐 `R−CO−S−CO−R`
- **酸酐和硫代酸酐在水/酸体系中水解，无法作为萃取剂**

## 建议
**采用 Cyanex 272/302/301 作为 DOE 配体设计**，理由：
1. rot 完全匹配（6/6/6），消除 C217 柔性混杂（rot 24 vs 7.5）
2. 单变量递进（逐次 O→S 替换）
3. 全部商业可得
4. MW 差符合理论预期（+16.06）

**边界声明**：这一族回答的是「给体原子硬软度是否驱动选择性」，不是「醚氧存在与否」。两个问题的答案可能不同，但它是目前唯一化学可行且 confounder 最小的可用系列。
