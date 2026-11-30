# C214 — 配体身份恢复（STRUCTURE_EVIDENCE）

- 脚本: `scripts/c214_ligand_identity.py`
- 注册表: [`LIGAND_IDENTITY_REGISTRY.csv`](LIGAND_IDENTITY_REGISTRY.csv)（124 条）
- 未解决: [`UNRESOLVED_IDENTITIES.csv`](UNRESOLVED_IDENTITIES.csv)（110 条）

## 1. 总量与分布

| 项 | 值 |
|---|---:|
| 注册配体总数 | **124** |
| 其中 D16 匿名指纹 | **93** |
| 其中 pilot/CRST 具名配体 | **31** |
| RDKit 成功计算分子量/InChIKey | **5** |
| 名称↔SMILES 冲突 | **0** |

### 组成状态分布

| composition_status | n |
|---|---:|
| `UNKNOWN` | 110 |
| `PROPRIETARY_BLEND` | 6 |
| `SINGLE_COMPOUND` | 5 |
| `ISOMER_MIXTURE` | 3 |

### 身份状态分布

| identity_status | n |
|---|---:|
| `UNRESOLVED_STRUCTURAL` | 93 |
| `UNRESOLVED` | 17 |
| `RESOLVED_MIXTURE` | 9 |
| `RESOLVED_SINGLE_COMPOUND` | 5 |

## 2. 关键判定

### 2.1 D16 的 93 个配体：全部 UNRESOLVED_STRUCTURAL

D16 的 SI **只提供 2048 位 ECFP 指纹**，没有名称、没有 SMILES、没有 CAS。

本项目的处理：
1. 每个指纹登记为独立配体，ID 为 `ECFP_<hash12>`
2. `composition_status = UNKNOWN`
3. **不尝试从指纹反推结构** —— ECFP 位是哈希，不可解释为具体官能团（W49 已证）
4. 这些配体只能作为**匿名类别变量**进入模型，不能做 Tanimoto 相似度、
   不能做 scaffold 拆分、不能与文献配体做同一性判定

> 这是**结构性缺失**，不是抽取不足。P06 之后若要用结构信息，必须走 C213 定向获取。

### 2.1b **重要修正（N-3，来自 auditor 独立复算）**

用 `MolWt`（RDKit 描述符）检验每个指纹组内部的纯度，发现：

| 项 | 数值 |
|---|---:|
| 组内 MolWt 不一致的"配体"组 | **9 / 93** |
| 受影响行数 | **273 / 1202 = 22.7%** |
| 典型差值 | **112.216**（≈ C₈H₁₆） |

最严重的两组：
- `10f304e9b0f0`：**122 行**，MolWt = 468.767 / 580.983 / 693.199 / 805.415
- `2cc4afc0a4c5`：**79 行**，MolWt = 384.605 / 496.821

**原因**：ECFP 是**子结构指纹**，只记录"存在哪些局部子结构"，**不记录子结构的数量或分子总长度**。
因此两个相差一个辛基（C₈H₁₆，112.216 Da）的配体，ECFP 可以完全相同。

**因此，本注册表中的 93 条应被准确表述为「93 个 ECFP 子结构类别」，
而不是「93 个配体」。** 这一限制必须写入 C215 的数据适用域。

### 2.2 商业混合物：永不赋唯一 SMILES

| 配体 | 状态 | 理由 |
|---|---|---|
| `Cekanoic acid` | PROPRIETARY_BLEND | 支链羧酸混合物 |
| `Cyanex272` | PROPRIETARY_BLEND | 二(2,4,4-三甲基戊基)次膦酸, 工业品含异构体 |
| `Cyanex301` | PROPRIETARY_BLEND | 二(2,4,4-三甲基戊基)二硫代次膦酸 |
| `Cyanex572` | PROPRIETARY_BLEND | Cyanex 272 与 2-乙基己基膦酸单酯的混合物 |
| `D2EHPA` | ISOMER_MIXTURE | 二(2-乙基己基)磷酸; 工业品为异构体混合物 |
| `EHEHPA` | ISOMER_MIXTURE | 2-乙基己基膦酸单-2-乙基己基酯 (P507/PC88A) |
| `Naphthenic Acid` | PROPRIETARY_BLEND | 环烷酸混合物 |
| `P227` | ISOMER_MIXTURE | 二(2,4,4-三甲基戊基)膦酸类 |
| `Versatic Acid` | PROPRIETARY_BLEND | 支链羧酸混合物 (Versatic 10 等) |

### 2.3 唯一可赋单一 SMILES 的商业萃取剂：TBP

`TBP` = 磷酸三丁酯，CAS 126-73-8，是单一化合物。
本项目用 RDKit 验证：SMILES `CCCCOP(=O)(OCCCC)OCCCC` → MW 266.32，与 D16 SI 的 `TBP` 描述符表记录（Molar mass 266.32）**完全一致**。

> 这条交叉验证证明：当 SI 提供描述符时，可以用它核对结构恢复是否正确。

## 3. 方法学纪律

| 纪律 | 落地方式 |
|---|---|
| ECFP 只能作相似性线索 | 注册表里 D16 配体全部 `UNRESOLVED_STRUCTURAL`，无 SMILES |
| 结构必须有来源 | 每条 `evidence` 字段写明依据（PubChem/标准结构/SI 描述符） |
| 商品混合物用产品级表示 | `PROPRIETARY_BLEND`，不造唯一 SMILES |
| 不确定则 UNKNOWN | 23 条 `UNKNOWN`（代号类配体） |
| SMILES 标准化有版本记录 | RDKit 计算 MW/InChIKey，脚本可复现 |

## 4. 未解决清单

共 **110** 条，分两类：

- **D16 匿名指纹 93 条**：结构性缺失，项目内不可解决
- **代号类具名配体**：需查原文或联系作者
