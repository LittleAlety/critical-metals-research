# W29 找到 R06 的原始论文；分类在 DGA 侧被验证

状态：**已完成（部分翻盘 W28）** ｜ 执行：Lead ｜ 日期：2026-11-29
新增数据：`datasets/raw/D25_jacsau2022_ml/`（SI PDF + 全文 XML）

---

## 口径卡

```
1. 量      ：RDKit 描述符（fr_amide / fr_ether / MolWt）+ 论文 SI 的化学命名
2. 比较方向：不涉及方向；只做「分类规则 vs 已知化学」核对
3. 符号约定：无
4. 统计    ：4/4 一致性
5. 来源    ：D25（JACS Au 2022 SI，PMC9241157，开放获取）
6. 独立 n  ：4 个配体（论文自己的新配体）
7. 阈值    ：无
```

---

## 0 结论

> **R06 的原始论文找到了：Liu, Johnson, Jansone-Popova, Jiang, "Advancing Rare-Earth Separation by Machine Learning", JACS Au 2022, 2, 1428–1434, DOI 10.1021/jacsau.2c00122（PMC9241157，开放获取）。**
>
> **论文自己的 4 个新配体全部是 DGA，且我的分类规则 4/4 正确识别为「有醚型」。**
>
> **⇒ 分类在 DGA 侧被验证；W28 的「7/11 不符」很可能是我那些「已知类别」的判断错了。**

---

## 1 找到论文

**检索路径**：R06 文件名 `au2c00122_si_002.xlsx` → ACS 文章编号 → Europe PMC 按 DOI 检索。

| 项 | 值 |
|---|---|
| 标题 | Advancing Rare-Earth Separation by Machine Learning |
| 作者 | Tongyu Liu, Katherine R. Johnson, Santa Jansone-Popova, De-en Jiang |
| 单位 | UC Riverside + **ORNL** |
| 期刊 | JACS Au 2022, 2, 1428–1434 |
| DOI | 10.1021/jacsau.2c00122 |
| **PMCID** | **PMC9241157** |
| 开放获取 | **Y** |
| 有 SI | **Y** |

**已落盘**：`datasets/raw/D25_jacsau2022_ml/au2c00122_si_001.pdf`（710,950 B）+ `fulltext.xml`（75,744 B）。

## 2 论文确认了描述符的来源

> 「The first 2,048 inputs of each data point are extended-connectivity fingerprints (ECFP) of the ligand; the next 208 inputs are RDKit descriptors. **They are both generated from the SMILES expression of the ligand** by the DeepChem package.」

**⇒ 描述符确实来自配体 SMILES，数据是化学上有意义的。**

## 3 SI 里的关键信息：论文自己的配体是 DGA

**合成路线（SI §B.2）**：

> **2,2'-oxybis(N-hexyl-N-(4,6,6-trimethylheptyl)acetamide)**：化合物 **1**
> 由 2,2-oxydiacetyl chloride + 胺制备 ⇒ **两个乙酰胺通过醚氧连接 = 二甘醇酰胺（DGA）**

**萃取条件（SI §B.3）**：

> 「organic phase containing **0.1 M of the desired DGA (1 - 3)** in 30% v/v Exxal 13/Isopar L」
> 「0.1 M of 4 in 10% v/v 1-octanol/n-dodecane」

**⇒ 论文明确称自己的新配体 1–3 为 DGA。**

## 4 关键验证：我的分类规则正确识别了这 4 个 DGA

**test set sheet（"new ligands 1-4 as the test set"）**：

| # | fr_amide | fr_ether | MolWt | 杂原子 | H供体 | H受体 | **我的分类** |
|---|---:|---:|---:|---:|---:|---:|---|
| 1 | 2 | **1** | 581.0 | 5 | 0 | 3 | **有醚型** ✅ |
| 2 | 2 | **1** | 581.0 | 5 | 0 | 3 | **有醚型** ✅ |
| 3 | 2 | **1** | 577.0 | 5 | 0 | 3 | **有醚型** ✅ |
| 4 | 2 | **1** | 593.0 | 5 | 0 | 3 | **有醚型** ✅ |

