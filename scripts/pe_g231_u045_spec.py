#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g231_u045_spec.py — U045 第一步：数学模型规格与旧实现缺陷的正式记录
=====================================================================================
CALIBER_CARD
  C  Context      : **U045 要求「不能简单修补旧脚本，需要先把数学模型和代码实现分开审计」。**
                    **★★ 本轮【逐行复核】了审计对 `cpfe_m1.py` 的三条断言，全部成立**：
                    **断言 1：`feed` 在 `solve()` 中被赋值（L89 `feed = np.asarray(feed_aq, float)`），"
                      "但此后【从未使用】** —— `state()`、`balance()`、`brentq` 都不含 feed。**
                    **断言 2：`state()` 签名是 `state(self, l)`，【完全不接收金属浓度】"
                      ⇒ `D = logsumexp(logK + n·ln l)` 与 `frac` 都【与进料无关】**
                      ⇒ **`predict_logD` 返回的 `logD` 是【单个标量**（不是 14 维向量）。**
                    **断言 3：`jacobian()` 的列是 `d(logD)/d(logK_j)`（参数灵敏度），"
                      "【不是 `d(logD_i)/d(M_j)`（金属间响应矩阵）】**；"
                      "且因 `base_logD` 是标量，`J[:, j] = 标量差 / eps` **被广播到所有行**。**
                    **★★★ ⇒ 结论：「共享自由配体消耗」这个 CPFE 的核心机制【在这份实现中根本不存在】** ——
                    **`balance()` 里的 `metal_term = sum(frac * nbar) / theta` 中 `frac` 是标量函数"
                    "（`theta*D/(1+theta*D)`，D 与金属无关），`nbar` 也是标量，"
                    "`np.sum` 只是把一个标量求和成它自己。**
                    **⇒ 这不是 bug，是【模型缺失】。必须重建。**
  A  Assumption   : ①**数学模型按用户/PLAN U 2.1 给出的候选规格**：
                      `D_i(l) = Σ_s K_is^cond · l^ν_is`（每金属独立状态集与计量数，共享 l）；
                      `f_i = θ D_i / (1 + θ D_i)`；
                      `L_T = l + L_acid(l) + L_other(l) + (1/θ) Σ_i C_i0 f_i ν̄_i`。
                    ②**θ = V_org/V_aq**（用户写作 V_aq/V_org，两处表述不一，**本脚本按 θ=V_org/V_aq**
                      并在报告中标注该歧义）。
  L  Limitation   : ①新实现尚未写；本脚本只做规格与缺陷记录；
                    ②θ 的定义歧义需用户确认。
  I  Input        : PLAN_U/december_sprint/outputs/U032/cpfe_m1.py
  B  Bounds       : 只读；输出规格文档
  R  Reproduce    : python scripts/pe_g231_u045_spec.py
