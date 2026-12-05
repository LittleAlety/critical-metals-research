#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g217_week4_regrade_ut.py — Week 4 核心：综合 Week 1–3 新证据，重新评定 UT01–UT07
=====================================================================================
CALIBER_CARD
  C  Context      : **Week 4 任务：「re-grade UT01–UT07」。**
                    **★ 与 PLAN U 1.0 的评定相比，2.0 新增了四类证据**：
                    **① LOC 数据（Baldwin）：1:3 计量、理论饱和 0.083 M、LOC 与 D 趋平同点；**
                    **② EXAFS（ORNL SI）：CN(6,3,6,6) ⇒ 3 个三齿 DGA，4 个条件一致；**
                    **③ 水共萃取 + DFT 外球距离（Baldwin）：与 D 趋势相关；**
                    **④ Thakur Table 1 的酸竞争（20 点）：M4 的半定量约束；**
                    **⑤ UT07 的全候选排除（8 个来源，含 Thakur 全文核对）。**
                    **★★ 但【必须严格判断】：这些新证据改变了哪些 UT 的判定？**
                    **最容易犯的错是「有了新证据就升级判定」。本脚本逐条判断【是否真的改变】。**
  A  Assumption   : ①**升级判据（沿用 1.0 的纪律）**：
                      **E1→E2 需要「对某个具体竞争模型的结构性否定」；**
                      **没有否定任何模型 ⇒ 不能升 E2；**
                    ②**UT 的原始命题文本不变**（不因为新证据而重写命题）；
                    ③**凡新证据只支持「机制候选」而不排除竞争 ⇒ 判定【不变】，只更新「依据」。**
  L  Limitation   : ①新证据多为「单一体系」（Baldwin 0.25 M TODGA、ORNL 树脂）；
                    ②仍无 UT07 所需数据。
  I  Input        : 1.0 的 U039 矩阵 + Week 1–3 的全部新证据
  B  Bounds       : 只读；输出 regrade 矩阵
  R  Reproduce    : python scripts/pe_g217_week4_regrade_ut.py
