import io
import os

# ---------- 1) 创建记录目录与报告 ----------
OUT = 'PLAN_E/g134_literature_access'
os.makedirs(OUT, exist_ok=True)

DOC = """# 两篇候选文献的可达性判定（H02 / H01）

**生成**：本轮的检索记录（DEC-1150~1152）

## 一、逐篇判定

| 文献 | DOI | OA 状态 | 尝试的路径 | 结果 |
|---|---|---|---|---|
| **J. Rare Earths 2025, 43(4), 815–821**<br>「Extraction properties of diglycolamide for rare earth: Contribution of N-substituents」**13 个系列变化配体，含 branched N-取代基** | `10.1016/j.jre.2024.04.011` | **closed**<br>`any_repository_has_fulltext=False`<br>**S2 无摘要** | OpenAlex / Semantic Scholar / **scihub（两镜像）** | **不可得**（captcha / verification） |
| **RSC NJ 2023**<br>「Synthesis and evaluation of new modified diglycolamides with **different stereochemistry**」**syn/anti 非对映体 = 第四类同分异构体对** | `10.1039/d2nj05663a` | **hybrid / CC-BY**<br>3 个位置 | **RSC 主站 PDF**（403）<br>**Univ. Twente 仓库**（403）<br>**JuSER / Jülich**（248 字节 HTML，被拦） | **仍不可得** |

## 二、「文献可得」必须细分为三档

| 档 | 含义 | 本轮实例 |
|---|---|---|
| **(i)** | 存在且**已取到** | OSTI 1831687、Narita 2013、d1ra07020g、Gergoric 2017 |
| **(ii)** | 存在但**不可得** | **J. Rare Earths 2025、RSC NJ 2023** |
| **(iii)** | **不存在** | 本项目 ICP 方法的 LOD（从未记录） |

**⇒ 只有 (ii) 与 (iii) 都被排除，才能说某缺口「需要新实验」。**

## 三、对 H02 的意义

**H02 的正确表述不是「需化学合成」，而是三档并存**：
1. **已有的 3 组同分子式配体**（Mowafy，C36×3 / C20×2 / C28×2）—— **已分析**，
   PC03 结论：**三种支化形式的效应方向不一致** ⇒ 当时判 NOT_IDENTIFIABLE；
2. **Stamberga 的 4/5/6（β→δ→ε）** —— **已分析**，但**位置与链长不可分离**；
3. **干净的「同碳数 × ≥3 个支化位置」系列** —— **可能在 J. Rare Earths 2025，但不可得**。

## 四、对 H01 的意义

**RSC NJ 2023 若可得，将提供「第四类同分异构体对（立体异构）」** ——
这会把本项目的「同分异构体」范畴从
**位置异构 / 支化位置异构** 扩展到 **立体异构（diastereomer）**
⇒ 对 H01「均衡的实现方式」是一类全新的对照。**但本轮不可得。**

## 五、一条纠正（DEC-1151）

上轮 **DEC-1147** 把「**La/Ce/Pr = 1:2、其余 11 个 = 1:3**」当作本轮新发现，
**而 DEC-877（PC05，2026-12-03）早已逐字登记该结论**。
**本轮的真实贡献是「为已登记结论补上原文逐字出处」，不是新事实。**
"""

with open(os.path.join(OUT, 'LITERATURE_ACCESS.md'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(DOC)
print('已写 %s/LITERATURE_ACCESS.md' % OUT)

# ---------- 2) 修正 H08 ⑦ 的表述（补上 DEC-877 的先例）----------
P2 = 'scripts/pe_g47_terminal_table.py'
s = io.open(P2, encoding='utf-8').read()
OLD = '"⑦ **★★★ 逐元素的 n 改变（PE-G132，DEC-1147）**：d1ra07020g 明述"'
NEW = ('"⑦ **★★★ 逐元素的 n 改变（原文出处：PE-G132；本项目的先例：DEC-877 / PC05）**：'
       'd1ra07020g 明述"')
if OLD in s:
    s = s.replace(OLD, NEW, 1)
    # 在限定语后补一句先例说明
    OLD2 = '"（限定：只对 Lᴵᴵ 明说；Lᴵ 侧为引自 ref 16 的转引）"'
    NEW2 = ('"（限定：只对 Lᴵᴵ 明说；Lᴵ 侧为引自 ref 16 的转引）"'
            '"——**★ 该结论本项目已在 DEC-877（PC05）登记过；本轮贡献是补上原文逐字出处，'
            '不是新事实（DEC-1151）**"')
    if OLD2 in s:
        s = s.replace(OLD2, NEW2, 1)
    io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
    print('H08 ⑦ 已补上 DEC-877 先例')
else:
    print('H08 ⑦ 锚点未找到')