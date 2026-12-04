import io
import re

DECS = [
    ("DEC-1275",
     "【★★★★★★ ★★★ ★★ **G4 的「曲线形状」部分达成：5 条全序列曲线的有效秩 = 2，"
     "第 1 主成分解释 97% 方差** —— 且本轮发现了【第 5 条曲线】】 "
     "**★ 本轮新发现的数据**：**`PLAN_E/g99_osti_dga/fig2_logD.csv` 其实含【3 个配体】"
     "（TODGA / DEHPDGA / DMDODGA），各覆盖 14 金属**；"
     "**加上 Liu2022 的 LI / LII ⇒ 共 **5 条全序列曲线**（此前 UT02 只用 4 条）。**"
     "**★ SVD 结果（两种标准化都做，结论一致）**："
     "**· 仅去均值：奇异值 7.2467 / 0.8898 / 0.4842 / 0.3148 / 0.2346；"
     "第 1 主成分 **97.80%%**、第 2 **1.47%%** ⇒ **有效秩（>1%% 方差）= 2 / 5**；**"
     "**· 标准化后：7.9420 / 1.1513 / 0.6511 / 0.3227 / 0.2652；"
     "第 1 主成分 **97.04%%**、第 2 **2.04%%** ⇒ **有效秩 = 2 / 5**。**"
     "**★★ ⇒ 两种标准化给出一致的有效秩 2 ⇒ 这不是标准化 artifact。**"
     "**★ 且这与 UT02 的 LOSO（RMSE 0.16–0.18）【方向一致】**："
     "**一个共同模式（PC1，97%%）+ 一个次要模式（PC2，1.5–2%%）就能解释几乎全部方差。**",
     "PLAN_U/december_sprint/outputs/G4/CURVE_SHAPE_AND_RANK.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1276",
     "【★★★★★★ ★★★ ★★ **第 2 主成分的物理含义：一个「中稀土峰」模式（Gd 最高、Ce/Yb 最低）** "
     "—— 但它【不是】简单的四分组效应】 "
     "**★ PC2 的金属模式（按原子序数）**："
     "**La −0.083 / Ce −0.273 / Pr −0.169 / Nd +0.009 / **Sm +0.465** / "
     "Gd **+0.597** / Tb +0.229 / Dy +0.218 / Ho −0.213 / Er −0.244 / Tm −0.166 / "
     "Yb −0.273 / Lu −0.098**"
     "⇒ **峰在 Gd（+0.60）与 Sm（+0.47），谷在 Ce 与 Yb（各 −0.27）。**"
     "**★★ 我第一版猜测这是「镧系四分组效应」—— 但用一个简单检验否证了自己**："
     "**用「原子序数的二次型」拟合 PC2，`R² = 0.4029`** "
     "⇒ **不符合简单抛物形** ⇒ **不是单一二次趋势**。"
     "**★ 而 PC2 与「Liu LI − LII 差异」的相关性 `r = +0.295`** "
     "⇒ **PC2 也不是「LI/LII 结构差异」的代表。**"
     "**★★ ⇒ 正确表述**：**「PC2 是一个【中稀土（Sm–Gd）富集】的模式，"
     "其形状既不是简单二次型（R²=0.40），也不对应 LI/LII 结构差异（r=0.30）⇒ "
     "它的物理来源【未确定】。」** "
     "**★ 这与 UT04 的结论一致：我们知道「有多维结构」，但不知道「为什么」。**",
     "PLAN_U/december_sprint/outputs/G4/CURVE_SHAPE_AND_RANK.md",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1277",
     "【★★★★★★ ★★★ ★★ **G4 的「响应矩阵有效秩」部分【不达成】，且必须拒绝一种诱人的错误做法**】 "
     "**★★ UT07 的原始命题**：「单一共享自由配体通道下局部金属响应矩阵 rank ≤ 1；"
     "多共享变量时秩受有效维数约束。」"
     "**★ 我现在手上有一个「5 曲线 × 14 金属」的矩阵，其有效秩是 2。"
     "「2」这个数字很诱人 —— 它看起来既能说「>1 所以 CPFE 需要多通道」，"
     "又能说「=2 所以只有 2 个自由度」。**"
     "**★★ 但用这个矩阵判 UT07 是【跨口径拼接】（DEC-921），三个理由**："
     "**① 响应矩阵的定义是 `J_ij = ∂logD_i/∂logM_j`（对【金属进料】的导数）；"
     "而这里是 `logD(金属, 配体)` ⇒ 两者的秩可能完全不同。**"
     "**② 镧系元素的 logD 序列本来就高度相似（同一化学族）⇒ 第 1 主成分必然大，"
     "这与「耦合通道数」无关。**"
     "**③ 3 个 Flores 配体共享同一批实验 ⇒ 不是 3 条独立曲线；独立来源只有 2 个。**"
     "**★★ ⇒ UT07 维持 `NOT_TESTED`**，且 **G4 的「响应矩阵有效秩」子项【不达成】**。"
     "**★ 这与 U036 的备案一致：需要「只改一个金属进料」的实验。**"
     "**★ ⇒ 正确的做法是【明确记录这个诱人的错误】，而不是悄悄用它。**",
     "PLAN_U/december_sprint/outputs/G4/CURVE_SHAPE_AND_RANK.md",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C750",
     "★★★ **G4 曲线形状达成：5 条全序列曲线有效秩 = 2**（本轮新发现 fig2_logD.csv 含 3 个配体 ⇒ "
     "Liu-LI/LII + Flores-TODGA/DEHPDGA/DMDODGA = 5 条）；"
     "**两种标准化一致：仅去均值 PC1 97.80%/PC2 1.47%、标准化 PC1 97.04%/PC2 2.04% ⇒ 有效秩 2/5** ⇒ "
     "**不是标准化 artifact，且与 UT02 的 LOSO（RMSE 0.16–0.18）方向一致**",
     "OBSERVED（SVD 双标准化）",
     "PLAN_U/december_sprint/outputs/G4/CURVE_SHAPE_AND_RANK.md; DEC-1275",
     "★★★ 有效秩=2"),
    ("C751",
     "★★★ **PC2 是「中稀土峰」模式，但既非四分组效应也非 LI/LII 差异** —— "
     "**PC2 模式：Gd +0.597 最高、Sm +0.465 次之、Ce/Yb 各 −0.273 最低**；"
     "**我第一版猜「四分组效应」并用二次型拟合否证自己：R²=0.4029 ⇒ 非抛物形**；"
     "**PC2 与「Liu LI−LII 差异」相关 r=+0.295 ⇒ 也不代表结构差异** ⇒ "
     "**正确表述：PC2 是「中稀土（Sm–Gd）富集」模式，物理来源未确定** ⇒ **与 UT04 一致：知道有多维结构、不知道为何**",
     "DERIVED（自我否证）",
     "PLAN_U/december_sprint/outputs/G4/CURVE_SHAPE_AND_RANK.md; DEC-1276",
     "★★★ 猜测被自己否证"),
    ("C752",
     "★★★ **G4「响应矩阵有效秩」不达成，且必须拒绝诱人的错误做法** —— "
     "**我手上有 5×14 矩阵、有效秩=2，这个数很诱人（能说 >1 需要多通道、=2 只有 2 自由度）**；"
     "**但用它判 UT07 是跨口径拼接：①响应矩阵是 ∂logD/∂logM（对进料导数），而这是 logD(金属,配体) "
     "②镧系同族曲线本就相似、PC1 必然大，与耦合通道数无关 ③3 个 Flores 配体共享同批实验、独立来源只有 2** ⇒ "
     "**UT07 维持 NOT_TESTED、该子项不达成** ⇒ **正确做法是明确记录这个诱人的错误，而非悄悄用它**",
     "DERIVED（拒绝跨口径）",
     "PLAN_U/december_sprint/outputs/G4/CURVE_SHAPE_AND_RANK.md; DEC-1277",
     "★★★ 拒绝诱人错误")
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