"""
import csv
import io
import os

OUT = 'PLAN_U_2_0/week4'

REGRADE = [
    dict(ut='UT01', claim='金属特异性与条件效应可分离',
         old='NOT_TESTED', old_lv='—',
         new='**NOT_TESTED**', new_lv='—',
         changed='**不变**',
         why='**仍无「同一配体、多金属、多条件」的完整响应矩阵。'
             'Baldwin 的 LOC 随金属变化提供了「金属效应」的独立信息，但**没有条件（酸/稀释剂）维度的对照**。**'
             '**⇒ 2.0 没有改变这一条。**',
         need='需要 3 维矩阵：金属 × 条件 × 响应'),
    dict(ut='UT02', claim='镧系选择性存在可迁移的低维曲线形状',
         old='SUPPORTED_WEAK (E1，1.0 的 DEC-1270)', old_lv='E1',
         new='**SUPPORTED_WEAK (E1)**', new_lv='E1',
         changed='**不变**',
         why='**1.0 已有 LOSO（RMSE 0.1600–0.1794，比常数基线好 87%）。'
             '2.0 没有新增独立的同口径全序列来源**（Salehi 只有 5 个轻稀土；Turgeon 是同源估计参数）。**'
             '**⇒ 判定不变，仍不能升 E2**（n=2 无法排除「恰好相似」）。**',
         need='需要 ≥3 个不同配体族的独立全序列来源'),
    dict(ut='UT03', claim='非单调峰否定受限两状态模型',
         old='PENDING (E1)', old_lv='E1',
         new='**PENDING (E1)**', new_lv='E1',
         changed='**不变，但理由更硬**',
         why='**1.0 的理由是「峰依赖 0.01 M，而该段标签不可靠」。'
             '2.0 的 G3 给出了【定量根因】：差减法放大因子 A(D) 在 0.01 M 附近达 **37–44 倍**。'
             '**⇒ 峰所依赖的那一点，其真实不确定度远大于原文报告的 ±（1σ, n=3）。**'
             '**但这仍是「不能确认也不能排除」⇒ PENDING。**',
         need='需要在 0.01–0.05 M 加密重测（或换用更高灵敏度方法）'),
    dict(ut='UT04', claim='平台来自金属-配体-环境的耦合机制',
         old='PARTIAL (E2)', old_lv='E2',
         new='**PARTIAL (E2)**', new_lv='E2',
         changed='**不变，但机制候选从「未知」变为「两个具体候选」**',
         why='**★ 这是 2.0 最大的进展，但【不是判定升级】**：'
             '**新增两个候选机制，且两者【不能被分离】**：'
             '**① 1:3 配位饱和**：LOC（液-液，理论饱和 0.083 = 0.25/3）+ '
             'EXAFS（固相，CN = 6 Oa + 3 Oe，4 条件一致）**两条独立证据**；'
             '**② 外球硝酸根-水团簇**：水共萃取跟随 D 趋势 + DFT 外球距离 La→Gd 增大后恒定。'
             '**★★ 为什么仍 PARTIAL**：**没有任何数据能排除其中一个而保留另一个** ⇒ '
             '**E2 要求「否定某个具体竞争模型」，而这里【两个候选都还在**。**'
             '**★ 且 1:3 只解释「上限」（0.083 M），不解释「为何实际 LOC 只到 0.077」'
             '「为何不同金属 LOC 不同」「为何 D 在 0.2 M 以上趋平」（DEC-1292）。**',
         need='需要同一体系内的对照实验来分离两个候选'),
    dict(ut='UT05', claim='共享自由配体唯一解与单调性',
         old='SUPPORTED (E0)', old_lv='E0',
         new='**SUPPORTED (E0)**', new_lv='E0',
         changed='**不变**',
         why='**这是数学性质，2.0 的新数据不改变它。'
             '（1.0 已独立复算：单调性 min(dl/dL_T)=8.683e-15 > 0；'
             '物料衡算残差 max 1.403e-14 < 1e-12）**',
         need='—'),
    dict(ut='UT06', claim='绝对 D 增长存在下界',
         old='E1（已降级）', old_lv='E1',
         new='**E1（降级）**', new_lv='E1',
         changed='**不变**',
         why='**1.0 已降级，理由是两个机制并存：'
             '（2,3）与（3,4）下界非退化（0.6209、0.9614）但（2,4）= 0.6021 退化；'
             '且部分点接近 D≈1000 天花板。'
             '**2.0 的 G3 误差分析【强化了「天花板不是主因」】**（高 D 端 A→1），'
             '**但【没有解决「退化」这个数学问题】** ⇒ 判定不变。**',
         need='需要 (n_min, n_max) 的独立约束（如 EXAFS 给 n=3 ⇒ 可作为 n_min=n_max=3）'),
    dict(ut='UT07', claim='单一共享配体通道下局部响应矩阵 rank ≤ 1',
         old='NOT_TESTED', old_lv='—',
         new='**NOT_TESTED**', new_lv='—',
         changed='**不变，且【全部候选已排除】**',
         why='**★ 2.0 的最重要负面结果**：'
             '**· 2.0 包自己的审计（7 条）：确认满足「独立单金属进料扰动」的 = 0 个；**'
             '**· Thakur 1993（2.0 标 `Needs full-text check`）：本轮获取全文核对 ⇒ 也不能满足**'
             '（Table 1 只有 Nd 单金属；**Table 2 的 La/Ce/Pr/Sm 是「computed theoretically」**；'
             '且触犯「单金属饱和」「模拟 Jacobian」两条禁止项）。'
             '**★★ ⇒ 8 个候选来源全部排除。UT07 【确认不可检验】，不是「没找到」。**',
         need='需要真正独立的单金属进料扰动实验（≥3 个扰动方向、每个方向测全部金属的 D）'),
]

# 额外：2.0 新增的「机制候选」记录（不属于 UT，但必须单独列出）
MECHANISM_CANDIDATES = [
    dict(id='C1', name='1:3 配位饱和',
         evidence1='**LOC（Baldwin 2018）**：理论饱和 0.083 M = 0.25/3；La LOC = 0.077 M（0.928×）、'
                   'Pr LOC = 0.070 M（0.843×）',
         evidence2='**EXAFS（ORNL 2021 SI）**：CN(Oa,Oe,Ca,Ce) = **6,3,6,6** 在 4 个条件（3M HCl/3M HNO₃ '
                   '× kmax 12/9.5）完全一致 ⇒ 3 个三齿 DGA',
         independence='**两条独立技术、不同相体系（液-液 vs 固相树脂）**',
         explains='**平台存在的「上限」的来源**（0.083 M）',
         not_explains='**为何实际 LOC 只到 0.077**、**为何不同金属 LOC 不同**、**为何 D 在 0.2 M 以上趋平**'),
    dict(id='C2', name='外球硝酸根-水团簇',
         evidence1='**水共萃取（Baldwin）**：「closely follow the trend in lanthanide extraction '
                   'by 0.1 M TODGA」；在恒定金属浓度 0.014 M 下比较',
         evidence2='**DFT（Baldwin）**：**外球距离 La→Gd 增大，中重稀土保持恒定**；与 D 和水共萃取趋势相关',
         independence='**同一篇论文的两个互补手段（实验 + 计算）⇒ 不是两条独立来源**',
         explains='**序列平台的位置**（La→Gd 后趋平）',
         not_explains='**浓度平台的绝对位置**（需通过 LOC 中介）'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ Week 4 核心：重新评定 UT01–UT07（综合 Week 1–3 新证据）")
    print("=" * 100)

    print("\n  %-6s %-34s %-22s %-22s %s"
          % ("UT", "命题", "1.0 判定", "2.0 判定", "是否改变"))
    for r in REGRADE:
        print("  %-6s %-34s %-22s %-22s %s"
              % (r['ut'], r['claim'][:32], r['old'][:20], r['new'][:20], r['changed']))

    n_change = sum(1 for r in REGRADE if '不变' not in r['changed'])
    print("\n  ⇒ **判定改变的 UT：%d / 7**" % n_change)

    print("""
  **★★ 这是一个【重要的负面结果】：**
  **PLAN U 2.0 检索了 16 个来源、获取了 4 份新文献/补充材料、
  新增了 LOC + EXAFS + 水共萃取 + DFT + 酸竞争 五类正交证据，**
  **但【没有改变 UT01–UT07 中的任何一条判定】。**

  **★ 为什么这不奇怪？三条理由：**
  **① 新证据【强化了「已知道的」】（1:3 计量、机制候选），但没有【排除竞争假说】；**
  **② UT07 的缺口是【数据形态】问题（需进料扰动实验），新文献里【确实不存在】；**
  **③ UT02 的缺口是【来源数量】问题（需 ≥3 个独立全序列来源），而实际只有 2 个。**

  **★ ⇒ 这正是包内 Stop rule 预言的情形。**
