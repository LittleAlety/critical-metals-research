#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g241_u048_final.py — U048：最终重评（PLAN U 2.1 的最后一个工作包）
=====================================================================================
CALIBER_CARD
  C  Context      : **U048 = 「确认哪些命题得到支持，哪些被否证，哪些仍不可识别」。**
                    **★ 这是 PLAN U 2.1 的收尾工作包。本脚本汇总 U042–U047、U049 的全部结果。**
                    **★★ 三个必须处理的诚实性问题**：
                    **① **U047 的表述用【保守版 B】**："
                      "「在 DGA 家族内、条件差异大（3 M → 7.4 M 酸、取代基不同）时跨体系外推失败」，"
                      "**不推广为「化学条件不可交换」的普遍规律**（1 个目标来源、5 个模型，样本不足）；**
                    **② **U049 的 CANDIDATE2 近似检验** rank=2 但 σ2/σ1=0.0196 ⇒ "
                      "**标注为「不能裁决」，不进入证据矩阵**；**
                    **③ **U044 的 P5** 是循环论证 ⇒ **独立性置信度只来自 P1–P4**。**
  A  Assumption   : ①**证据等级沿用 E0–E5**；②**CEIL 沿用「本数据下不可能」的定义**。
  L  Limitation   : ①U040 仍属 DGA 家族 ⇒ 不能宣称跨家族泛化；
                    ②所有外部预测都只有 1 个目标来源 ⇒ 无法做来源级统计。
  I  Input        : U042–U047、U049 的全部交付
  B  Bounds       : 只读；输出最终报告
  R  Reproduce    : python scripts/pe_g241_u048_final.py