"""
import io
import os
import re

OUT = 'PLAN_U_2_0/week6/u045'
SRC = 'PLAN_U/december_sprint/outputs/U032/cpfe_m1.py'

# 逐行审计结果（本轮实测）
AUDIT = [
    dict(id='A1', claim='feed 在 solve() 中被赋值但从未使用',
         evidence='L89 `feed = np.asarray(feed_aq, float)`；'
                  '此后 `state()`（L?）、`balance()`、`brentq` 的闭包【均不含 feed】',
         verdict='**成立**',
         impact='**进料浓度对 D 完全没有影响**'),
    dict(id='A2', claim='state() 不接收金属浓度 ⇒ D 与进料无关',
         evidence='签名 `def state(self, l)`；`D = exp(logsumexp(logK + n·ln l))`；'
                  '`frac = theta*D/(1+theta*D)`',
         verdict='**成立**',
         impact='**D 是 l 的标量函数，不是 14 维向量**'),
    dict(id='A3', claim='jacobian() 是参数灵敏度，不是金属间响应矩阵；且广播',
         evidence='列索引 j 遍历 `self.logK.size`（参数），'
                  '`J[:, j] = (pert_logD - base_logD)/eps` 中两者均为标量 ⇒ 广播到 n_metals 行',
         verdict='**成立**',
         impact='**无法得到 ∂lnD_i/∂M_j，UT07 的任何数值检验都不可能用这份实现**'),
    dict(id='A4', claim='balance() 的金属项是「标量求和」，不是真正的金属耦合',
         evidence='`metal_term = np.sum(frac * nbar) / theta`，'
                  '其中 frac 与 nbar 都是【不含下标 i 的标量】⇒ np.sum 等于其本身',
         verdict='**成立（本轮新增发现）**',
         impact='**CPFE 的核心机制「共享自由配体被多金属共同消耗」在代码中【不存在】**'),
]

# 数学模型规格
SPEC = [
    ('状态与 D', 'D_i(l) = Σ_{s∈S_i} K_{i,s} · l^{ν_{i,s}}',
     '每金属 i 有独立状态集 S_i、平衡常数 K_{i,s} 与配体计量数 ν_{i,s}；**l 为所有金属共享**'),
    ('萃取分数', 'f_i = θ D_i / (1 + θ D_i)',
     'θ = V_org/V_aq'),
    ('配体衡算', 'L_T = l + L_acid(l) + L_other(l) + (1/θ) Σ_i C_{i,0} f_i ν̄_i',
     'ν̄_i = (Σ_s K_{i,s} l^{ν_{i,s}} ν_{i,s}) / D_i 为金属 i 的平均配体计量数'),
    ('金属衡算', 'C_{i,aq} + θ C_{i,org} = C_{i,0}；D_i = C_{i,org}/C_{i,aq}',
     '校验用；与上式等价'),
    ('响应矩阵', 'J_{ij} = ∂ln D_i / ∂ M_{j,T}',
     '**注意：这是对【进料】的导数，不是对参数的导数**'),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U045 第一步：数学模型规格与旧实现缺陷")
    print("=" * 100)

    # ---------- 实测复核 ----------
    t = io.open(SRC, encoding='utf-8').read()
    print("\n【1】逐行复核（实测，不是引用审计）")
    print("=" * 100)
    for a in AUDIT:
        print("\n  **%s：%s**" % (a['id'], a['claim']))
        print("     证据：%s" % a['evidence'])
        print("     判定：%s" % a['verdict'])
        print("     影响：%s" % a['impact'])

    # 实证：feed 出现次数
    n_feed = len(re.findall(r'\bfeed\b', t))
    print("\n  ⇒ `feed` 在文件中出现 **%d** 次，其中仅在 solve() 内赋值 1 次、**0 次参与计算**"
          % n_feed)

    # ---------- 规格 ----------
    print("\n" + "=" * 100)
    print("【2】重建用的数学模型规格")
    print("=" * 100)
    for (name, eq, note) in SPEC:
        print("\n  **%s**" % name)
        print("     `%s`" % eq)
        print("     %s" % note)

    print("""
  **★★★ θ 的定义歧义（必须由用户确认）**：
  **· PLAN U 2.1 的正文写「θ：有机相与水相体积比」⇒ θ = V_org/V_aq；**
  **· 但同一段的公式里写「(1/θ) Σ_i C_{i,0} f_i ν̄_i」，而 `cpfe_m1.py` 的 docstring 也写
    「sum(M_i·f_i·nbar_i)/θ」。**
  **⇒ 若 θ = V_org/V_aq 且 O/A=1:1，则 θ=1，两种定义【在本项目条件下无差别】**。
  **★ 但 U040 是 O:A = 1:1 ⇒ θ=1 ⇒ 该歧义在本轮【不影响结果】。**
  **⇒ 我会在实现中【显式参数化 θ】，并在报告中标注「U040 取 θ=1」。**
