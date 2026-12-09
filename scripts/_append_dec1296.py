import io
import re

DECS = [
    ("DEC-1296",
     "【★★★★★★ ★★★ ★★ **TMDGA 2024 获取失败（Sci-Hub 也无）—— 这是一个必须记录的证据天花板例证**】 "
     "**★ 尝试路径**："
     "**① Unpaywall / OpenAlex：`is_oa=False, oa_status=closed`（ACS Inorganic Chemistry）；**"
     "**② Sci-Hub 两次尝试：两个镜像（sci-hub.ren、sci-hub.usualwant.com）都返回 "
     "Cloudflare Turnstile 人机验证页；**"
     "**③ `scihub_refresh_mirrors`：重测 24 个镜像，**只有 2 个可用，且仍是原来那两个** "
     "⇒ 重试仍失败。**"
     "**★★ ⇒ 判定：`10.1021/acs.inorgchem.4c03434`（TMDGA 2024）在本环境【不可获取】。** "
     "**原因：ACS 新刊（2024）+ 付费墙 + 镜像被 Turnstile 保护。**"
     "**★ 这与 Belfqueh 2024 的情况不同**：Belfqueh 至少拿到了元数据+摘要，"
     "**而 TMDGA 2024 连摘要都没拿到（只有 2.0 包内的二手描述）。**"
     "**★ ⇒ 包内 `FOUR_WEEK_WORKPLAN` 的 Week 2 项「TMDGA 1:1/1:2/1:3 speciation」"
     "**确认为【不可完成】**，不是「没做」。**",
     "（无产出文件；本条为不可获取记录）",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1297",
     "【★★★★★★ ★★★ ★★ **Week 3 ①：13 个来源的六维度协调 —— 结论是【没有任何来源与 Gergoric 同口径】**】 "
     "**★ 协调的六个维度**：相比（A/O）· pH · 离子强度 · 酸（种类+浓度）· 稀释剂 · 进料基准。"
     "**★ Gergoric 的基准**：TODGA / **3 M HNO₃** / 5 种稀释剂 / A/O=1:1 / "
     "未报告离子强度 / 4000 mg/L NdFeB 浸出液。"
     "**★★ 逐来源比对结果：12 个来源中【0 个】在「酸 + 稀释剂 + 相比」三个关键维度上同时同口径。**"
     "**· ORNL-DGA-2021 有 3 M HNO₃，但体系是**固相树脂**（无 A/O）；**"
     "**· Belfqueh2024 是 **1.6 M 乙酸**，不是硝酸；**"
     "**· Baldwin2018 是 **0.001 M HNO₃ + 0.5 M NaNO₃**（酸度差 3 个数量级）；**"
     "**· 其余是 HCl 或其他酸体系。**"
     "**★★★ ⇒ 对「recompute D only where valid」的回答：【没有一个来源满足可重算并合并的条件】。**"
     "**⇒ 只能在**无量纲量**上比较（SF、logD 的相对差、斜率）。**"
     "**★ 逐条判定重算有效性**："
     "**· SF 反推绝对 D —— ❌（SF 不能单独恢复绝对 D）；**"
     "**· E（萃取率）→ D —— ⚠ 有条件（需 E 定义精确、无沉淀/夹带/体积变化）；**"
     "**· 跨酸换算 —— ❌（无跨酸活度系数）；**"
     "**· 固相 → 液-液 —— ❌（相结构不同）；**"
     "**· 估计常数 → D —— ❌（模型输出不是数据）。**",
     "PLAN_U_2_0/week3/HARMONIZATION_REPORT.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1298",
     "【★★★★★★ ★★★ ★★ **Week 3 ②：M0–M3 的 source-held-out 比较【不可行】—— 理由不是数据少，"
     "而是模型结构决定的**】 "
     "**★ Week 3 要求「compare M0/M1/M2/M3 on source-held-out groups」。**"
     "**★★ 但我必须先判断可行性，结论是不可行，理由如下**："
     "**· M0–M3 【全部】都含有自由配体 `l` 的物料衡算 ⇒ 识别 `l` 需要【同一配体的浓度序列】；**"
     "**· 而只有 Gergoric 提供这种序列（1 个来源） ⇒ source-held-out 就成了"
     "「用 1 个来源训练、没有来源可测」；**"
     "**· 真正独立的「全序列 logD」来源只有 2 个（Liu2022、Flores2022），且两者条件不同"
     "（Liu 是 LI/LII + HCl 系；Flores 是 TODGA/DEHPDGA/DMDODGA + 3 M HCl/HNO₃）。**"
     "**★ ⇒ 这不是「数据不够多」，而是【模型类型与数据形态不匹配】**："
     "**浓度依赖模型需要浓度序列；而浓度序列只有 1 个来源有。**"
     "**★ 实际能做的两件事（并明确局限）**："
     "**A. Gergoric 内部 M0/M1 比较（单来源，非 held-out）：M0 RMSE 0.268 vs M1 0.252；**"
     "**B. 2 折来源留出（Liu vs Flores）：LOSO RMSE 0.1600–0.1794 —— "
     "但模型是【线性映射】，不是 M0–M3 的物理模型。**",
     "PLAN_U_2_0/week3/WEEK3_FALSIFICATION_REPORT.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1299",
     "【★★★★★★ ★★★ ★★ **Week 3 核心交付：Falsification report（8 条主张的否证状态）**】 "
     "**★ 八条主张的最终状态**："
     "**· P0 无平台（多状态叠加可解释）：**已被否证**（E2，ΔAICc = 46.7）；**"
     "**· P1 无平台（测量上限伪影）：**已被否证**（E2，ΔAICc = 50.4，且 G3 的误差分析显示高 D 端误差最小）；**"
     "**· 严格单调的两状态模型：未获支持但未否证（PENDING）—— UT03 的峰完全依赖 0.01 M，"
     "而该点差减法放大 37–44 倍；**"
     "**· 「n=3 只是有效协同指数」：**已被收紧**（E2 结构层面）—— LOC + EXAFS 两条独立证据；**"
     "**· 「平台来自外球水团簇」：有候选证据但未确证（E1–E2 关联性）；**"
     "**· CPFE（耦合自由配体通道）：**核心维度不可检验**（NOT_TESTED）—— 8 个候选全部排除；**"
     "**· 响应矩阵 rank ≤ 1：**不可检验**（NOT_TESTED）；**"
     "**· 镧系序列低维形状（UT02）：**弱支持**（SUPPORTED_WEAK, E1，LOSO RMSE 0.16–0.18）。**"
     "**★★ 统计：已被否证 2 / 被收紧 1 / 有候选未确证 1 / 未否决未支持 1 / 弱支持 1 / 不可检验 2。**",
     "PLAN_U_2_0/week3/WEEK3_FALSIFICATION_REPORT.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C771",
     "★★★ **TMDGA 2024 确认不可获取**：Unpaywall/OpenAlex `closed`（ACS Inorg Chem）；"
     "**Sci-Hub 两次尝试均被 Cloudflare Turnstile 挡**；`scihub_refresh_mirrors` 重测 24 镜像只有 2 可用且仍是原两个 ⇒ "
     "**判定不可获取，Week 2 的「TMDGA speciation」项确认不可完成（不是没做）**；"
     "**与 Belfqueh 不同：Belfqueh 至少拿到元数据+摘要，TMDGA 连摘要都没有**",
     "OBSERVED（获取失败）",
     "（无产出文件）; DEC-1296",
     "★★★ 证据天花板例证"),
    ("C772",
     "★★★ **Week 3 六维度协调：12 个来源中【0 个】与 Gergoric 在「酸+稀释剂+相比」三维度同时同口径** —— "
     "**ORNL 有 3M HNO₃ 但是固相树脂（无 A/O）、Belfqueh 是 1.6M 乙酸、Baldwin 是 0.001M HNO₃（差 3 个数量级）、"
     "其余是 HCl** ⇒ **「recompute D only where valid」的答案是【无一满足】** ⇒ "
     "**只能在无量纲量上比较（SF、logD 相对差、斜率）**；"
     "**重算有效性：SF反推D ❌ / E→D ⚠有条件 / 跨酸换算 ❌ / 固相→液液 ❌ / 估计常数→D ❌**",
     "DERIVED（协调判定）",
     "PLAN_U_2_0/week3/HARMONIZATION_REPORT.md; DEC-1297",
     "★★★ 零个同口径"),
    ("C773",
     "★★★ **M0–M3 的 source-held-out 比较【不可行】，理由是模型结构不是数据量** —— "
     "**M0–M3 全部含自由配体 l 的物料衡算 ⇒ 识别 l 需「同一配体浓度序列」⇒ 只有 Gergoric 有（1 个来源）** ⇒ "
     "**source-held-out 就成了「用 1 个来源训练、无来源可测」**；"
     "**真正独立全序列 logD 来源只有 2 个且条件不同** ⇒ "
     "**这是「模型类型与数据形态不匹配」，不是「数据不够多」**；"
     "**能做：A. Gergoric 内部 M0/M1（0.268 vs 0.252，单来源）；B. 2 折映射（LOSO 0.16–0.18，非物理模型）**",
     "DERIVED（可行性否证）",
     "PLAN_U_2_0/week3/WEEK3_FALSIFICATION_REPORT.md; DEC-1298",
     "★★★ 结构性不可行"),
    ("C774",
     "★★★ **Week 3 核心交付：Falsification report（8 条主张）** —— "
     "**已被否证 2**（P0 ΔAICc=46.7、P1 ΔAICc=50.4）、**被收紧 1**（n=3 由 LOC+EXAFS 双证据）、"
     "**有候选未确证 1**（外球水团簇）、**未否决未支持 1**（严格单调两状态，UT03 峰依赖 0.01M 而该点放大 37–44×）、"
     "**弱支持 1**（UT02 LOSO RMSE 0.16–0.18）、**不可检验 2**（CPFE 核心、rank≤1，8 个候选全部排除）",
     "DERIVED（否证报告）",
     "PLAN_U_2_0/week3/WEEK3_FALSIFICATION_REPORT.md; DEC-1299",
     "★★★ Week 3 交付")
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