""")

    # ---------- 机制候选 ----------
    print("\n" + "=" * 100)
    print("【2】2.0 的真正产出：两个具体机制候选（但不属于 UT 判定）")
    print("=" * 100)
    for c in MECHANISM_CANDIDATES:
        print("\n  **%s：%s**" % (c['id'], c['name']))
        print("     证据 1：%s" % c['evidence1'])
        print("     证据 2：%s" % c['evidence2'])
        print("     独立性：%s" % c['independence'])
        print("     解释了：%s" % c['explains'])
        print("     **未解释**：%s" % c['not_explains'])

    print("""
  **★★ ⇒ 关键判断**：**C1 有两条真正的独立证据（液-液 vs 固相）；
  C2 只有同一篇论文内的两条互补手段（实验 + 计算），不算独立。**

  **但这【不能】用来「排除 C2、保留 C1」**，因为：
  **· C1 主要解释「上限」，C2 主要解释「序列平台位置」⇒ 两者【解释的是不同现象】；**
  **· 没有任何数据同时测了「浓度平台的绝对位置」与「外球结构」**
    ⇒ **无法判断浓度平台（P2）究竟由哪一个主导。**
""")

    # ---------- 写矩阵 ----------
    fp = os.path.join(OUT, 'ut01_ut07_regrade.csv')
    with io.open(fp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['ut', 'claim', 'old_verdict', 'old_level', 'new_verdict',
                    'new_level', 'changed', 'why', 'what_is_needed'])
        for r in REGRADE:
            w.writerow([r['ut'], r['claim'], r['old'], r['old_lv'],
                        r['new'].replace('**', ''), r['new_lv'],
                        r['changed'].replace('**', ''),
                        r['why'].replace('**', ''), r['need']])
    print("\n-> %s" % fp)

    fp2 = os.path.join(OUT, 'mechanism_candidates.csv')
    with io.open(fp2, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['id', 'name', 'evidence_1', 'evidence_2', 'independence',
                    'explains', 'does_not_explain'])
        for c in MECHANISM_CANDIDATES:
            w.writerow([c['id'], c['name'], c['evidence1'].replace('**', ''),
                        c['evidence2'].replace('**', ''),
                        c['independence'].replace('**', ''),
                        c['explains'].replace('**', ''),
                        c['not_explains'].replace('**', '')])
    print("-> %s" % fp2)

    md = os.path.join(OUT, 'UT_REGRADE_REPORT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# Week 4：UT01–UT07 重新评定\n\n")
        W("**生成**：`scripts/pe_g217_week4_regrade_ut.py`\n")
        W("**输入**：1.0 的 U039 矩阵 + Week 1–3 的全部新证据\n\n---\n\n")
        W("## 一、总表\n\n")
        W("| UT | 命题 | 1.0 判定 | **2.0 判定** | 是否改变 |\n|---|---|---|---|---|\n")
        for r in REGRADE:
            W("| %s | %s | %s | **%s** | %s |\n"
              % (r['ut'], r['claim'], r['old'].replace('**', ''),
                 r['new'].replace('**', ''), r['changed']))
        W("\n**⇒ 判定改变的 UT：%d / 7。**\n\n" % n_change)
        W("## 二、★★ 这是一个重要的负面结果\n\n")
        W("**PLAN U 2.0 检索 16 个来源、获取 4 份新文献/补充材料、新增五类正交证据，")
        W("但没有改变 UT01–UT07 中的任何一条判定。**\n\n")
        W("**三条理由**：\n\n")
        W("1. 新证据**强化了「已知道的」**（1:3 计量、机制候选），但没有**排除竞争假说**；\n")
        W("2. UT07 的缺口是**数据形态**问题（需进料扰动实验），新文献里**确实不存在**；\n")
        W("3. UT02 的缺口是**来源数量**问题（需 ≥3 个独立全序列来源），实际只有 2 个。\n\n")
        W("**⇒ 这正是包内 Stop rule 预言的情形。**\n\n")
        W("## 三、逐条详情\n\n")
        for r in REGRADE:
            W("### %s — %s\n\n" % (r['ut'], r['claim']))
            W("**1.0**：%s　→　**2.0**：%s\n\n" % (r['old'].replace('**', ''), r['new'].replace('**', '')))
            W("**变化**：%s\n\n" % r['changed'].replace('**', ''))
            W("**理由**：%s\n\n" % r['why'].replace('**', ''))
            W("**仍需要**：%s\n\n" % r['need'])
        W("## 四、2.0 的真正产出：两个机制候选\n\n")
        W("| ID | 名称 | 独立性 | 解释了 | 未解释 |\n|---|---|---|---|---|\n")
        for c in MECHANISM_CANDIDATES:
            W("| %s | %s | %s | %s | %s |\n"
              % (c['id'], c['name'], c['independence'].replace('**', ''),
                 c['explains'].replace('**', ''), c['not_explains'].replace('**', '')))
        W("\n**★ C1 有两条真正独立证据（液-液 vs 固相）；C2 只有同一篇论文内的两条互补手段。**\n\n")
        W("**但这【不能】用来「排除 C2、保留 C1」**：两者解释的是不同现象，"
          "而没有数据同时测「浓度平台的绝对位置」与「外球结构」。\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())