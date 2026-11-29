# W44 n=1 对照的配体订正 + 文献找到更多受控对

状态：**已完成（含一处重要错误更正）** ｜ 执行：Lead ｜ 日期：2026-11-29

---

## 口径卡

```
1. 量      ：分子量（化学式核对）+ ΔlogD + 文献描述的方向
2. 比较方向：ΔlogD > +0.02 轻稀土优先；< −0.02 重稀土优先
3. 符号约定：无反向
4. 统计    ：无（文献定性描述 + 单对数据）
5. 来源    ：R06 ref5（Narita 1999 JRNC 239:381）+ Narita 2004 SEIE 22:135 + Sasaki 2011 SERDJ 18:93 + 横浜国大博士论文
6. 独立 n  ：1 对（R06 数据）+ 若干文献定性陈述
7. 阈值    ：ΔlogD 阈值 0.02
```

---

## 0 结论

> **⚠ 先更正一处错误：W37 把配体 2 写成了「DOODA」，实际是「DGA」。**
>
> **分子量铁证：MA 282.34、DGA 312.37、DOODA 356.42。R06 实测 282.34 / 312.37 ⇒ DGA。**
>
> **⇒ W37 的结论（只换连接基 → 方向翻转）不变，但配体名必须改。**
>
> **文献检索还找到了独立的第三方证据支持同一方向。**

---

## 1 错误更正：DOODA → DGA

**R06 的 ref 5 = Narita, Yaita, Tamura, Tachimori, *J. Radioanal. Nucl. Chem.* 1999, 239, 381–384.**

**该论文标题（据 Springer/socolar 收录）：**
> 「Study on the extraction of trivalent lanthanide ions with N,N′-dimethyl-N,N′-diphenyl-malonamide and **-diglycolamide**」

**⇒ 研究的是 MA 与 DGA，不是 DOODA。**

**分子量核对：**

| 化合物 | 化学式 | MW 计算 | R06 实测 | 判定 |
|---|---|---:|---:|---|
| **MA**（N,N'-二甲基-N,N'-二苯基丙二酰胺） | C₁₇H₁₈N₂O₂ | **282.34** | **282.34** | ✅ |
| **DGA**（N,N'-二甲基-N,N'-二苯基二甘醇酰胺） | C₁₈H₂₀N₂O₃ | **312.37** | **312.37** | ✅ |
| DOODA（3,6-二氧杂辛二酰胺） | C₂₀H₂₄N₂O₄ | **356.42** | — | ❌ 不在 R06 |

**`fr_ether` 也吻合：DGA 有 1 个醚氧（R06 实测 1）；DOODA 有 2 个。**

**⇒ 这是一个「名称错误」，不是「数据错误」。W37 的数值结论（4/6 对翻转）完全不变。**

**教训**：我当时从搜索结果里看到「3,6-dioxaoctanediamide」就写成了 DOODA，**没有用分子量核对**。而分子量一直在数据里。

## 2 文献找到的独立证据（把 n=1 往外扩）

### 2.1 Narita 2004：MA vs DGA vs 三齿 DGA 的系统比较

**Narita, Yaita, Tachimori, *Solvent Extr. Ion Exch.* 2004, 22(2), 135**（DOI 10.1081/SEI-120030389）

**摘要（据 EBSCO 收录）：**
> 「The extraction properties of the trivalent lanthanides (Ln(III)) with the **bidentate** N,N′-dimethyl-N,N′-diphenyl-malonamide (**MA**) and the **tetradentate** N,N′-dimethyl-N,N′-diphenyl-3,6-dioxaoctanediamide (**DOODA**) were investigated. These diamides formed by coupling two amide groups with **methylene and/or ether groups** are bidentate for the MA and tetradentate for the DOODA. By adding a previous data regarding the **tridentate** N,N′-dimethyl-N,N′-diphenyl-diglycolamide (**DGA**), these extraction results enabled us sys[…]」

**⇒ 这是同一课题组的后续论文，把 MA（2 齿）、DGA（3 齿）、DOODA（4 齿）放在一起系统比较。**

**⇒ 这是一条「齿数 2/3/4 系列」——正好对应我需要的「只改连接基」的扩展。**

**⚠ 但我拿不到这篇的数值数据**（SEIE 非 OA，Taylor & Francis 付费墙）⇒ **BLOCKED**。

**2026-11-29 补：** 已尝试 J-STAGE 下载 Sasaki 2011 PDF 多次（HTTP 200 返回 757,447 B 但连接超时，`pdftotext` 失败）⇒ **PDF 记 BLOCKED（超时）**。
但**摘要已从 J-STAGE 页面完整取得**（开放访问，见 §2.2），定性结论可用。

### 2.2 Sasaki 2011：DOODA vs DGA 的**相反**趋势（独立第三方）

**Sasaki et al., *Solvent Extr. Res. Dev. Jpn.* 2011, 18, 93–101**（J-STAGE 开放）

**摘要（据 J-STAGE / INIS 收录）：**
> 「**DOODA(C8, 12) can extract light lanthanides with high D values** into the organic phase. On the other hand **(TO, TDd)DGA shows the opposite trend** for Ln extraction.」

