#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps959.py — 把 PE-G02 第三批（LOC/CAC）写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : PE-G02 第三批取得 16 行 LOC/CAC 并做了 H04 交叉检验，
                    需写入状态摘要；同时记录 DEC-961 的方法学教训。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps959.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ 证据等级**：聚集峰位为读图估值（L1，±0.5 nm），非原文表格数（L2）。",
]

NEW = """>   **★ 证据等级**：聚集峰位为读图估值（L1，±0.5 nm），非原文表格数（L2）。
>   **⑱ ★ PE-G02 第三批：16 行 LOC/CAC 定量表（DEC-959~961）**。Swami 2020 **Table 2**
>   （印刷 p.12，原文印刷表格逐格读取 ⇒ **L2**）：**LOC（有机相硝酸上限）/ CAC（水相临界浓度）/
>   三相起始 [HNO₃]**，覆盖 **4 稀释剂 × 4 配体 = 16 行**（含 4 处有据的「16 M 无三相」）。
>   **三条规律**：①稀释剂链长↑ ⇒ LOC/CAC **单调下降**（TODGA 2.38×/2.52×）；
>   ②配体链长↑ ⇒ LOC/CAC **单调上升**（n-C16 下 CAC 1.2→3.1→12.7 = **10.58×**）；
>   ③**★ 非单调**：TDDGA 在 n-C8/C10/C12 均「16 M 无三相」，却在 n-C16 中 CAC=12.7 M。
>   **★ 四个假说的判定影响**：**H17** 从「无任何定量溶解度数据」升级为「有指标与参照表」
>   （仍 NOT_IDENTIFIABLE，因是硝酸萃取 + 对称 DGA + 无 LI/LII）；
>   **H14** 缺口被精确定位为「缺的是**镧系**三相数据，而非任何三相数据」；
>   **H12** 得到硝酸体系的非单调对应现象（仅机制类比）；
>   **H04** 两条链长序列方向相反但都单调（LOC/CAC 升、SF 降）⇒ 均无「最优区间」迹象，
>   缺口精确化为「**只测 4 个链长点、只测 Nd/Dy 一个金属对**」。
>   **★ 方法学（DEC-961）**：Python 推导式中误用外层残留变量名会**静默**产生错误输出
>   ⇒ 循环内派生数据必须用独立变量名，且**必须抽查输出序列**（脚本不报错 ≠ 结果正确）。"""


def main():
    txt = open(PATH, encoding="utf-8").read()
    hit = None
    for a in ANCHORS:
        if a in txt:
            hit = a
            break
    if hit is None:
        print("[失败] 锚点未找到", file=sys.stderr)
        return 1
    txt = txt.replace(hit, NEW, 1)
    for old, new in (("已到 **DEC-955**", "已到 **DEC-961**"),
                     ("2026-12-04 03:15 更新", "2026-12-04 03:45 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