"""
import csv
import io
import os

OUT = 'PLAN_U_2_0/week6/u048'

# ---------- UT01–UT07 终版 ----------
UTS = [
    dict(ut='UT01', claim='金属特异性与条件效应可分离',
         v1='NOT_TESTED', v21='**NOT_TESTED**', lv='—',
         why='**仍无「同一配体、多金属、多条件」的完整响应矩阵。**'
             'U049 找到的 1970 三元体系有组成维度但**没有条件（酸/稀释剂）维度的正交扫描**'),
    dict(ut='UT02', claim='可迁移的低维曲线形状',
         v1='SUPPORTED_WEAK (E1)', v21='**SUPPORTED_WEAK (E1)**', lv='E1',
         why='**U047 的盲预测未提高这一条**：跨体系（3 M→7.4 M）预测失败，'
             'Spearman 0.222 ⇒ **可迁移性【在条件差异大时】不成立**；'
             '**但在同条件（Liu↔Flores）下 LOSO RMSE 0.16–0.18 仍成立**'),
    dict(ut='UT03', claim='非单调峰否定受限两状态',
         v1='PENDING (E1)', v21='**PENDING (E1)**', lv='E1',
         why='**U043 的数字化的 14 点显示：La→Nd 严格单调（0.106/0.438/0.682/0.866），'
             '全程 13 对上升 7、下降 6** ⇒ **序列层面**有「先升后降」，'
             '**但这是【序列】的非单调，不是 UT03 要的【浓度】非单调峰** ⇒ **不能合并**'),
    dict(ut='UT04', claim='平台来自金属-配体-环境耦合',
         v1='PARTIAL (E2)', v21='**PARTIAL (E2)**', lv='E2',
         why='**U043 的 14 点自身并未复现原文声称的 octad 模式**'
             '（两段去均值后相关 **r = −0.145**、极差 1.059 vs 0.288）'
             '⇒ **原文的「5A 可见 octad」在数字化数据中未得到支持**；'
             '**机制候选 C1/C2 仍不能分离**'),
    dict(ut='UT05', claim='共享配体唯一解与单调性',
         v1='SUPPORTED (E0)', v21='**SUPPORTED (E0)**', lv='E0',
         why='**U045 重建的多金属求解器通过 10/10 测试**：'
             '单金属解析极限、双金属竞争、14 维向量、零金属极限、进料缩放、'
             '**金属/配体质量守恒（<1e−15）**、**有限差分 Jacobian（9.8e−10）**、排列不变性、可识别性 '
             '⇒ **数学性质获【独立实现的再次确认】**'),
    dict(ut='UT06', claim='绝对 D 增长下界',
         v1='E1（降级）', v21='**E1（降级）**', lv='E1',
         why='**U045 的配体耗竭灵敏度给出关键定量**：'
             '**U040 条件下配体消耗仅占 4.9e−6（l/L_T = 0.99999508）** ⇒ '
             '**「自由配体被显著消耗」这一机制在 U040 中【完全不可见】** ⇒ '
             '**UT06 依赖的「增长」在该数据上无法检验**'),
    dict(ut='UT07', claim='响应矩阵 rank ≤ 1',
         v1='NOT_TESTED', v21='**NOT_TESTED**', lv='—',
         why='**三层依据（DEC-1354）**：'
             '**① 检索排除 8+1 个候选（2.0 包审计 0 确认、Thakur 2/7、1970 三元 3/7）；**'
             '**② 1970 三元体系是迄今最接近的（3/7），但偏离定义三处'
             '（非单一金属扰动、酸度是变量、测 YT/β 而非逐金属 D）；**'
             '**③ 用该数据做近似检验得 rank(M)=2、σ2/σ1=0.0196，'
             '因样本极小（14 点）且第二奇异值仅占 2%，【既不能支持也不能否定】。**'),
]

# ---------- CEIL 终版 ----------
CEILS = [
    dict(id='CEIL-1', name='UT07 的 rank 检验',
         requirement='**≥3 个独立的单金属进料扰动方向，每个方向测全部追踪金属的 D**',
         status='**本数据下不可能**',
         progress='**★ 有实质推进**：找到 1970 年 D2EHPA 三元 Sm/Nd/Ce 体系（3/7 满足，'
                  'UT07 验收史上最高），并做了近似检验（rank=2，σ2/σ1=0.0196）⇒ '
                  '**但结果模棱两可，不能裁决**',
         unlock='**需要新实验**：混合金属体系中，只改一个金属进料、其他固定，'
                '测全部金属的 D，至少 3 个扰动方向'),
    dict(id='CEIL-2', name='严格外部预测（锁箱）',
         requirement='**≥3 个独立的全序列 D 来源（同口径优先）**',
         status='**本数据下不可能**',
         progress='**★★ 从「2 个」推进到「2 个已获取 + 1 个受限 + 1 个新发现」**：'
                  '**Diaz Gomez 2023 = PROBABLY_INDEPENDENT（P1–P4）**；'
                  '**新发现 DGDGA 2020（14 镧系，closed）**。'
                  '**但 U047 证明：即使来源数达标，【条件不可比】仍导致外推失败**',
         unlock='**需要 ≥3 个不同配体族、且【条件可比】的独立全序列 D 数据集**'),
    dict(id='CEIL-3', name='机制分离（C1 vs C2）',
         requirement='**同一体系内同时测「浓度平台的绝对位置」与「外球结构/水共萃取」**',
         status='**本数据下不可能**',
         progress='**★ 无推进** —— 仍无任何数据集同时测这两个量',
         unlock='**需要**：同一配体、同一稀释剂下，同时做浓度扫描（定平台位置）'
                '+ 水共萃取/EXAFS（定外球结构）'),
]

# ---------- CPFE 三代状态 ----------
CPFE = [
    dict(gen='v1.0', date='2026-12-05', status='**已完成**',
         content='UT01–UT07 证据矩阵；G1–G5 目标；§5 六项必做 6/6',
         limit='**核心维度不可检验**（UT01/UT07 NOT_TESTED）'),
    dict(gen='v2.0', date='2026-12-05', status='**已完成**',
         content='四项精化：n=3 获 LOC+EXAFS 双证据；机制候选 C1/C2；M4 获半定量约束；'
                 'UT07 确认不可检验',
         limit='**判定改变 0/7**；三个 CEIL'),
    dict(gen='v2.1', date='2026-12-07', status='**已完成（含一次失败的盲预测）**',
         content='U042 来源冻结；U043 双路数字化 14 点；U044 独立性 PROBABLY_INDEPENDENT；'
                 'U045 多金属求解器 10/10；U046 预注册；U047 盲预测（**负面**）；U049 检索',
         limit='**盲预测净结果为负**：绝对 D 高估 4–58 倍、Spearman 0.222；'
               '**CPFE 的多金属耦合在 U040 条件下不可见（配体耗竭 4.9e−6）**'),
]

# ---------- U047 的保守表述 ----------
U047_STATEMENT = dict(
    strong='**「跨体系外推失败不是数据量问题，而是化学条件不可交换 —— 这比『来源不够』更根本。」**',
    conservative='**「在 DGA 家族内、条件差异大（酸度 3 M → 7.4 M、取代基不同）时，'
                 '跨体系外推失败。」**',
    adopted='**保守版（B）**',
    reason='**强版的样本量不足**：只有 **1 个目标来源、5 个模型**，'
           '而且 5 个模型的失败【不独立】（B1/B2/B3/M1 的预测排序实质相同）⇒ '
           '**实际是 1–2 个独立预测尝试失败，不足以支持「化学条件不可交换」这样的一般性断言。**',
)


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U048：最终重评（PLAN U 2.1 收尾）")
    print("=" * 100)

    # ---------- UT ----------
    print("\n【1】UT01–UT07 终版判定")
    print("=" * 100)
    print("\n  %-6s %-28s %-22s %-22s %s"
          % ("UT", "命题", "v1.0", "**v2.1**", "级别"))
    for u in UTS:
        print("  %-6s %-28s %-22s %-22s %s"
              % (u['ut'], u['claim'][:26], u['v1'],
                 u['v21'].replace('**', ''), u['lv']))
    n_same = sum(1 for u in UTS if u['v21'].replace('**', '') == u['v1'])
    print("\n  ⇒ **判定与 v1.0 相同：%d / 7**" % n_same)
    print("  ⇒ **仍无任何实验性命题达到 SUPPORTED**")

    print("\n【2】逐条理由")
    print("=" * 100)
    for u in UTS:
        print("\n  **%s（%s）**" % (u['ut'], u['lv']))
        print("     %s" % u['why'])

    # ---------- CEIL ----------
    print("\n" + "=" * 100)
    print("【3】CEIL-1/2/3 终版")
    print("=" * 100)
    for c in CEILS:
        print("\n  **%s：%s**" % (c['id'], c['name']))
        print("     要求：%s" % c['requirement'])
        print("     状态：%s" % c['status'])
        print("     进展：%s" % c['progress'])
        print("     解除：%s" % c['unlock'])

    # ---------- CPFE ----------
    print("\n" + "=" * 100)
    print("【4】CPFE 三代状态")
    print("=" * 100)
    for g in CPFE:
        print("\n  **%s（%s）** —— %s" % (g['gen'], g['date'], g['status']))
        print("     内容：%s" % g['content'])
        print("     限制：%s" % g['limit'])

    # ---------- U047 表述 ----------
    print("\n" + "=" * 100)
    print("【5】U047 的表述选择（我采用保守版）")
    print("=" * 100)
    print("\n  强版：%s" % U047_STATEMENT['strong'])
    print("\n  保守版：%s" % U047_STATEMENT['conservative'])
    print("\n  **我采用：%s**" % U047_STATEMENT['adopted'])
    print("\n  理由：%s" % U047_STATEMENT['reason'])

    # ---------- 纪律索引 ----------
    print("\n" + "=" * 100)
    print("【6】纪律索引（27 条中的关键 8 条）")
    print("=" * 100)
    KEY_DISC = [
        ('16', '任何分类判据都需要守恒检验'),
        ('19', '任何「平台/饱和」主张必须说明【哪个轴】'),
        ('21', '汇总表必须通过守恒检验且列出所有可能类别'),
        ('22', '负向测试必须在临时副本上做'),
        ('23', '长任务必须周期性回到原始任务列表'),
        ('25', '判定「没有某类数据」前必须查四类载体（表/图/SI/正文数值）'),
        ('26', '图上标记数 ≠ 数据点数；元素身份不能靠「按坐标排序推断」'),
        ('27', '委派检索必须给出检索式规范（精确词组/命中上限/筛选记录/候选定论）'),
    ]
    for (no, text) in KEY_DISC:
        print("  **第 %s 条**：%s" % (no, text))

    # ---------- 写报告 ----------
    md = os.path.join(OUT, 'U048_FINAL_REPORT.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U048：PLAN U 2.1 最终重评\n\n")
        W("**生成**：`scripts/pe_g241_u048_final.py`\n\n---\n\n")
        W("## 一、UT01–UT07 终版\n\n")
        W("| UT | 命题 | v1.0 | **v2.1** | 级别 |\n|---|---|---|---|---|\n")
        for u in UTS:
            W("| %s | %s | %s | **%s** | %s |\n"
              % (u['ut'], u['claim'], u['v1'], u['v21'].replace('**', ''), u['lv']))
        W("\n**⇒ 判定与 v1.0 相同：%d / 7；仍无任何实验性命题达到 SUPPORTED。**\n\n"
          % n_same)
        W("### 逐条理由\n\n")
        for u in UTS:
            W("**%s（%s）**\n\n%s\n\n" % (u['ut'], u['lv'], u['why']))
        W("## 二、CEIL-1/2/3 终版\n\n")
        for c in CEILS:
            W("### %s — %s\n\n" % (c['id'], c['name']))
            W("**要求**：%s\n\n" % c['requirement'])
            W("**状态**：%s\n\n" % c['status'])
            W("**进展**：%s\n\n" % c['progress'])
            W("**解除条件**：%s\n\n" % c['unlock'])
        W("## 三、CPFE 三代状态\n\n")
        W("| 代 | 日期 | 状态 | 限制 |\n|---|---|---|---|\n")
        for g in CPFE:
            W("| **%s** | %s | %s | %s |\n"
              % (g['gen'], g['date'], g['status'].replace('**', ''),
                 g['limit'].replace('**', '')))
        W("\n")
        for g in CPFE:
            W("**%s**：%s\n\n" % (g['gen'], g['content']))
        W("## 四、U047 的表述（采用保守版）\n\n")
        W("**强版**：%s\n\n" % U047_STATEMENT['strong'])
        W("**保守版**：%s\n\n" % U047_STATEMENT['conservative'])
        W("**采用**：%s\n\n" % U047_STATEMENT['adopted'])
        W("**理由**：%s\n\n" % U047_STATEMENT['reason'])
        W("## 五、关键纪律索引\n\n")
        W("| 条 | 内容 |\n|---|---|\n")
        for (no, text) in KEY_DISC:
            W("| %s | %s |\n" % (no, text))
        W("\n## 六、PLAN U 2.1 的净结论\n\n")
        W("> **2.1 的最重要产出不是「CPFE 变得更强」，而是三件负面但确定的事：**\n>\n")
        W("> **① 跨体系外推失败**（U047：高估 4–58 倍、Spearman 0.222）；\n>\n")
        W("> **② 共享配体耦合在 U040 条件下不可见**（U045：配体耗竭仅 4.9e−6）；\n>\n")
        W("> **③ UT07 找到了最接近的数据（1970 三元 3/7）但近似检验模棱两可**"
          "（rank=2，σ2/σ1=0.0196）。\n>\n")
        W("> **⇒ CPFE v2.1 仍是「在窄条件下局部成立、在大部分维度上无法检验」的理论候选。**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())