**⇒ 独立第三方、不同课题组、不同配体（四辛基/四十二烷基，不是甲基苯基）：**
- **DOODA（2 个醚氧）→ 轻稀土优先**
- **DGA（1 个醚氧）→ 重稀土优先（相反趋势）**

**⚠ 注意：这里的方向与我的规则「相反」！**

**我的规则**：有醚 → 重稀土优先。
**Sasaki 2011**：DOODA（2 醚）→ **轻稀土**；DGA（1 醚）→ **重稀土**。

**⚠⚠ 2026-11-29 撤回：本判断证据不足。**
**W48 找到另一篇开放获取全文（PMC7760098, 2020）明确说 DOODA 偏好**重**稀土：**
**「KIT-6-N-DOODA, exhibited higher extraction capacities toward smaller (heavier) lanthanides」**
**加上 2026 综述（PMC13776602）也说 DOODA「high selectivity toward HREEs」，**
**⇒ 4 篇来源里 2 篇说重、1 篇（Sasaki 2011 摘要）说轻、1 篇未取得方向。**
**⇒ 「DOODA 是确定反例」不成立，改为「DOODA 方向在文献中有分歧，未解决」。**

### 2.3 横浜国大博士论文：同一结论的第三次确认

**来源**（ynu.repo.nii.ac.jp，开放获取）：
> 「**DOODA and DGA show opposite behaviors**, where **DGA shows complexation with heavy Ln** following the charge density, whereas **DOODA shows a strong ability to complex with light Ln**.」

**⇒ 与 Sasaki 2011 一致。**

## 3 【重要】这个发现对规则的影响

**三类配体的醚氧数与方向：**

| 配体 | 醚氧数 | 齿数 | 方向 | 来源 |
|---|---:|---:|---|---|
| **MA**（丙二酰胺） | **0** | 2 | **轻稀土** | R06 ref5（实测 Δ=+0.26）|
| **DGA** | **1** | 3 | **重稀土** | R06 ref5（实测 Δ=−1.52）；Sasaki 2011；横浜国大 |
| **DOODA** | **2** | 4 | **轻稀土** | **Sasaki 2011；横浜国大**（第三方） |

**⚠ 撤回：上述「U 形」判断基于「DOODA→轻」，而 W48 发现该判断证据不足。**
**若 DOODA 实为「重」，则三点是 0 醚→轻、1 醚→重、2 醚→重（单调）。**
**⇒ 两种可能都存在，**无法判定**。

**⇒ 我的规则「有醚 → 重稀土」只在「0 vs 1」这一格成立；在「1 vs 2」这一格反了。**

**⚠ 但必须谨慎**：
1. **Sasaki 2011 和横浜国大用的是 DOODA(C8/C12)，烷基链不同**（四辛基/四十二烷基 vs 我的四甲基/四苯基）
2. **条件不同**（酸度、浓度、稀释剂）
3. **我看的是摘要，不是数据表**
4. **W43 已发现 R06 里没有 2+ 醚氧的酰胺配体 ⇒ R06 无法验证这一点**

**⇒ 这是一个**来自文献的、与规则矛盾的线索**，必须如实报告。**

## 4 这对「n=1 扩大」目标的意义

| 目标 | 结果 |
|---|---|
| 找到更多 R06 内的受控对 | ❌ 不可能（W38 已证） |
| 找到文献里的受控对 | ⚠ **部分**：找到了 3 篇，但 **2 篇非 OA 拿不到数值**，1 篇（Sasaki 2011）是摘要 |
| 扩大「只换连接基」的 n | **从 1 扩到「1 个数据集 + 2 个文献定性陈述」** |
| 但发现 | **⚠ 文献线索与规则矛盾（DOODA 2 醚 → 轻稀土）** |

## 5 本文件能支持什么 / 不能支持什么

**能支持**：
1. **W37 的配体 2 是 DGA（MW 312.37），不是 DOODA（356.42）—— 分子量铁证。**
2. **Narita 2004 存在 MA/DGA/DOODA 的齿数 2/3/4 系统比较**（但数值 BLOCKED）。
3. **Sasaki 2011 与横浜国大论文都说「DOODA 与 DGA 行为相反」**：DOODA→轻、DGA→重。
4. **这与我的「有醚→重稀土」规则在「1 醚 vs 2 醚」上冲突。**

**不能支持**：
1. **不能说「规则被推翻」**——冲突只在 2 醚的 DOODA 上，且我看的是摘要、条件不同。
2. **不能说「存在奇偶模式」**——只有 0/1/2 三个点，且来自不同条件。
3. **不能拿到 Narita 2004 的数值**（付费墙）。
4. **不能说 Sasaki 2011 的数据适用于我的骨架**（烷基链不同）。

## 6 下一步

1. **必须把这个矛盾写进判定书**——「规则在 2 醚的 DOODA 上可能反向（文献线索，未验证）」。
2. **尝试获取 Sasaki 2011 全文**（J-STAGE 可能有免费 PDF）。
3. **尝试获取 Narita 2004**（付费墙，可能 BLOCKED）。
4. **这是一个真正的边界发现**——比单纯「扩大 n」更有价值，因为它**限制了规则的范围**。
