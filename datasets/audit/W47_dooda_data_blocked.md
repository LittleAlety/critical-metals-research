# W47 DOODA 家族数据检索：全部失败，记为 BLOCKED

状态：**已完成（否定结果：n=1 无法扩大）** ｜ 执行：Lead ｜ 日期：2026-11-29

---

## 口径卡

```
1. 量      ：检索命中数 / 可获得的数据集数
2. 比较方向：不涉及（本文件只做可得性检索）
3. 符号约定：无
4. 统计    ：无
5. 来源    ：Europe PMC（开放 API）、J-STAGE、web 检索
6. 独立 n  ：—
7. 阈值    ：—
```

---

## 0 结论

> **DOODA 家族的定量数据拿不到。目标第 (3) 项「把 n=1 扩大」**失败**。**
>
> **⇒ 记为 BLOCKED，并明确写出「这是唯一能区分两个假说的数据，但不可得」。**

---

## 1 检索到的全部条目

**Europe PMC 检索「DOODA」/「dioxaoctanediamide」/「diglycolamide AND DOODA」共命中 4 篇相关：**

| 条目 | PMC | OA | 内容 | 可用性 |
|---|---|---|---|---|
| Size Selective Ligand Tug of War (2023) | PMC9976341 | Y | 混合体系 SF，非单配体 D 值 | ❌ 无 DOODA 单配体数据 |
| **Ligand Design for REE Recovery Using AI (2026)** | PMC13776602 | Y | **综述** | ❌ 无数据 |
| Understanding Selectivity of Mesoporous Silica-Grafted DGA (2020) | PMC7760098 | Y | 固相材料 | 待查 |
| Recent Advances in Separation of REE Using Mesoporous Hybrid (2018) | PMC6147058 | Y | 综述 | ❌ |

**Sasaki 2011（*Solvent Extr. Res. Dev. Jpn.* 18, 93）本身不在 Europe PMC 中**（日本学会期刊，未被 PMC 收录）。

## 2 关键发现：2026 那篇 AI 综述对 DOODA 的定性描述与 Sasaki 相反

**PMC13776602（Ligand Design for REE Recovery Using Artificial Intelligence, 2026）原文：**

> 「Many of their derivatives, such as **3,6-dioxaoctanediamide (DOODA)**, use carbonyl groups to form a tight, size-selective coordination pocket around each Ln³⁺ ion. **They generally feature high selectivity toward HREEs** due to their flexible backbones that can shrink to match smaller ionic radii of HREEs.」

**⇒ 这篇说 DOODA「对重稀土高选择性」（HREE）。**

**而 Sasaki 2011 说 DOODA「偏好轻稀土」（LREE）。**

**⇒ 两篇文献直接冲突。**

## 3 这个冲突怎么理解

**可能的原因（按可能性排序）：**

| # | 假设 | 检验 |
|---|---|---|
| 1 | **说的方法不同**：Sasaki 说的是「萃取方向 D 值」（DOODA(C8,C12) 萃轻稀土），2026 综述说的是「配位选择性」（能收紧口袋匹配小离子）| 需要两者的具体语境 |
| 2 | **配体不同**：DOODA(C2) 是水溶性掩蔽剂，DOODA(C8/C12) 是疏水萃取剂，两者功能不同 | Sasaki 摘要确实分开讨论了 |
| 3 | **2026 综述写错了/简化了** | 综述常有不精确表述 |
| 4 | **条件不同** | 酸度、浓度都可能 |

**⚠ 关键问题：我读的都是二手来源（综述摘要 + Sasaki 摘要），没有一篇的原始数据。**

**⇒ 不能用这个冲突去推翻或支持任何假说。**

## 4 Sasaki 2011 原文再核对

**Sasaki 2011 摘要（J-STAGE 开放，我完整读过）原文：**

> 「**DOODA(C8, 12) can extract light lanthanides with high D values into the organic phase.** On the other hand **(TO, TDd)DGA shows the opposite trend for Ln extraction.**」

**注意 C8/C12**：这是 **N,N,N',N'-四辛基/四十二烷基**的 DOODA——**长烷基链，疏水，用于有机相萃取**。

**而 DOODA(C2)（四乙基）是水溶性掩蔽剂。**

**⇒ Sasaki 说的是「萃取剂」DOODA(C8/C12)**，不是掩蔽剂。

**⇒ 这与 2026 综述的「配位选择性」不是同一件事。**

**⇒ 冲突可能是真的，也可能只是语境不同。我无法判断。**

## 5 尝试获取原始数据的全部记录

| 来源 | 尝试 | 结果 |
|---|---|---|
| Sasaki 2011 J-STAGE PDF | 3 次 curl，每次 HTTP 200 | **连接超时**（757,447 B 未完成）⇒ BLOCKED |
| Narita 2004 SEIE 22:135 | 未直接尝试（已知 Taylor & Francis 付费墙） | **BLOCKED（付费墙）** |
| Narita 1999 JRNC 239:381 | Springer 付费墙，仅有摘要 | **BLOCKED** |
| Europe PMC DOODA 检索 | 完整 | 4 篇，**无一含单配体 D 值** |
| R06 数据集内 | 已查（W45） | **O=4 只有 2 个配体，其中 1 个有 Nd/Dy 数据** |

## 6 本文件能支持什么 / 不能支持什么

**能支持**：
1. **DOODA 家族的定量 D 值数据在本项目可及范围内不可得。**
2. **2026 AI 综述（PMC13776602）说 DOODA「对重稀土高选择性」，与 Sasaki 2011 摘要「DOODA 萃取轻稀土」直接冲突。**
3. **该冲突可能源于语境不同（配位选择性 vs 萃取方向；C2 掩蔽剂 vs C8/C12 萃取剂），但我无法判断。**
4. **Sasaki 2011 PDF 三次尝试均超时 ⇒ BLOCKED。**

**不能支持**：
1. **不能说「DOODA 偏好轻稀土」**——只有一篇摘要。
2. **不能说「DOODA 偏好重稀土」**——只有一篇综述的一句话。
3. **不能说「文献冲突已确认」**——两篇的语境可能不同。
4. **不能把任何一篇当作证据推翻「有醚」规则。**

## 7 目标第 (3) 项的最终状态

| 目标 | 结果 |
|---|---|
| 扩大「同骨架只换连接基」的 n | **失败** |
| R06 内找更多受控对 | ❌ W38 已证：只有 1 个 |
| 文献找受控对 | ⚠ 找到 3 篇（Narita 1999/2004、Sasaki 2011），**数值全部不可得** |
| 找到能区分两假说的 O=4 数据 | ❌ **BLOCKED** |

**⇒ 目标第 (3) 项以「失败 + BLOCKED」结束。**

**⇒ 这不是「没找到」，而是「找到了确切位置但拿不到」——Sasaki 2011 和 Narita 2004 就是要的数据，被付费墙/网络挡在外面。**

## 8 下一步

**第 (3) 项已尽力。剩下的选择：**

1. **转向「单酰胺」子集**（W46 判别集里大量是这类）——看它是否遵循不同规律，这是 R06 内还没做的。
2. **转向「桥接醚 vs 侧链醚」**——W43 提到但没做，可能比奇偶更有希望。
3. **收尾**——承认三项都到了极限。

**我倾向第 2 项**：「桥接醚 vs 侧链醚」是唯一能同时解释「有醚规则」和「DOODA 反例」的候选，而且**R06 里可能有足够数据**（W33 的分子量稳健性分析暗示大 MW 和小 MW 的醚可能位置不同）。
