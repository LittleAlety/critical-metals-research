# -*- coding: utf-8 -*-
"""按 C218 DOE 独立评审（REVISE）修 4 项必改。

CALIBER_CARD
1. 目的: reviewer 对 `outputs/c218/` 给 REVISE，4 项必改:
         ① 缩小声称（「给体硬度驱动稀土选择性」→「Nd/Dy 上 O→S 是否改变选择性」）
         ② 修正离子强度（DOE_PROPOSAL 内部自相矛盾: 第103行 0.010 M vs 第108行 0.1 M）
         ③ 补 H₂S 安全评估（Cyanex 301 含 P=S）
         ④ 明确 302 的角色（独立数据点 vs 探索性）
2. 输入: outputs/c218/{DOE_PROPOSAL.md, DECISION_SUMMARY.md, USER_APPROVAL.md, COST_SAFETY.md}
3. 输出: 原地精确替换
4. 单位: I 为 mol/L (M)。
5. 口径（离子强度已实测）:
   - 0.01 M HCl 单独, 加 NaOH 调 pH → I = **0.0100 M**（恒定）
   - 0.01 M HCl + **0.09 M NaCl**, 加 NaOH 调 pH → I = **0.1000 M**（恒定）
   ⇒ 第 108 行对；**第 103 行「I≈0.010 M」是加 NaCl 之前的旧算法，错**
6. 局限: 活度系数未校正（设计层面按浓度近似）。
7. 可复现: python scripts/c218_apply_review_fixes.py
"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "outputs", "c218")

FIXES = [
    # ② 修正离子强度（第 103 行旧算法）
    ("DOE_PROPOSAL.md",
     "**离子强度计算**：0.01 M HCl + 0.09 M NaCl，经 NaOH 调 pH 后，电中性约束保证 I ≈ **0.010 M**（恒定，不随 pH 变化）。原矩阵 `ionic_strength_M = 0.1` 无法通过此方案维持，实际为 **0.01 M**。",
     "**离子强度计算（已实测步进核算）**：\n"
     "| 体系 | pH 2 → 7.5 的 I |\n"
     "|---|---:|\n"
     "| 仅 0.01 M HCl + NaOH 调 pH | **0.0100 M**（恒定） |\n"
     "| **0.01 M HCl + 0.09 M NaCl + NaOH 调 pH** | **0.1000 M**（恒定） |\n\n"
     "本设计采用后者 ⇒ **`ionic_strength_M = 0.1`**，与矩阵一致。\n"
     "电中性约束 `[Na⁺]+[H⁺]=[Cl⁻]+[OH⁻]` 使 Na⁺ 与 Cl⁻ 各约 0.10 M，"
     "所以 I 在所有 pH 下恒为 0.10 M，**不需要缓冲剂**。\n\n"
     "> ⚠ 勘误（2026-12-01）：此处曾写「I ≈ 0.010 M」，那是**未加 NaCl 时**的值，"
     "漏算了 0.09 M NaCl。由 reviewer 在 C218 DOE 评审中指出。"),

    # ① 缩小声称
    ("DOE_PROPOSAL.md",
     "## §4.1 明确两个层级",
     "## §0.1 本实验**不能**支持的一般性结论（由 C218 独立评审要求补充）\n\n"
     "本实验**只能**回答：\n"
     "> **在 Nd/Dy 金属对、HCl 体系、C16 骨架、rot=6 的限定条件下，\n"
     "> 桥原子 O→S 替换是否改变选择性（signed logα）。**\n\n"
     "**不能**回答（不得在报告里说成后者）：\n\n"
     "| ❌ 不能声称 | 原因 |\n"
     "|---|---|\n"
     "| 「给体硬度驱动稀土选择性（一般规律）」 | 只测 Nd/Dy 一对金属 |\n"
     "| 「pKa 差异已被消除」 | 差分 pH 法只匹配**参照金属的 D**，"
     "三配体在各自匹配 pH 下的**质子化状态仍不同** |\n"
     "| 「单变量 O→S」在机理层面成立 | 272 以阳离子交换为主，301 的 S 给体可能形成不同络合物；"
     "机理差异与给体硬度**未被分离** |\n\n"
     "**准确的问题表述**：\n"
     "> 「在各自 pKa 以上相同 ΔpH 处，O→S 替换如何影响 Nd/Dy 选择性？」\n"
     "> （而非「给体硬度是否驱动选择性」——后者暗示 pKa 已被控制）\n\n"
     "## §4.1 明确两个层级"),

    # ④ 明确 302 的角色
    ("DOE_PROPOSAL.md",
     "## §4.1 明确两个层级",
     "## §0.2 Cyanex 302 的角色（由评审要求明确）\n\n"
     "| 项 | 定位 |\n"
     "|---|---|\n"
     "| **272 vs 301** | **主对比**（{O,O} vs {S,S}，差异最大，文献定性支持） |\n"
     "| **302** | **探索性数据点**，不参与主假设检验，**不声称显著性** |\n\n"
     "理由：302（{O,S}）在可及文献中几乎没有定量稀土数据 ⇒ 无可对照的先验值；\n"
     "它的行为本质上未知，因此只能作探索。若 302 出现非单调（如最强），"
     "**这是值得报告的发现，但不能作为「已证实的协同效应」**，只能写「需进一步验证」。\n\n"
     "## §4.1 明确两个层级"),

    # ③ H2S 安全
    ("COST_SAFETY.md",
     "# C218 成本与安全评估",
     "# C218 成本与安全评估\n\n"
     "> ⚠ **§0 优先阅读：Cyanex 301 的 H₂S 风险（由 C218 独立评审要求补充）**\n"
     ">\n"
     "> Cyanex 301 是二硫代次膦酸（`R₂P(=S)SH`），含 **P=S 与 S–H**。在**强酸**条件下，"
     "硫代磷化合物**有可能**释放硫化氢（H₂S）。\n"
     ">\n"
     "> **本提案的酸度范围是 pH 4–7.5（弱酸至近中性），非强酸条件**，风险显著低于"
     "浓酸消解场景。但必须：\n"
     "> 1. **所有操作在通风橱内进行**\n"
     "> 2. 配备 **H₂S 检测（检测管或电化学传感器）**，尤其在调节 pH 与相分离时\n"
     "> 3. 废液**单独收集**，不得与强酸废液混合存放\n"
     "> 4. 若闻到臭鸡蛋味立即撤离并通风\n"
     ">\n"
     "> **本评估为定性判断，未经实验测定实际 H₂S 释放量。** "
     "若机构 EHS 要求，应先做小试释放量测定。\n"
     ">\n"
     "> 另：`COST_SAFETY.md` 内所有价格均为 `UNKNOWN_NEEDS_QUOTE`，**未经询价，不得用于立项**。"),
]


def main():
    n_ok = 0
    for rel, old, new in FIXES:
        p = os.path.join(P, rel)
        if not os.path.exists(p):
            print(f"  [SKIP] {rel} 不存在")
            continue
        s = io.open(p, encoding="utf-8").read()
        if new[:60] in s and old not in s:
            print(f"  [DONE] {rel} 已含新内容")
            n_ok += 1
            continue
        if old not in s:
            print(f"  [MISS] {rel}: 未找到锚点 {old[:40]!r}")
            continue
        s = s.replace(old, new, 1)
        io.open(p, "w", encoding="utf-8").write(s)
        print(f"  [OK  ] {rel}")
        n_ok += 1
    print(f"\n修 {n_ok}/{len(FIXES)} 处")


if __name__ == "__main__":
    main()
