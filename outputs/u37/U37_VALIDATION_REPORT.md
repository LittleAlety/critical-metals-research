# U37 验证报告 — 数据质量、数字化校验与统计协议

**生成**：2026-12-09

---

## 一、数据链条（每步可复现）

```
../scihub/stamberga2020_sar.pdf  (SHA256 见 U37_SOURCE_REGISTER.csv)
   │ publish  pymupdf 渲染
   ├─ research/validation/u37/stamberga_fig4.png      (Figure 4, 200 dpi)
   ├─ research/validation/u37/stamberga_table1.png    (Table 1 页, 260 dpi)
   └─ research/validation/u37/fig2_struct.png         (Figure 2 结构图)
   │ 像素级数字化 (u37_digitize_all.py)
   ▼
research/experimental_tables/u37/U37_FIG4_DIGITIZED_ALL.csv   (415 点)
   │ 聚合 (u37_build_matrix.py)
   ▼
outputs/u37/U37_DISTRIBUTION_MATRIX.csv / _WIDE.csv           (186 观测)
   │ 统计 (u37_stats.py / u37_cross_ligandpair.py)
   ▼
outputs/u37/U37_DOUBLE_DIFFERENCE.csv / U37_STATS.json / U37_CROSS_LIGANDPAIR_CHECK.csv
```

---

## 二、数字化校验（不是自证）

### 2.1 对 Table 1 印刷值（panel a）

| 配体 | 金属 | D_table | logD_table | logD_digitized | Δ |
|---|---|---|---|---|---|
| 1 TODGA | Pr | 0.34 | −0.469 | −0.472 | −0.003 |
| 1 TODGA | Nd | 0.85 | −0.071 | −0.058 | +0.013 |
| 1 TODGA | Sm | 5.99 | 0.777 | 0.788 | +0.011 |
| 2 TEHDGA | La | 0.04 | −1.398 | −1.393 | +0.005 |
| 2 TEHDGA | Sm | 0.11 | −0.959 | −0.961 | −0.002 |
| 3 DMDODGA | La | 4.13 | 0.616 | 0.572 | −0.044 |
| 3 DMDODGA | Pr | 17.5 | 1.243 | 1.221 | −0.022 |
| 3 DMDODGA | Sm | 259 | 2.413 | 2.387 | −0.026 |
| **3 DMDODGA** | **Nd** | **482** | **2.683** | **1.672** | **−1.011** ← 见下 |
| 4 | Nd | 11.7 | 1.068 | 1.071 | +0.003 |
| 4 | Sm | 40.9 | 1.612 | 1.616 | +0.004 |

**中位 |Δ| = 0.011；14/15 项 ≤ 0.044。**

### 2.2 唯一离群项的解释（重要）

配体 3 的 Nd：Table 1 印刷 **D_Nd = 482**，但**同一行** SF_Nd/Pr = 2.8。
而 SF_Nd/Pr = D_Nd / D_Pr = D_Nd / 17.5 = 2.8 ⇒ **D_Nd = 49**。
Figure 4 数字化得 logD 1.672 ⇒ D = 47。**三者（SF、Figure 4、数字化）一致指向 ~48，唯印刷的 482 不符。**

**⇒ 结论：数字化正确；原文 Table 1 的 D_Nd=482 是印刷/排版错误**（很可能应为 48.2，丢小数点）。
此发现已记入 `U37_DATA_PROVENANCE.json`，**未改动原始文献**。

### 2.3 跨子图一致性

配体 1（TODGA）在 7 个子图中重复出现。同一元素跨 panel 的 logD 极差：
**中位 0.054，最大 0.179**（14 个元素）⇒ 数字化可重复，且独立图之间自洽。

---

## 三、覆盖与缺失（诚实清单）

