# 系统性「总组成重核」审计报告

**生成**：2026-12-04 · `scripts/pe_g25_composition_audit.py`

**纪律来源**：DEC-1016 —— 判断两个分子是否构成 matched 对照，**必须比较「总取代基组成多重集」**，而不是比较「臂」。

## 一、按分子式分组（与命名无关的独立判据）

| 总 C | 总 H | 组内配体 | 判定 |
|---|---|---|---|
| 9 | 20 | Kolesar2024/MODGA, PROJECT/LI | **同分异构体组** |
| 12 | 25 | Kolesar2024/pyrODGA, Kolesar2024/morODGA | **同分异构体组** |
| 13 | 27 | Kolesar2024/pipODGA | — |
| 14 | 30 | Kolesar2024/HODGA, Kolesar2024/EDdDGA | **同分异构体组** |
| 15 | 32 | Kolesar2024/iPDdDGA | — |
| 16 | 33 | Kolesar2024/PyrrDdDGA | — |
| 16 | 34 | Kolesar2024/EHODGA, Kolesar2024/HDDGA, Kolesar2024/BDdDGA | **同分异构体组** |
| 18 | 38 | Kolesar2024/ODDGA, Kolesar2024/HDdDGA | **同分异构体组** |
| 20 | 42 | Kolesar2024/EHDdDGA, Kolesar2024/ODdDGA | **同分异构体组** |
| 22 | 46 | Kolesar2024/DDdDGA | — |

**⇒ 同分异构体组数：6**

## 二、本项目配体比较点的分类审计

### H01 核心对照 —— LI(DMDODGA) vs LII

- **总组成**：★ 未在本表核（LII 的臂写法未知）
- **⇒ ★ 必须先查清 LII 的两臂写法再判定**

### DEC-956/957 支化 vs 链长 —— TODGA vs T2EHDGA vs DMDODGA（Stamberga 1/2/3）

- **总组成**：配体 1 = 4×n-C8；配体 2 = 4×2-EH；配体 3 = Me+Oct
- **⇒ ★ 总组成全部不同 ⇒ 这是「取代基身份」对照，**不是**「同集合不同分配」对照**

### DEC-1008 三点序列 —— Stamberga 9 / 10 / 3

- **总组成**：9 = Me×2+Oct×2；10 = Me×1+Oct×2；3 = Me×1+Oct×1
- **⇒ ★★ 总组成互不相同 ⇒ 已撤销（DEC-1015）**

### DEC-998 结构异构体 3 vs 9 —— Stamberga 3 vs 9

- **总组成**：3 = Me×1+Oct×1；9 = Me×2+Oct×2
- **⇒ ★★ 总组成不同 ⇒ **不是同分异构体**！DEC-998 的「结构异构体」表述需修订**

### DEC-994 立体位阻排序 —— DMDODGA < TODGA < TEHDGA（Stamberga 3/1/2）

- **总组成**：3 = Me+Oct；1 = 4×n-C8；2 = 4×2-EH
- **⇒ 总组成不同 ⇒ 「位阻」比较成立（因位阻确实随取代基身份变），但**不是**同组成对照 ⇒ 结论「位阻越小结合越强」仍成立（非同分异构不影响）**

### DEC-995 支化双面性 —— Stamberga 4/5/6 与 13/14/15

- **总组成**：每组内臂身份随位置同变
- **⇒ 位置序列 **本身不是 matched** ⇒ 该证据只能作「位置+身份」的复合观察**

### Kolesar 16 个 DGA —— R1≠R2 的不对称系列

- **总组成**：各配体总组成互不相同
- **⇒ ★ 它们是「取代基身份」维度的对照，**不是** H01 所要的「同一集合的分配」对照**