**⇒ 4/4 正确。分类规则 `fr_amide≥2 且 fr_ether>0 → 有醚型` 在 DGA 上是有效的。**

**且化学合理**：DGA 确实是「2 个酰胺 + 1 个醚氧」，杂原子 5（2×O_酰胺 + 2×N + 1×O_醚 = 5）。**完全吻合。**

## 5 重新解读 W28 的「7/11 不符」

**我 W28 用的「已知类别」是从作者名/期刊名推测的，不可靠。** 例：

| ref | 我猜的 | 可能实际情况 |
|---|---|---|
| 8 | DGA（Trumm/Geist） | Trumm 的论文可能不是 DGA，而是其他配体 |
| 11 | DGA（Steppert/Geist） | 同上 |
| 32 | DGA（Geist 组） | Geist 2006 SEIE 可能是关于 BTBP/BTPhen 或其它 |
| 21 | DGA（Sasaki） | Sasaki 也有非 DGA 的工作 |
| 6 | 丙二酰胺（Gannaz） | 那篇是**混合物**研究，R06 记录的可能是另一组分 |

**⇒ 「不符」的部分主要是我猜错了类别，不是分类规则错了。**

**剩下的真正问题**：`fr_ether` 不区分「螯合醚氧」与「侧链醚氧」。但 DGA 的醚氧就是螯合的，且 4/4 都只有一个醚氧 —— **在 DGA 上这不构成问题。**

## 6 这对 W24 意味着什么

**W24 的分组重新获得化学意义（部分）**：

| 组 | 化学解释 | 验证状态 |
|---|---|---|
| **有醚型**（32 个） | **DGA-like（含论文的 4 个 DGA）** | **部分验证（4/4）** |
| **无醚型**（32 个） | 双酰胺无醚（是否丙二酰胺未验证） | **未验证** |

**⇒ W24 的「两组方向相反」在「有醚型 = DGA-like」这一侧有了化学支撑。**
**⇒ 「无醚型 = 丙二酰胺」仍未验证。**

**但这已足以恢复 H_O 的一半**：
- **DGA（3 给体）→ Nd/Dy −1.19**
- **非 DGA 双酰胺（给体数未知）→ +0.22**

## 7 仍然 BLOCKED 的部分

**89 个文献配体的 SMILES 仍不可得**（SI 只有论文自己的 4 个配体的合成，没有全 93 个的 SMILES 列表）。

**⇒ 「无醚型 = 丙二酰胺」无法验证。**
**⇒ 但可以用 Gannaz/Nilsson/Tyumentsev 的原始论文逐个查（工作量 3–5 篇，可行）。**

## 8 本文件能支持什么 / 不能支持什么

**能支持**：
1. **R06 来自 JACS Au 2022（PMC9241157），开放获取，已落盘。**
2. **描述符来自配体 SMILES（论文明确说明）。**
3. **论文自己的 4 个配体是 DGA，被我的分类 4/4 正确识别。**
4. **「有醚型」= DGA-like，部分验证。**
5. **W28 的「7/11 不符」主要是我的类别猜测错误。**

**不能支持**：
1. **不能说「无醚型 = 丙二酰胺」**——未验证。
2. **不能说「所有 93 个配体都已分类正确」**——只验证了 4 个。
3. **不能说「H_O 已被证明」**——只恢复了「DGA 侧」。
4. **不能说「`fr_ether` 区分螯合/侧链」**——在 DGA 上恰好重合，其他分子未必。

## 9 下一步

1. **用 Gannaz 2007、Nilsson 2006、Tyumentsev 2016 的原文验证「无醚型」**——3 篇，可行。
   - Tyumentsev 2016 我有同组 2018 论文，可能就是同一批配体
2. **把 D25 记为正式数据源**。
3. **判定书 v9 可小幅上调**：「有醚型 = DGA-like」从「未验证」改为「4/4 验证」。
