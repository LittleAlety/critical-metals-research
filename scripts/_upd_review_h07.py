#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_review_h07.py — 同步汇总报告的 H07 条目（matched full curves 的否定结果）
============================================================
CALIBER_CARD
  C  Context      : H07 获得一对配对的完整酸度曲线，判定须重新表述。
  A  Assumption   : 锚点唯一。
  L  Limitation   : 纯文本替换。
  I  Input        : outputs/H01_H17_CONSOLIDATED_REVIEW.md
  B  Bounds       : 就地修改
  E  Expectation  : H07 同步
  R  Reproduce    : python scripts/_upd_review_h07.py
"""
import sys

PATH = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"

OLD = """**★ 本介质直接实测（2026-12-04 PE-G19，Liu 2022 印刷 p.792）**"""

NEW = """**★★ 2026-12-04 PE-G21：取得一对配对的完整酸度曲线，判定须重新表述**

H07 的 `new_data_required` 是「**matched full curves with uncertainties**」。
本轮定位到**同批次、同条件**的一对完整酸度曲线：

| 配体 | 图 | 原文判据 |
|---|---|---|
| **Lᴵ**(=DMDODGA) | **Liu 2020 Fig. 2** | 「**D_Ln increases firstly, then gradually declines** with increasing nitric acid concentration」，高酸度下**饱和**；上升源于**质量作用定律 + NO₃⁻ 盐析** |
| **Lᴵᴵ** | **Liu 2022 Fig. 3** | 「**increases and then slightly decreases**……**maximum at about 3.0 M or 4.0 M HNO₃**」；机理为**盐析 + H⁺ 竞争** |

**⇒ 曲线形状相同、机理相同、平台位置相同（3–4 M）**
**⇒ 在这一对配体上，平台位置不随结构差异而移动 —— H07 的原始命题得到否定结果。**

**★ 必须同时写清的限定**
1. 只是**一对**配体 ⇒ **不能排除「更大结构跨度上平台会移动」**
2. **平台位置相同 ≠ 平台高度相同**（峰值 D_Ln 的相对大小需另比）
3. 两图的酸度扫描点集不完全一致（Liu2020 含 5 M，Liu2022 无）⇒ 严格说非完全 matched 点集

**★ 图像级提取的方法学教训（八次迭代）**
- 位图边框检测会把**图内的标注矩形/图例框/插图边框**误认为坐标轴
- **JPEG 压缩会彻底改变颜色**（黄色标记实测 RGB(213,216,189) 灰白）⇒ 颜色判别不可用
- 曲线与标记**连通** ⇒ 连通域法失效
- 模板匹配在密集区**远距离错配**（La 被配到 y=428 而非 513）
- **★ 最终有效方案**：「**刻度定位 + 印刷表格值锚定**」
  （x：刻度短线 ⇒ STEP=124.00 px/M，0 M@92.5 ≡ 左轴 91，自洽差 1.5 px；
  y：六个十倍程标签 ⇒ 对数拟合残差 0.0178；3 M 锚点 13/14 命中，回归残差 **0.0287 log**）

**★ 本介质直接实测（2026-12-04 PE-G19，Liu 2022 印刷 p.792）**"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    if OLD not in txt:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(OLD, NEW, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("H07 条目已更新")
