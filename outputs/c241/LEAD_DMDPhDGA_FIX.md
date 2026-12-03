# C241：DMDPhDGA 的取代基是苯基，不是苄基（identity-curator 推断有误）

- 日期：2026-12-03
- 触发：核对 identity-curator 扩展的 865 行 `ether_isomer_search.csv`
- 源：Mowafy 2014 Table 1（`sources/original_pdfs/Mowafy2014_SPT_128_18-24.pdf` 第 3 页 p.20）

---

## 一、原文写的什么

**Mowafy 2014 Table 1 表头：**

| 配体 | R | R' |
|---|---|---|
| DMDPhDGA | **CH3** | **Ph** |
| DMDODGA | CH3 | C8H17 |

**正文 p.20 也说**：
> "The diglycolamides from the third group possessed the same R (methyl) chain and differed in the R0 (**n-octyl or phenyl**) substituents: DMDODGA and DMDPhDGA."

**⇒ 每个酰胺氮上是 CH3 + Ph（苯基，C6H5）—— 名字 "DM-DPh-DGA" 也是这个意思（dimethyl-diphenyl）。**

## 二、identity-curator 写成了苄基

**它给的 SMILES：**
```
CN(C)C(=O)COCC(=O)N(C)CC1=CC=CC=C1
```

**这是 N-甲基-N-苄基（benzyl = CH2-C6H5），不是 N-甲基-N-苯基。**

| SMILES | 结构 | 分子式 | MW |
|---|---|---|---:|
| `...N(C)CC1=CC=CC=C1`（ident 写的） | 甲基 + **苄基** | **C14H20N2O3** | 264.32 |
| `...N(C)c1ccccc1`（应为） | 甲基 + **苯基** | **C13H18N2O3** | 250.30 |
| **`...N(C)(c1ccccc1)` 两侧都是甲基+苯基** | **甲基 + 苯基（每侧）** | **C18H20N2O3** | **312.37** |

**⇒ 正确的是第三行：C18H20N2O3，每个 N 上 CH3 + Ph。**

## 三、这个错误可以交叉验证

**同一批数据里还有 DMDPDGA（`audit/D25` / 早期 C219 分析用过）：**
```
CN(C(=O)c1cccc(C(=O)N(C)c2ccccc2)n1)c1ccccc1   ← 这个是吡啶二酰胺，不是 DGA
```

**但更直接的证据：我此前在 C219 分析里遇到过 `DMDPDGA`（C18H20N2O3，含醚），那是每个 N 上甲基+苯基的 DGA —— 与 DMDPhDGA 同义。**

**⇒ C18H20N2O3 这个分子式是对的。**

## 四、影响范围

| 用途 | 影响 |
|---|---|
| **H02（支化距离）** | DMDPhDGA 是「芳基 vs 烷基」对照的关键点；分子式错了会影响结构分类 |
| **H15（改变类型不同）** | 苯基属「芳基取代」，苄基属「烷基+芳环」——分类不同 |
| **ether_isomer_search.csv 的 9 种分子式** | 其中一种（C14H20N2O3）是错的，应为 C18H20N2O3 |
| **「0 组同分子式不同醚氧数」这个结论** | **不受影响** —— 因为所有配体醚氧数都是 1，错在碳数/芳基形式，不在醚氧 |

## 五、但这个错误暴露一个更大的问题

**identity-curator 的 861 行 SMILES 全部标注 `SMILES inferred from known_smiles`。**

**「inferred from known_smiles」是什么意思？** 如果是：
- 从配体名字按命名规则推 → **那就是我做的同一件事，不是独立验证**
- 从别的 CSV 的 `smiles` 列复制 → **那要说明是哪个文件**

**DMDPhDGA 这个错误说明：按名字推 SMILES 会出错**（phenyl vs benzyl 是典型混淆点）。

**⇒ 所以「865 行、9 种分子式」这个扩展搜索看起来规模大，但其中 861 行是推断的，
不能算「独立的结构验证」。**

**它的真正价值只有一个：证明**按命名规则推断后**，所有配体的醚氧数都是 1。**
**这个结论我早就有了（从 DGA 骨架定义）。**

## 六、诚实边界

| 不声称 | 理由 |
|---|---|
| 「ident 的 865 行是结构验证」 | **861 行是推断的，不是原文结构** |
| 「只有 DMDPhDGA 一个错」 | 我只查了这一个；其余 8 个配体未逐一核对（TIBDGA 的异丁基、DIBDODGA 的不对称取代都可能出错） |
| 「C18H20N2O3 一定对」 | 依据是原文 `R'=Ph` + 名字 DM-DPh；**未从原文结构图核对** |

## 七、一句话

> **Mowafy 原文 Table 1 明确写 DMDPhDGA 的 R' = Ph（苯基）。**
> **identity-curator 推断成了苄基（多一个 CH2），分子式从 C18H20N2O3 变成 C14H20N2O3。**
>
> **这暴露了「按名字推 SMILES」这个方法本身的风险 —— phenyl/benzyl 是最典型的混淆点。**
>
> **但它不影响「醚氧数 = 1」这个结论**（所有配体的醚氧数都是 1，与碳数无关）。
