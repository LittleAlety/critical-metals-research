#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_upd_ps1023.py — 把 PE-G28 的修正写入 PROJECT_STATE.md
============================================================
CALIBER_CARD
  C  Context      : Ravi 2016 四配体组的重新判读与跨体系一致，需写入状态摘要。
  A  Assumption   : 锚点文本唯一可定位。
  L  Limitation   : 纯文本插入。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 就地修改
  E  Expectation  : 插入成功
  R  Reproduce    : python scripts/_upd_ps1023.py
"""
import sys

PATH = "PROJECT_STATE.md"

ANCHORS = [
    ">   **★ 顺带重建了汇总报告的 H01 条目**（清除重复段落与已被撤销的旧表述）。",
]

NEW = """>   **★ 顺带重建了汇总报告的 H01 条目**（清除重复段落与已被撤销的旧表述）。
>   **㊳ ★★★ PE-G28：★ 修正 DEC-1022 —— Ravi 2016 的 4 配体组**确实可以**检验 H01（DEC-1023/1024）**。
>   **★ 重审方法**：把 4 个 N-取代基看作**多重集 M**，「分配」= M 分成两臂的方式
>   （由命名隐含）。**结果**：TODGA M={辛×4} ⇒ 两臂完全等价；TEHDGA M={EH×4} ⇒ 等价；
>   D²DHDGA M={癸×2,己×2} ⇒ 两臂碳数差 **4**；
>   **DEHDODGA M={EH×2,辛×2} ⇒ 两臂碳数差 0 但种类不同（关键点！）**
>   ⇒ **四个是「同一 M 的四种划分」⇒ 差异在组成上确实是分配差异**
>   ⇒ **DEC-1022「变的是身份不是分配」不准确，已修正**。
>   **★ 该组提供两个可分离维度**：
>   **① 「两臂是否等价」**（TODGA/TEHDGA ≡ 等价 vs D²DHDGA/DEHDODGA ≡ 不等价）；
>   **② 「等价的两臂用哪种基团」**（TODGA 全正辛 vs TEHDGA 全 2-EH）。
>   **★ 二维解读**：**「等价」端 TODGA ≫ TEHDGA ⇒ 位阻主导**；
>   **「不等价」端 D²DHDGA > DEHDODGA ⇒ 两臂碳数差越大 D 越低**。
>   **★★ 跨体系方向一致（DEC-1024）**：Ravi 2016（Am/D/HCl/正十二烷）的
>   「不均衡 ⇒ D 越低」与本项目（Ln/SF/HNO₃/辛醇-煤油）的
>   「不均衡 ⇒ SF_Lu/La 越低（9.4736×）」**方向一致**，
>   且**两组来自不同课题组、不同金属、不同介质、不同稀释剂、不同指标**
>   ⇒ **真正的独立复现 ⇒ H01 的证据基础实质加强**。
>   **★ 仍不足以升 SUPPORTED**：①体系 A 只有 D 排序、无 SF/全镧系；
>   ②体系 B 只有一对配体；③两体系的「不均衡度」度量不同，不可合并成一条曲线；
>   ④介质未复现。"""

if __name__ == "__main__":
    txt = open(PATH, encoding="utf-8").read()
    hit = None
    for a in ANCHORS:
        if a in txt:
            hit = a
            break
    if hit is None:
        print("[失败] 锚点未找到", file=sys.stderr)
        sys.exit(1)
    txt = txt.replace(hit, NEW, 1)
    for old, new in (("已到 **DEC-1022**", "已到 **DEC-1024**"),
                     ("2026-12-04 10:50 更新", "2026-12-04 11:15 更新")):
        if old in txt:
            txt = txt.replace(old, new, 1)
    open(PATH, "w", encoding="utf-8", newline="\n").write(txt)
    print("PROJECT_STATE 已更新")