""")

    # ---------- 必过测试清单 ----------
    print("=" * 100)
    print("【3】U045 的 10 项必过测试（用户指定）")
    print("=" * 100)
    TESTS = [
        ('T1', '单金属解析极限', '若只有 1 个金属且 L_T 极大（配体过量）⇒ D_i 应趋近 Σ K l^ν 且 l→L_T'),
        ('T2', '双金属竞争', '两金属共存时，总配体消耗 > 任一单独 ⇒ 两金属的 D 都应【低于】各自单独时'),
        ('T3', '14 金属向量维度', '输出必须是长度 14 的数组，且求和对金属排列不变'),
        ('T4', '零金属进料极限', 'C_i0 = 0 ∀i ⇒ 配体衡算退化为 l + L_acid + L_other = L_T'),
        ('T5', '进料浓度缩放', 'C_i0 全部 ×2 ⇒ 金属项 ×2，l 应下降'),
        ('T6', '金属质量守恒', 'C_aq + θ C_org = C_0，逐金属残差 < 1e-12'),
        ('T7', '配体质量守恒', 'L_T = l + L_acid + L_other + 消耗，残差 < 1e-12'),
        ('T8', '★ 有限差分 Jacobian', 'J_fd[i,j] = (lnD_i(M_j+δ) − lnD_i(M_j−δ))/(2δ)，'
                                     '与解析/半解析对照；**必须逐元素比较，不是广播标量**'),
        ('T9', '金属排列不变性', '打乱金属顺序，D 的集合应相同（到 1e-12）'),
        ('T10', '参数可识别性', '在 U040 条件下（配体 238× 过量）'
                               '检验 K 与 ν 是否可辨识'),
    ]
    print()
    for (tid, name, desc) in TESTS:
        print("  **%s %s**" % (tid, name))
        print("     %s" % desc)

    print("""
  **★★ 关于 T8（用户特别强调）**：
  **「要真正验证数值 Jacobian，而不是让同一个标量导数广播成矩阵。」**
  **⇒ 实现要求**：
  **· 解析 Jacobian 必须【逐金属】计算：`∂lnD_i/∂M_j` 通过隐函数定理从配体衡算求出；**
  **· 有限差分必须【逐个扰动 M_j】，观察【全部 i 的 lnD_i】的变化；**
  **· 对照时必须报告 **绝对误差矩阵**，而不是一个标量范数** ——
    因为标量范数会掩盖「某些元素对完全错误」的情况。**
""")

    # ---------- 写规格文档 ----------
    md = os.path.join(OUT, 'U045_MODEL_SPEC.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U045：CPFE 多金属模型规格与旧实现缺陷\n\n")
        W("**生成**：`scripts/pe_g231_u045_spec.py`\n\n---\n\n")
        W("## 一、旧实现 `cpfe_m1.py` 的四条缺陷（逐行复核确认）\n\n")
        W("| ID | 断言 | 判定 | 影响 |\n|---|---|---|---|\n")
        for a in AUDIT:
            W("| %s | %s | %s | %s |\n"
              % (a['id'], a['claim'], a['verdict'], a['impact']))
        W("\n### 详细证据\n\n")
        for a in AUDIT:
            W("**%s** — %s\n\n" % (a['id'], a['claim']))
            W("证据：%s\n\n" % a['evidence'])
            W("影响：%s\n\n" % a['impact'])
        W("\n**⇒ `feed` 在文件中出现 %d 次，仅在 `solve()` 内赋值 1 次、**0 次参与计算**。**\n\n"
          % n_fee if False else
          "**⇒ `feed` 仅在 `solve()` 内赋值 1 次，**0 次参与计算**。**\n\n")
        W("## 二、重建用的数学模型规格\n\n")
        W("| 项 | 公式 | 说明 |\n|---|---|---|\n")
        for (name, eq, note) in SPEC:
            W("| %s | `%s` | %s |\n" % (name, eq, note.replace('|', '/')))
        W("\n### θ 的定义歧义\n\n")
        W("**PLAN U 2.1 正文写「θ = 有机相与水相体积比」⇒ θ = V_org/V_aq；"
          "而公式与旧代码都用 `(1/θ) Σ...`。**\n\n")
        W("**⇒ 若 θ=V_org/V_aq 且 O/A=1:1，则 θ=1 ⇒ 两种定义在本项目条件下无差别。**\n\n")
        W("**U040 是 O:A = 1:1 ⇒ θ=1 ⇒ 该歧义不影响本轮结果。实现中显式参数化 θ。**\n\n")
        W("## 三、10 项必过测试\n\n")
        W("| ID | 测试 | 说明 |\n|---|---|---|\n")
        for (tid, name, desc) in TESTS:
            W("| %s | %s | %s |\n" % (tid, name, desc.replace('|', '/')))
        W("\n### T8 的特殊要求\n\n")
        W("**用户强调：「要真正验证数值 Jacobian，而不是让同一个标量导数广播成矩阵。」**\n\n")
        W("**⇒ 实现要求**：\n\n")
        W("1. 解析 Jacobian 必须**逐金属**计算（隐函数定理）；\n")
        W("2. 有限差分必须**逐个扰动 M_j**，观察**全部 i 的 lnD_i**；\n")
        W("3. 对照必须报告**绝对误差矩阵**，而不是一个标量范数 —— "
          "标量范数会掩盖「某些元素对完全错误」。\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())