import io
import re

DECS = [
    ("DEC-1258",
     "【★★★★★★ ★★★ ★★ **包的全部 10 个工作包现已完成（10/10）** —— "
     "而此前只做了 6 个】 "
     "**★ 本轮补完的 4 个**："
     "**U036（UT07 响应维数）：DONE（备案为未验证）；**"
     "**U037（机制可辨识性）：DONE（6 类机制矩阵）；**"
     "**U038（冻结外部预测）：DONE（预注册 + 不可行声明）；**"
     "**U039（CPFE v1.0 候选）：DONE（UT01–UT07 证据矩阵 + 独立复算 12/12）。**"
     "**★ 交付清单已生成**：`outputs/U039/DELIVERABLES_CHECKLIST.md`，"
     "逐项对应 `04_WORK_PACKAGES.md`。"
     "**★★ 其中 3 个包产出的是【备案/不可行声明】而非正向结果，且三者在验收上都合规**："
     "**· U036：验收原文允许「无数据则备案为未验证」；**"
     "**· U037：验收要求「拟合增益本身不能证明机制」，本项目【没有】把拟合改善当成机制证明；**"
     "**· U038：00_MASTER_PLAN §6 明写「因数据不足无法裁决也是有效研究结果」。**",
     "PLAN_U/december_sprint/outputs/U039/DELIVERABLES_CHECKLIST.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1259",
     "【★★★★★★ ★★★ **U036 的判决我下错了一次，已修正 —— 缺口从「没有设计」降为「有设计、缺实测」】** "
     "**★ 我的第一次判决**：「本项目不存在金属进料扰动实验」—— **这是错的。**"
     "**★ 事实（三层，不能混）**："
     "**① 【实验设计存在】**：`outputs/c218/EXPERIMENT_MATRIX.csv` 有 **360 行**，"
     "**`mode` = single 216 / mixed 144**，"
     "**`total_metal_load_mM` 有【5 与 15 两个水平】** ⇒ "
     "**这正是 UT07 需要的「同条件、不同金属负载」设计。**"
     "**② 【实测数据缺失】**：该表**没有 D/SF/分布比列**，`pH_eq` 为空 ⇒ **无 D 则不能估 J。**"
     "**③ 【是否执行未知】**：从仓库无法判断这些实验是否做过。"
     "**★★ ⇒ 修正后的结论**：**UT07 仍为 `NOT_TESTED`，但缺口性质从"
     "「需要新设计实验」降级为「需要执行已有设计」。**"
     "**★ 这个区别很重要**：前者成本高（要重新设计），后者成本低（照着已有矩阵做）。"
     "**★★ ⇒ 教训**：**「没有数据」这个判断必须分层为「没有设计 / 有设计无数据 / 有数据未整合」** —— "
     "**三者的后续动作完全不同。我第一版把「无实测」草率等同于「无设计」，"
     "差点把一个低成本缺口说成高成本缺口。**",
     "PLAN_U/december_sprint/outputs/U036/U036_UNVERIFIED_FILING.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1260",
     "【★★★★★★ ★★★ **U038 的可行性被量化否证：仅 3 个全曲线来源，留一后剩 1–2 个 ⇒ 外部预测数学上不可行**】 "
     "**★ 判据**：「按完整来源留出」要求训练集与测试集都是独立来源。"
     "**★ 实测「含全镧系曲线」的来源只有 3 个**："
     "**Liu2022（LI+LII 同组同源算 1 个）、Flores2022、Gergoric2017。**"
     "（Stamberga2020 只有 4 金属；Kajan2021 只有 Eu/Am 斜率；Narita2013 配体单一浓度。）"
     "**★★ ⇒ 留一来源后训练集只剩 2 个；若把 Liu 的 LI/LII 视为同源则只剩 1 个。**"
     "**★ 三个致命后果**："
     "**① 训练集 1–2 个来源 ⇒ 无法区分「来源效应」与「模型误差」；**"
     "**② 无验证集 ⇒ 无法做超参数选择（n=2 还是 3 无法决定）；**"
     "**③ 无法计算「来源级增益」这一核心指标。**"
     "**★★ ⇒ 正确产出是【预注册 + 不可行声明】，而不是硬做一个假的外部验证。**"
     "**已写好 `lockbox_manifest_DECLARED_NOT_EXECUTED.md`：包含完整的冻结项"
     "（模型/特征/预处理/超参数/指标/成功门槛/缺失处理）与解除条件（≥4 个独立全序列来源）。**",
     "PLAN_U/december_sprint/outputs/U038/lockbox_manifest_DECLARED_NOT_EXECUTED.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1261",
     "【★★★★★★ ★★ **U037 的结论守住了一条红线：我们辨识了现象，没有辨识机制**】 "
     "**★ 六类机制的辨识状态**："
     "**M1 多状态配位：部分支持（E1，n=2.17–3.08 随稀释剂变化，但无直接配位数测量）；**"
     "**M2 位阻饱和：未检验；M3 聚集体/第三相：未检验（无数据）；**"
     "**M4 水相活度/酸竞争：部分支持（Narita 2013 有酸序列，但配体固定）；**"
     "**M5 差减法/检测限伪影：已部分排除（E1→E2，饱和点 D 跨 26.7 倍）；**"
     "**M6 外球溶剂化/稀释剂效应：支持（E1→E2，n 跨度 0.92 vs Kajan 0.96）。**"
     "**★★ 验收红线的执行情况（「拟合增益本身不能证明机制」）—— 本项目曾三次踩坑并纠正**："
     "**① 多状态 vs 单状态：3 状态 RMSE 低 62.7% ⇒ 但那是病态导致额外自由度吸收噪声，不能作多物种证据；**"
     "**② Langmuir n=3 更优（AICc 领先 46.7）⇒ 只证明「有平台」，不证明「为何有平台」；**"
     "**③ n 与 Kajan 一致（0.92 vs 0.96）⇒ 概念不同（斜率 vs 全曲线指数），只到 E1→E2。**"
     "**★ ⇒ U037 结论：本项目能辨识【现象层面】（有平台、n 随稀释剂变），"
     "【不能】辨识具体机制（M2/M3/M4 无法区分）。这正好符合验收要求。**",
     "PLAN_U/december_sprint/outputs/U037/U037_REPORT.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C733",
     "★★★ **包的全部 10 个工作包已完成（10/10）**：本轮补完 U036（备案）/U037（机制矩阵）/U038（预注册+不可行声明）/U039（证据矩阵+复算 12/12）；"
     "**交付清单 `outputs/U039/DELIVERABLES_CHECKLIST.md` 逐项对应任务书**；"
     "**其中 3 个包产出备案/不可行声明而非正向结果，但三者在验收上都合规**"
     "（U036 允许「无数据则备案」、U037 要求「拟合增益不能证明机制」而我们没那样做、"
     "U038 依据 00_MASTER_PLAN §6「因数据不足无法裁决也是有效结果」）",
     "DERIVED（交付完成）",
     "PLAN_U/december_sprint/outputs/U039/DELIVERABLES_CHECKLIST.md; DEC-1258",
     "★★★ 10/10 完成"),
    ("C734",
     "★★★ **U036 判决修正：「没有数据」必须分三层** —— 我第一版说「本项目不存在金属进料扰动实验」是错的；"
     "**①设计存在**：`EXPERIMENT_MATRIX.csv` 360 行（single 216/mixed 144，总负载 5 与 15 mM 两水平）；"
     "**②实测缺失**：无 D/SF 列、pH_eq 为空；**③是否执行未知** ⇒ "
     "**UT07 仍 NOT_TESTED 但缺口从「需要新设计」降级为「需要执行已有设计」** ⇒ "
     "**教训：「没有数据」须分层为「没有设计 / 有设计无数据 / 有数据未整合」，三者后续动作完全不同**",
     "DERIVED（判决修正）",
     "PLAN_U/december_sprint/outputs/U036/U036_UNVERIFIED_FILING.md; DEC-1259",
     "★★★ 分层判断"),
    ("C735",
     "★★★ **U038 可行性被量化否证**：含全镧系曲线的独立来源仅 **3 个**（Liu2022 LI+LII 算 1、Flores2022、Gergoric2017）"
     "⇒ **留一后训练集仅 1–2 个** ⇒ ①无法区分来源效应与模型误差 ②无验证集无法选超参数 ③无法算来源级增益 ⇒ "
     "**正确产出是预注册+不可行声明**（已写 `lockbox_manifest_DECLARED_NOT_EXECUTED.md`，"
     "含完整冻结项与解除条件：≥4 个独立全序列来源）",
     "DERIVED（可行性判定）",
     "PLAN_U/december_sprint/outputs/U038/lockbox_manifest_DECLARED_NOT_EXECUTED.md; DEC-1260",
     "★★★ 数学不可行"),
    ("C736",
     "★★ **U037 守住红线：辨识了现象、没辨识机制** —— 六类机制状态：M1 部分支持(E1)/M2 未检验/M3 未检验(无数据)/"
     "M4 部分支持/M5 已部分排除(E1→E2)/M6 支持(E1→E2)；"
     "**验收红线「拟合增益不能证明机制」的三次执行**：①3状态RMSE低62.7%但那病态吸收噪声 ②Langmuir n=3 AICc 领先46.7 只证明有平台不证明为何有平台 "
     "③n 与 Kajan 一致但概念不同只到 E1→E2 ⇒ **结论：能辨识现象层，不能辨识具体机制（M2/M3/M4 无法区分）**",
     "DERIVED（机制矩阵）",
     "PLAN_U/december_sprint/outputs/U037/U037_REPORT.md; DEC-1261",
     "★★ 不越界")
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    add2 = ""
    for r in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % r
    t2 = t2.rstrip("\n") + "\n" + add2
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d+)", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())