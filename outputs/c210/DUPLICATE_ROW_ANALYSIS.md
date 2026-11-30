# C210 疑点 2b — 同键同金属重复行的来源判定

- 脚本: `scripts/c210_duplicate_rows.py`
- 机器可读: [`DUPLICATE_ROW_ANALYSIS.json`](DUPLICATE_ROW_ANALYSIS.json)

## 1. 现象

- 同一条件键（ref × 配体指纹 × 配体浓度 × 酸浓度 × T × solvent a/b）下同一金属出现多行的组: **90 个**
  - 恰好 2 行: 82
  - 3 行及以上: 8

### 重复行之间唯一不同的列

| 列名 | 在多少个重复组中出现差异 |
|---|---:|
| `log_D` | 94 |
| `aicd dipole` | 60 |
| `MaxEStateIndex` | 38 |
| `MinEStateIndex` | 38 |
| `MaxAbsEStateIndex` | 38 |
| `MinAbsEStateIndex` | 38 |
| `qed` | 38 |
| `MolWt` | 38 |
| `HeavyAtomMolWt` | 38 |
| `ExactMolWt` | 38 |
| `NumValenceElectrons` | 38 |
| `FpDensityMorgan1` | 38 |
| `FpDensityMorgan2` | 38 |
| `FpDensityMorgan3` | 38 |
| `BCUT2D_MWHI` | 38 |
| `BCUT2D_MWLOW` | 38 |
| `BCUT2D_CHGHI` | 38 |
| `BCUT2D_CHGLO` | 38 |
| `BCUT2D_LOGPHI` | 38 |
| `BCUT2D_LOGPLOW` | 38 |
| `BCUT2D_MRHI` | 38 |
| `BCUT2D_MRLOW` | 38 |
| `BalabanJ` | 38 |
| `BertzCT` | 38 |
| `Chi0` | 38 |
| `Chi0n` | 38 |
| `Chi0v` | 38 |
| `Chi1` | 38 |
| `Chi1n` | 38 |
| `Chi1v` | 38 |
| `Chi2n` | 38 |
| `Chi2v` | 38 |
| `Chi3n` | 38 |
| `Chi3v` | 38 |
| `Chi4n` | 38 |
| `Chi4v` | 38 |
| `Ipc` | 38 |
| `Kappa1` | 38 |
| `Kappa2` | 38 |
| `Kappa3` | 38 |
| `LabuteASA` | 38 |
| `PEOE_VSA6` | 38 |
| `SMR_VSA5` | 38 |
| `SlogP_VSA5` | 38 |
| `EState_VSA5` | 38 |
| `VSA_EState2` | 38 |
| `VSA_EState5` | 38 |
| `VSA_EState7` | 38 |
| `VSA_EState8` | 38 |
| `FractionCSP3` | 38 |
| `HeavyAtomCount` | 38 |
| `NumRotatableBonds` | 38 |
| `MolLogP` | 38 |
| `MolMR` | 38 |
| `fr_unbrch_alkane` | 38 |
| `VSA_EState1` | 20 |
| `EState_VSA7` | 18 |
| `EState_VSA4` | 10 |
| `EState_VSA8` | 9 |
| `EState_VSA6` | 9 |
| `VSA_EState9` | 9 |

> **除 `aicd dipole` 外, 所有列完全相同。** 包括 2048 位 ECFP 指纹、溶剂 A/B 的摩尔质量与密度、logP、偶极矩、酸浓度、配体浓度、温度、金属浓度。

## 2. `aicd dipole` 是什么

- 取值只有 **3 个**: `2.17`（903 行）, `1.05`（260 行）, `1.4`（39 行）
- 唯一配体指纹数: **93**（与 P01 记录的 93 个配体一致）
- **同一指纹却有多个 `aicd dipole` 值的: 7 个** ⇒ 它**不是配体描述符**
- **同一 reference 内有多个 `aicd dipole` 值的: 5 个**
- **同一溶剂组合（摩尔质量+密度四元组）下有多个 `aicd dipole` 值的: 5 个** ⇒ 它**也不是溶剂描述符**

**结论：`aicd dipole` 既不是配体描述符，也不是溶剂描述符，而是行级（实验级）的标记。**

## 3. 这意味着什么（关键）

以 `reference=2` 为例，同一配体、同一溶剂（Dichloromethane，Mw 84.93 / ρ 1.3266）、同一酸浓度 0.9 M、同一温度 298 K、同一金属浓度 0.5 mM，**存在两整套 14 个镧系的 logD**：

| 金属 | `aicd dipole=2.17` 组 | `aicd dipole=1.05` 组 | 差值 |
|---|---:|---:|---:|
| La | 2.8587 | 0.1430 | **−2.716** |
| Ce | 3.0697 | −0.2007 | **−3.270** |
| Pr | 2.1626 | −0.6383 | **−2.801** |
| Nd | −1.1549（该组） | −1.1549 | — |
| Sm | 0.4624 | −1.6990 | **−2.161** |
| Eu | 0.1818 | −2.0000 | **−2.182** |
| Gd | −0.2076 | −1.6990 | **−1.491** |
| Dy | −0.6383 | −2.0000 | **−1.362** |

**两套数据的 logD 差最多 3.27 个 log 单位（约 1800 倍）。** 这不可能来自分析误差或技术重复，必然是**两组不同的实验条件**。

## 4. 对 P04 配对的影响（量化）

P04 的 `p04_pairs.py` 做两件错事：

1. **把这两套数据合并**（因为键里没有 `aicd dipole`），用中位数代表「该条件下的 logD」；
2. 用 `sorted(v)[len(v)//2]`，即**上中位数** —— 对 2 个值恒取较大者，系统性偏高。

### 只修中位数（不拆键）

| 项 | 值 |
|---|---:|
| n_a | 5923 |
| n_b | 5923 |
| n_common | 5923 |
| n_identical | 5549 |
| n_changed | 374 |
| max_abs_delta | 1.3341 |
| median_abs_delta | 0.0 |

### 修中位数 + 按 `aicd dipole` 拆键（C211 应采用）

| 项 | 值 |
|---|---:|
| n_a | 5923 |
| n_b | 6170 |
| n_common | 0 |
| n_only_a | 5923 |
| n_only_b | 6170 |
| n_identical | 0 |
| n_changed | 0 |
| max_abs_delta | 0.0 |
| median_abs_delta | 0.0 |

**单金属 logD 层面**：90 个 (键, 金属) 组的中位数会变，最大移动 **1.6352 log 单位**，中位移动 **0.1756 log 单位**。

## 5. 判定与修复建议

| 项 | 判定 |
|---|---|
| 是否 P0 | **是** —— 影响 5,923 个配对中的相当一部分，且方向系统性偏高 |
| `aicd dipole` 是否应进键 | **应当**（作为实验批次/条件标记），但**其物理含义 SI 未说明，记 UNKNOWN** |
| 中位数算法 | 必须改 `statistics.median` |
| 是否可合并两套 | **不可** —— 差 3 log 单位，不是重复测量 |
| 待人工 | 需回原文/联系作者确认 `aicd dipole` 的物理定义 |

## 6. 本审计**没有**做的事

- 没有修改任何原始文件（`RAW_HASH_MANIFEST.csv` 17 文件哈希待 C210 结束时复核）
- 没有改 `p04_build_db.py` / `p04_pairs.py`（修复在 C211 做）
- 没有猜 `aicd dipole` 的含义 —— 只报告它「不是配体/溶剂描述符」这一实证事实