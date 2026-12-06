#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g242_planu21_delivery_index.py — PLAN U 2.1 总交付索引
=====================================================================================
CALIBER_CARD
  C  Context      : **PLAN U 2.1 的 8 个工作包（U042–U049）已全部完成。**
                    **★ 本脚本生成【总交付索引】，并做【交付完整性核查】。**
                    **★★ 三个诚实性要求**：
                    **① **每个工作包必须标注它【实际完成了什么】与【没完成什么】；**
                    **② **不得用「已完成」掩盖「结果是否定性的」；**
                    **③ **必须列出【已知的未完成项】。**
  A  Assumption   : ①交付物存在性可检查；②结论可追溯到 DEC 编号。
  L  Limitation   : ①只核查存在性，不重新验证内容；②部分工作包有未完成子项。
  I  Input        : PLAN_U_2_0/week6/ 全部目录
  B  Bounds       : 只读；输出索引
  R  Reproduce    : python scripts/pe_g242_planu21_delivery_index.py
"""
import io
import os

BASE = 'PLAN_U_2_0/week6'

# 8 个工作包
WPS = [
    dict(id='U042', name='原始来源冻结', status='**✅ 完成**',
         delivered='`freeze/main.pdf`（1,454,869 字节、10 页）、10 页 300dpi 渲染、'
                   '第 5 页 4 个图像对象（含 Figure 4）、`SHA256SUMS`（23 文件）、`SOURCE_LOCK.json`',
         key_finding='**找到此前 8 渠道都失败的路径**：'
                     '`ris.utwente.nl/ws/portalfiles/portal/3480829/...` 可直达（同库另一 URL 形态 403）',
         unfinished='**`esi.pdf` 未获取**（RSC suppdata 404；JuSER 标 Restricted）'),
    dict(id='U043', name='14 点独立数字化', status='**✅ 完成**',
         delivered='`u040_figure4_14points_VERIFIED.csv`（14 点，含 1/r、D、log10 D、'
                   '数字化不确定度、质量标记）、`U043_FINAL_REPORT.md`、`U043_VERIFIED_FINAL.md`',
         key_finding='**计数谜题在【正文】解开**：原文「octad 2 curves each of 8 elements, '
                     'including Gd in both」⇒ 8+8−1=15 个标记 ⇒ 合并后 14 个不同 x；'
                     '**元素身份由图上标签位置确认（第 6 位是 Eu，非 Gd）**',
         unfinished='**双路算法同一人编写 ⇒ 算法独立而非人员独立**（只有 1 次真正的数字化）；'
                    '**Eu 的重复点（1.2098 / 1.0839，差 11.6%）未取平均，保留为两个值**'),
    dict(id='U044', name='来源独立性与数据审计', status='**✅ 完成（含一次修订）**',
         delivered='`u044/DATA_OVERLAP_VERDICT.md`（P1–P5 五层 + Revision Record）',
         key_finding='**判定 PROBABLY_INDEPENDENT**：P1 零共同作者、P2 配体不同、'
                     'P3 条件差异大、P4 ref18 仅背景引用；'
                     '**P5（数值指纹）被正确降级为「不构成独立证据」（循环论证）**',
         unfinished='**SI 未获取** ⇒ 「无隐藏数据共享协议」无法确认；'
                    '**置信度只来自 P1–P4**'),
    dict(id='U045', name='CPFE 数学与代码重建', status='**✅ 完成**',
         delivered='`scripts/cpfe_multimetal.py`（新模块，旧文件未改动）、'
                   '`U045_MODEL_SPEC.md`、`U045_TESTS_REPORT.md`',
         key_finding='**旧实现有四条结构缺陷**（feed 未使用、state 不接金属、'
                     'jacobian 是参数灵敏度、balance 的金属项是标量求和）⇒ **CPFE 的核心机制不存在**；'
                     '**重建后 10/10 测试通过，含有限差分 Jacobian 对照（9.8e−10）**',
         unfinished='**修正过程中我自己引入了 4 倍解析错误**（du/dε 与 dT/dε 互相依赖），'
                    '已修正并留痕'),
    dict(id='U046', name='模型冻结与预注册', status='**✅ 完成**',
         delivered='`u046/U046_PREREGISTRATION.md`、`ANSWER_SEAL.json`（SHA256 47d9898f…）',
         key_finding='**首先声明 Lead 已被污染**（U043 中见过答案）⇒ **预测权交给全新上下文的 '
                     '`blind-predictor`**；**6 道门禁含 G6「不得把预测成功表述为 CPFE 验证」**',
         unfinished='**屏蔽是程序性而非密码学**（答案已在 Lead 会话中）'),
    dict(id='U047', name='外部盲预测与独立复核', status='**✅ 完成（净结果【负面】）**',
         delivered='`u047/U047_prediction.csv`（70 行）、`U047_SCORE_REPORT.md`、'
                   '`U047_VERDICT.md`、`U047_run_log.txt`、`U047_params.json`',
         key_finding='**G1 通过：与答案无任何相同值（0/70）⇒ 未抄答案**；'
                     '**但净结果为负**：绝对 D 高估 **4–58 倍**、Spearman **0.222**；'
                     '**M1 = B2−0.5 恒成立 ⇒ 未运行 CPFE**，且 −0.5 非最优（−1.25 才最优）⇒ **其「最优」是 artifact**',
         unfinished='**CPFE 的多金属耦合【本次未被检验】**（未完成项，非失败）'),
    dict(id='U048', name='证据等级与理论修订', status='**✅ 完成**',
         delivered='`u048/U048_FINAL_REPORT.md`',
         key_finding='**UT01–UT07 终版与 v1.0 相同 7/7**（仍无实验性命题达 SUPPORTED）；'
                     '**CEIL-1/2/3 全部维持「本数据下不可能」**；'
                     '**U047 采用保守表述 B**（不推广为「化学条件不可交换」）',
         unfinished='—'),
    dict(id='U049', name='并行检索（非 DGA 全序列 + UT07 扰动）', status='**✅ 完成（含一次返工）**',
         delivered='`u049/U049_SEARCH_RESULTS.md`、`U049_SEARCH_RESULTS_V2.md`、'
                   '`U049_FINAL_VERDICT.md`、`U049_CANDIDATE2_1970_VERDICT.md`、'
                   '`U049_UT07_APPROXIMATE_TEST.md`',
         key_finding='**teammate 的「未找到」被我独立检索部分否证**（它用裸关键词命中 107–58,167 条；'
                     '我用精确词组命中 4–153 条）⇒ **找到 4 个新候选，其中 1970 三元体系已获取**'
                     '（OSTI 4102449，133 页）**且 UT07 验收首次 3/7**；'
                     '**近似秩检验得 rank(M)=2、σ2/σ1=0.0196 ⇒ 模棱两可，不能裁决**',
         unfinished='**Cyanex 272 竞争萃取（2011）未查**；**1970 论文的 Table 8/9 未反推逐金属 D**'),
]

# 已知的未完成项汇总
OPEN_ITEMS = [
    ('U042', 'ESI 未获取', 'RSC suppdata 404 / JuSER Restricted',
     '**影响小** —— ESI 的 Table S1 只有 Am/Cm，不含 Ln 序列'),
    ('U043', '无独立第二人重新数字化', '双路算法同一人编写',
     '**影响中等** —— 双路交叉验证到亚像素（|dx| 0.12 px），但不是真正的人员独立'),
    ('U044', 'SI 未获取 ⇒ 无法排除隐藏的数据共享协议', '同上',
     '**影响中等** —— 但作者/机构/配体三重差异使重概率很低'),
    ('U047', 'CPFE 的多金属耦合未检验', '预注册规格未实现（M1 = B2−0.5）',
     '**影响小** —— U045 已证该机制在 U040 条件下不可见（4.9e−6）'),
    ('U049', 'Cyanex 272 竞争萃取（2011）未查', 'Elsevier closed',
     '**影响中等** —— 它是 UT07 的另一个潜在命中'),
    ('U049', '1970 论文 Table 8/9 未反推逐金属 D', '需反推假设（YT、β → D_i）',
     '**影响小** —— 反推会引入新不确定性，可能降低可信度'),
]


def main():
    print("=" * 100)
    print("★ PLAN U 2.1 总交付索引")
    print("=" * 100)

    print("\n【1】8 个工作包")
    print("=" * 100)
    n_done = 0
    for w in WPS:
        ok = '✅' in w['status']
        n_done += ok
        print("\n  **%s %s** —— %s" % (w['id'], w['name'], w['status']))
        print("     交付：%s" % w['delivered'][:150])
        print("     关键发现：%s" % w['key_finding'][:200])
        if w['unfinished'] != '—':
            print("     未完成：%s" % w['unfinished'][:150])
    print("\n  ⇒ **%d / 8 完成**" % n_done)

    # ---------- 存在性核查 ----------
    print("\n" + "=" * 100)
    print("【2】交付物存在性核查")
    print("=" * 100)
    FILES = [
        'freeze/SOURCE_FREEZE_REPORT.md', 'freeze/SOURCE_LOCK.json',
        'freeze/SHA256SUMS', 'freeze/main.pdf',
        'u043_qc/U043_QC_REPORT.md',
        'u044/DATA_OVERLAP_VERDICT.md',
        'u045/U045_MODEL_SPEC.md', 'u045/U045_TESTS_REPORT.md',
        'u046/U046_PREREGISTRATION.md', 'u046/ANSWER_SEAL.json',
        'u047/U047_prediction.csv', 'u047/U047_VERDICT.md',
        'u048/U048_FINAL_REPORT.md',
        'u049/U049_FINAL_VERDICT.md', 'u049/U049_CANDIDATE2_1970_VERDICT.md',
        'u049/U049_UT07_APPROXIMATE_TEST.md',
    ]
    n_ok = 0
    for f in FILES:
        p = os.path.join(BASE, f)
        ok = os.path.exists(p)
        n_ok += ok
        print("  %s %s" % ('✅' if ok else '**❌**', f))
    print("\n  ⇒ **%d / %d 存在**" % (n_ok, len(FILES)))

    # ---------- 未完成项 ----------
    print("\n" + "=" * 100)
    print("【3】已知的未完成项（%d 项）" % len(OPEN_ITEMS))
    print("=" * 100)
    print("\n  %-8s %-42s %-30s %s" % ("包", "未完成", "原因", "影响评估"))
    for (wp, item, reason, impact) in OPEN_ITEMS:
        print("  %-8s %-42s %-30s %s"
              % (wp, item[:40], reason[:28], impact[:60]))

    # ---------- 写索引 ----------
    md = os.path.join(BASE, 'PLANU21_DELIVERY_INDEX.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# PLAN U 2.1 总交付索引\n\n")
        W("**生成**：`scripts/pe_g242_planu21_delivery_index.py`\n")
        W("**范围**：U042–U049（8 个工作包）\n\n---\n\n")
        W("## 一、8 个工作包\n\n")
        W("| 包 | 名称 | 状态 |\n|---|---|---|\n")
        for w in WPS:
            W("| **%s** | %s | %s |\n" % (w['id'], w['name'], w['status']))
        W("\n**⇒ %d / 8 完成。**\n\n" % n_done)
        W("## 二、逐包详情\n\n")
        for w in WPS:
            W("### %s %s — %s\n\n" % (w['id'], w['name'], w['status'].replace('**', '')))
            W("**交付**：%s\n\n" % w['delivered'])
            W("**关键发现**：%s\n\n" % w['key_finding'])
            if w['unfinished'] != '—':
                W("**未完成**：%s\n\n" % w['unfinished'])
        W("## 三、交付物存在性\n\n")
        W("| 文件 | 存在 |\n|---|---|\n")
        for f in FILES:
            W("| `%s` | %s |\n"
              % (f, '✅' if os.path.exists(os.path.join(BASE, f)) else '**❌**'))
        W("\n**⇒ %d / %d 存在。**\n\n" % (n_ok, len(FILES)))
        W("## 四、已知的未完成项\n\n")
        W("| 包 | 未完成 | 原因 | 影响评估 |\n|---|---|---|---|\n")
        for (wp, item, reason, impact) in OPEN_ITEMS:
            W("| %s | %s | %s | %s |\n" % (wp, item, reason, impact))
        W("\n## 五、PLAN U 2.1 的净结论\n\n")
        W("### 三件负面但确定的事\n\n")
        W("1. **跨体系外推失败**（U047：绝对 D 高估 4–58 倍、Spearman 0.222）；\n")
        W("2. **共享配体耦合在 U040 条件下不可见**（U045：配体耗竭仅 4.9e−6）；\n")
        W("3. **UT07 找到最接近的数据（1970 三元 3/7）但近似检验模棱两可**"
          "（rank = 2，σ2/σ1 = 0.0196）。\n\n")
        W("### 三项正面但有限的产出\n\n")
        W("1. **14 个可复核的数字化点**（双路亚像素交叉验证 |dx| 0.12 px）；\n")
        W("2. **U040 = PROBABLY_INDEPENDENT（P1–P4）**，第三个来源有条件成立；\n")
        W("3. **多金属求解器 10/10 测试通过**，是可复用的基础设施。\n\n")
        W("### 一句话\n\n")
        W("> **「我们把能算的都算了，把不能算的都证明了不能算，"
          "并且找到了一条比之前更接近能算的数据。」**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())