| 项 | 状态 |
|---|---|
| 配体 1,2,3,4,6,8,10,13,14,15 | 14 元素全覆盖 |
| 配体 5,7,11 | 10–13 元素（部分）|
| 配体 9 | 7 元素（浅桃色与背景接近，`NOT_RECOVERED` 部分）|
| 配体 12 | 5 元素（淡青色弱标记）|
| Pm (Z=61) | 无数据（无稳定同位素）|
| 右删失点 | 配体 3 的 Eu；配体 9 的 Dy、Er–Lu —— 标 `RIGHT_CENSORED`，**未赋数值** |

---

## 四、统计协议符合性（对照 PLAN §6）

| 协议 | 执行 |
|---|---|
| 1 先登记后看结果 | 见 §五 预注册金属对（Nd-Gd/Sm-Gd/Eu-Gd/La-Lu/Nd-Dy）|
| 2 按 DOI 聚类 | 每来源=1 DOI；未把同 DOI 重复当独立 |
| 3 重复测量非独立 | Mowafy 重复取均值 |
| 4 不同模型预测不重复计 | 未使用模型预测 |
| 5 删失保上限 | ✅ 删失点未赋数值 |
| 6 不随机拆分替跨来源验证 | ✅ 用留一配体 CV（非随机拆分）|
| 7 不凭 p 值定机制 | ✅ 只报效应量与范围，未做 p 值机制推断 |
| 8 报效应量与不确定性 | ✅ ΔΔG(kJ) 均值+范围；Table1 ±1σ |
| 9 逐配体/逐来源删除 | ✅ 留一配体 CV；跨来源符号表 |
| 10 保留负结果 | ✅ 4/5 符号翻转如实报告 |
| 11 无误差模型只给描述性判定 | ✅ U374 标 `MECHANISTIC_HYPOTHESIS` |
| 12 模型改动记版本 | 脚本均在 git，含 CALIBER_CARD |

---

## 五、预注册（PLAN §6.1）— 在看跨来源结果前登记的

**主要金属对**（预先登记）：Nd–Gd, Sm–Gd, Eu–Gd, La–Lu, Nd–Dy。
**主要假设** H37-1：这些金属对的交互双差符号在两来源间一致。
**结果：H37-1 被否定（1/5 一致）。** 其余金属对为探索性。

---

## 六、计算复现

| 脚本 | 作用 | 关键输出 |
|---|---|---|
| `u37_inventory.py` | 本地 PDF 清点 + SHA256 | U37_LOCAL_PDF_INVENTORY.csv |
| `u37_digitize_all.py` | Figure 4 全 8 子图数字化 | U37_FIG4_DIGITIZED_ALL.csv (415 点) |
| `u37_validate_digitization.py` | 对 Table 1 校验 | DIGITIZATION_VALIDATION.csv |
| `u37_build_matrix.py` | 标准化矩阵 | U37_DISTRIBUTION_MATRIX.csv (186 观测) |
| `u37_stats.py` | 双差 + 低秩 | U37_DOUBLE_DIFFERENCE.csv / U37_STATS.json |
| `u37_cross_ligandpair.py` | 同配体对跨来源 | U37_CROSS_LIGANDPAIR_CHECK.csv |
| `u37_ligand_audit.py` | 配体结构 + RDKit | U37_LIGAND_IDENTITY_AUDIT.csv (15/15) |

**全部脚本含 CALIBER_CARD；全部输入有 SHA256（见 U37_SOURCE_REGISTER.csv 与
research/raw_literature/u37/U37_INPUT_SHA256SUMS）。**

---

## 七、本阶段未能完成的（诚实）

1. **未做独立第三方复核**：Reviewer 成员在本轮未产出对 U37 的独立 verdict；
   Lead 自查不能替代独立复核。标 `UNREVIEWED_BY_INDEPENDENT`。
2. **数字化非「逐点人工点选」**：用像素颜色分类，虽有 Table 1 校验，
   但配体 9/12 覆盖不全，误差 ~±0.05–0.1 log。
3. **跨来源矛盾未完全消解**：Mowafy 转录中的配体强度顺序与 Stamberga 相反，
   本轮未能回溯到 Mowafy 原始表逐格核对（该转录非本轮生成）。
4. **未运行计算化学**（DFT/EXAFS 分析），按 PLAN §10 属非默认步骤。
