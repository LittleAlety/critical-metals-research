#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_h01_rebuild.py — 重建汇总报告的 H01 条目（清理过时/错误/重复表述）
============================================================
CALIBER_CARD
  C  Context      : H01 条目累积了过时表述（DEC-1015 已撤销的「配体 3 与 9 是同分异构体」）
                    与重复段落（PE-G12 的「外部定位」出现两次），
                    且尚未反映 H01 的判定升级（SUPPORTED_WEAK）与检验设计的精确化。
  A  Assumption   : 以「### H01」到「### H02」为整段替换。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H01 条目重建完毕
  R  Reproduce    : python scripts/_upd_review_h01_rebuild.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

NEW = """### H01 两端取代基均衡 —— SUPPORTED_WEAK

**判定**：PENDING → **SUPPORTED_WEAK**（2026-12-04 PE-G25，DEC-1020）

**★ 匹配性核实（PE-G25 / DEC-1018）—— 这是 H01 能被检验的前提**
- H01 的 `new_data_required` 是「**matched N substitution arrangements**」
- **Lᴵ 与 Lᴵᴵ 就是真正的同分异构体对**（Liu 2022 原文两处写明：
  「**N,N′-dimethyl-N,N′-dioctyl diglycolamide (Lᴵ)**」与
  「**N,N-dimethyl-N′,N′-dioctyl diglycolamide (Lᴵᴵ)**」，
  并自述为「**Two isomeric diglycolamide extractants**」）
  ⇒ 总组成同为 **Me×2+Oct×2**，**仅两端分配方式不同**
- **★ 这正是 H01 所要求的 matched 对照本身**

**★ 方向性检验通过（DEC-1020，3 M HNO₃，同批次同条件，14 元素）**

| 指标 | Lᴵ（较均衡） | Lᴵᴵ（最不均衡） |
|---|---|---|
| D_La | 0.2800 | 0.3800 |
| D_Lu | 1351.1600 | 193.5600 |
| **SF_Lu/La** | **4825.5714** | **509.3684** |
| **比值** | **9.4736×** | — |

- **LI 优于 LII 的元素 = 12/14**（仅 La 0.7368、Ce 0.6509 例外）
- 轻稀土段 La–Nd 的 D 比中位数 = **1.2239**；重稀土段 Gd–Lu = **6.9806**
- **★ 精确表述**：均衡提高的是「**重端相对于轻端的富集**」，**不是所有元素的 D**
  （仅 La/Ce 例外）——与原文「the extraction performance of Lᴵᴵ for La and Ce is better
  than that of Lᴵ, and the extraction performance of Lᴵ for heavy lanthanides is much better」
  完全一致
- **★ 交叉点**：Ce 与 Pr 之间（Ce 的 LI/LII = 0.651，Pr 的 1.458）

**★ 检验设计的精确化（PE-G26/G27）：「不均衡度」有两个独立的量**

| 体系 | 变的是什么 | 分离的维度 | 能否检验 H01 |
|---|---|---|---|
| **本项目 Lᴵ/Lᴵᴵ** | **同一组取代基（Me×2+Oct×2）在两端的分配** | **分配不均衡度** | **能**（9.4736×）|
| **Ravi 2016 的 4 配体组** | **两端的取代基身份**（组成也变）| **身份不均衡度** | **不能** |

- **★ Ravi 2016 的同分异构体组**（PE-G26 审计）：**TODGA / D²DHDGA / DEHDODGA / TEHDGA
  的总组成同为 C64H136**（摘要原文的完整名称确认臂分配：N,N-di-2-ethylhexyl-N′,N′-di-octyl 等），
  实测 D 排序 **TODGA > D²DHDGA > DEHDODGA > DBD³DGA > TEHDGA**
- **★ 读法**：**对称且全正构的 TODGA 最好，对称但全支化的 TEHDGA 最差**，三个不对称的居中
  ⇒ **在该体系中「对称/不对称」不是决定因素，「两端身份」才是**
  ⇒ **该组虽强，但不能直接检验 H01**
- **★ ⇒ 二者不矛盾，但也不能互相代替。**

**★ 外部定位（PE-G12，Stamberga et al. 2020, *Inorg. Chem.*）**
- 该文给出 **15 个 DGA × 14 个镧系**、**triplicate**、且定义了 **SF_Lu/La = D_Lu/D_La**
  （与本项目同一指标），**其中配体 3 就是 DMDODGA = 本项目的 LI**
- 原文给出**立体位阻的定量排序**：「the reduction of the steric hindrance around the metal
  center (**DMDODGA < TODGA < TEHDGA**) results in a dramatic increase in the extraction strength」
  ⇒ **位阻越小结合越强** ⇒ **★ 本项目 LI 正是位阻最小的一端**
- **★ 边界**：介质为 **3 M HCl**（本项目 3 M HNO₃）、有机相为 Isopar L + 30% Exxal 13
  ⇒ **数值不可直接比较，仅趋势可参照**
- **★ 计划落空（如实记录）**：原计划的「SF_Lu/La 交叉检验」**不可行** ——
  原文 Table 1 **无 D_Lu** ⇒ 指标不同，不可对照（DEC-921）

**★ 首次获得机制层解释（PE-G06，Zhao et al. 2025 NET，开放获取）**
- Zhao 2025（同 Liu2022 课题组，**条件与本项目基本一致**：40/60 辛醇/煤油、3 M HNO₃、O:A=1:1）
  比较了两个只差**支链位置**的不对称 DGA：
  **Lᴵ = DMDEHDGA（α-乙基己基）**、**Lᴵᴵ = DMD2EHDGA（β-乙基己基）**
- **配体浓度依赖斜率**：**Lᴵᴵ 的 6 个斜率高度整齐（1.76–2.04）**，
  而 **Lᴵ 的 La 斜率 2.31 明显偏离其余（1.94–2.11）**
  ⇒ **与本项目高度对应**：LI 的 n(La)=2.0339、n(Ce)=2.1590、n(Pr)=2.1132
  三个轻稀土各不相同，且 LI/LII 在 La–Pr 之间存在**选择性交叉点**
- **机制（原文 DFT/ESP/Mulliken）**：Lᴵ 两端 O_amide 电荷分布「相对均匀」，
  Lᴵᴵ「不均匀」；Lᴵ 的 O_amide 平均 ESP 更高
  ⇒ **支链位置 ⇒ 两端酰胺氧电荷分布 ⇒ 轻稀土配位几何 ⇒ 选择性**
  ⇒ **★ 这与 H01 的「两端电荷分布」机制高度同型**

**★ 表述修正与一个明确的负面结果（PE-G14）**

**★ 原表述「配体结构决定镧系选择性曲线的交叉位置」过于笼统。**

用**像素级图像数据提取**（PyMuPDF 渲染 + 颜色分割 + 局部密集峰 + Table 1 反标定，
**自校验最大偏差 0.037 log 单位**）测得 Stamberga 2020 Figure 4d：

| 元素 | logSF(配体9/La) | logSF(配体10/La) |
|---|---|---|
| La | 0.000 | 0.000 |
| Ce | 0.376 | 0.282 |
| Pr | 0.753 | 0.718 |
| Nd | 1.223 | 0.965 |
| Sm | 2.835 | 1.682 |

- **配体 9 vs 10**：差值**全程为正 ⇒ 不交叉**
- **TODGA(1) vs 配体 9**（**非**异构体对）：反而在 **La–Ce 之间交叉**
- **本项目 LI vs LII**：在 **Ce–Pr 之间交叉**

⇒ **★ 交叉位置由「具体配体对」决定，而非由对称性决定**
⇒ **H16 原表述须修正为「特定配体对的交叉位置可被实验测定，但其位置不由对称性单一决定」**

**★ 局限**
- **只有 1 对配体**（LI/LII）⇒ 无法建立「取代基均衡度 ↔ 选择性」的曲线
- 交叉点在 **Ce–Pr 之间** ⇒ 命题的适用范围需写明（实为「Ce 以后」的选择性）
- 仅 **3 M HNO₃ + 40/60 辛醇-煤油** 一个介质，未在其他介质复现
- **★ 下一线索**：Kolesar 2024 的 6 个同分异构体组（C12H25 / C14H30 / **C16H34 三者一组** /
  C18H38 / C20H42 / C9H20），**但其 Table 1 只有 D、无 SF 与全镧系**
  ⇒ 需回各自原始文献（Ravi 22/24/28/31/33/34、Mossand 21/32、Tokheim 28）取数

"""


def main():
    txt = open(PATH, encoding="utf-8").read()
    i = txt.find("### H01")
    j = txt.find("### H02")
    if i < 0 or j < 0 or j <= i:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt[:i] + NEW + txt[j:]
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("H01 条目已重建")


if __name__ == "__main__":
    raise SystemExit(main())
