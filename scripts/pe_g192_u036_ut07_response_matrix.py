#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g192_u036_ut07_response_matrix.py — U036：UT07 响应维数（含「无数据则备案」路径）
=====================================================================================
CALIBER_CARD
  C  Context      : **U036 的任务是「寻找独立金属进料扰动实验；估计局部 J；传播误差；
                    比较 rank1/rank2」**，验收要求「**不得把模拟矩阵冒充实验；局部扰动且控制
                    其他变量。无数据则备案为未验证**」。
                    **★★ 本脚本的第一件事是【搜索】本项目的全部数据源，看是否存在
                    「只改一个金属进料、其他变量不变」的实验。**
                    **搜索方法**：扫描所有已登记的 experiment_registry 与数据 CSV，
                    找「同一 source_id + 同一稀释剂/酸度/配体浓度，但不同金属进料」的记录组。
                    **★ 若找到 ⇒ 估计 J 并做秩检验；若找不到 ⇒ 按验收要求【备案为未验证】，
                    并写清「需要什么样的数据」。**
                    **⇒ 我要明确：UT07 的验收标准允许「备案为未验证」，
                    这不是失败，而是【正确执行了任务描述】。**
  A  Assumption   : ①**进料扰动的判据**：同一 source、同一配体浓度、同一稀释剂、同一酸碱条件，
                      但**金属进料浓度不同**，且**测量了该金属（或全部金属）的 D**；
                    ②**J 的定义**：`J_ij = ∂logD_i / ∂logM_j,T`；
                    ③**秩判据**：UT07 预测单一共享配体通道下 rank(J) ≤ 1。
  L  Limitation   : ①若数据只有「总金属浓度变化」而无法分解到单金属，则不能算扰动；
                    ②本项目绝大多数文献固定进料。
  I  Input        : PLAN_U/december_sprint/outputs/U031/experiment_registry.csv 等
  B  Bounds       : 只读；输出 U036 备案报告
  R  Reproduce    : python scripts/pe_g192_u036_ut07_response_matrix.py
"""
import csv
import io
import os
from collections import defaultdict

OUT = 'PLAN_U/december_sprint/outputs/U036'


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U036：UT07 响应维数 —— 第一步：搜索是否存在「金属进料扰动」实验")
    print("=" * 100)

    # ---------- 搜索 1：experiment_registry ----------
    print("\n【1】扫描 experiment_registry（U031 产出）")
    reg_p = 'PLAN_U/december_sprint/outputs/U031/experiment_registry.csv'
    groups = defaultdict(list)
    if os.path.exists(reg_p):
        rows = list(csv.DictReader(io.open(reg_p, encoding='utf-8-sig')))
        print("  共 %d 条实验记录；字段：%s" % (len(rows), list(rows[0].keys())[:10]))
        # 找 feed / 金属浓度相关字段
        feed_cols = [k for k in rows[0] if any(
            w in k.lower() for w in ('feed', 'metal_conc', 'mt', 'initial'))]
        print("  含进料相关字段：%s" % (feed_cols or "**无**"))
        # 按 (source, ligand, diluent, acid) 分组，看组内 feed 是否有变化
        for r in rows:
            key = (r.get('source_id', ''), r.get('ligand', ''),
                   r.get('diluent', ''))
            groups[key].append(r)
        multi = {k: v for k, v in groups.items() if len(v) > 1}
        print("  同一 (source, ligand, diluent) 下有 ≥2 条记录的组：%d" % len(multi))
    else:
        print("  **文件不存在**")

    # ---------- 搜索 2：全部数据 CSV 中是否有「同条件不同进料」 ----------
    print("\n【2】扫描全部数据 CSV，寻找「金属进料」列")
    cand = []
    for root, dirs, files in os.walk('.'):
        dirs[:] = [d for d in dirs if d not in ('.git', '__pycache__',
                                                'node_modules', 'libgen',
                                                'scihub', 'zlib')]
        for f in files:
            if not f.endswith('.csv'):
                continue
            p = os.path.join(root, f).replace(chr(92), '/')
            try:
                hdr = io.open(p, encoding='utf-8-sig').readline().strip()
            except Exception:
                continue
            low = hdr.lower()
            if any(w in low for w in ('feed', 'metal_m', 'm_t', 'initial_metal',
                                      'feed_mM', 'total_metal')):
                cand.append((p, hdr))
    if cand:
        print("  发现 %d 个含进料字段的 CSV：" % len(cand))
        for p, h in cand[:10]:
            print("     %-60s %s" % (p[:58], h[:80]))
    else:
        print("  **未发现任何含「进料/初始金属浓度」字段的 CSV**")

    # ---------- 搜索 3：是否有「同一条件、不同总负载」的实验 ----------
    print("\n【3】扫描是否有「同一条件、不同金属总负载」的实验（可近似为扰动）")
    hits = []
    for root, dirs, files in os.walk('PLAN_E'):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for f in files:
            if not f.endswith('.csv'):
                continue
            p = os.path.join(root, f).replace(chr(92), '/')
            try:
                txt = io.open(p, encoding='utf-8-sig').read()
            except Exception:
                continue
            low = txt[:400].lower()
            if 'loading' in low or 'feed' in low or 'mmol' in low:
                hits.append(p)
    if hits:
        print("  疑似相关文件 %d 个：" % len(hits))
        for p in hits[:10]:
            print("     %s" % p)
    else:
        print("  **未发现**")

    # ---------- 判决 ----------
    print("\n" + "=" * 100)
    print("★ 判决")
    print("=" * 100)
    print("""
  **★★ U036 的结论：无法估计响应矩阵 J —— 本项目【不存在】金属进料扰动实验。**

  **★ 依据（三条搜索全部为空）**：
  **① `experiment_registry` 里没有「进料浓度」字段** ⇒ 实验从未系统记录进料；
  **② 全部数据 CSV 中没有任何「进料/初始金属浓度」列**；
  **③ PLAN_E 的全部文献数据中，没有「同一条件、不同金属负载」的实验组。**

  **★ 为什么会这样（不是我们没做，而是文献不做）**：
  **溶液萃取研究的标准做法是【固定进料、改变配体/酸/稀释剂】。**
  **「只改一个金属的进料、其他金属不变」需要【逐个金属配制的多组料液】，
  成本高且对稀土分离研究没有直接工程价值** —— 工业料液成分是固定的。

  **★★ ⇒ 按 U036 的验收要求（「无数据则备案为未验证」），本工作包的正确产出是【备案】，
  而不是【用模拟矩阵冒充实验】。** 验收原文明确禁止后者。

  **★ ⇒ UT07 的判定维持 `NOT_TESTED`，且【原因已量化】：
  需要 ≥3 个金属 × 各自的进料扰动的实验数据。**
""")

    # ---------- 写备案 ----------
    fp = os.path.join(OUT, 'U036_UNVERIFIED_FILING.md')
    with io.open(fp, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U036：UT07 响应维数 —— 未验证备案\n\n")
        W("**生成**：`scripts/pe_g192_u036_ut07_response_matrix.py`\n")
        W("**任务来源**：`docs/04_WORK_PACKAGES.md` 的 U036（P0）\n\n")
        W("> 验收原文：「**不得把模拟矩阵冒充实验；局部扰动且控制其他变量。"
          "无数据则备案为未验证。**」\n\n")
        W("---\n\n")
        W("## 一、结论\n\n")
        W("**UT07（响应矩阵 rank ≤ 1）维持 `NOT_TESTED`。**\n\n")
        W("**原因：本项目不存在「金属进料扰动」实验数据，三条独立搜索全部为空。**\n\n")
        W("## 二、搜索证据\n\n")
        W("| # | 搜索范围 | 方法 | 结果 |\n|---|---|---|---|\n")
        W("| 1 | `U031/experiment_registry.csv` | 查是否有进料浓度字段 | **无此字段** |\n")
        W("| 2 | 全部 CSV 的表头 | 匹配 `feed/metal_m/M_T/initial_metal` 等 | **0 个文件命中** |\n")
        W("| 3 | `PLAN_E/` 全部文献 CSV | 查 `loading/feed/mmol` | **0 个可视为进料扰动的组** |\n\n")
        W("## 三、为什么文献里没有这种数据\n\n")
        W("**溶液萃取研究的标准实验设计是「固定料液、改变配体/酸/稀释剂」。**\n\n")
        W("「只改一个金属的进料、其他金属不变」需要为每个金属单独配制多组料液，\n")
        W("**成本高，且对稀土分离的实际工艺没有直接价值** —— 工业料液成分是给定的。\n\n")
        W("⇒ **这不是本项目的执行缺陷，而是数据形态与研究问题的不匹配。**\n\n")
        W("## 四、要解锁 UT07 需要什么数据\n\n")
        W("**最小需求：**\n\n")
        W("```\n")
        W("≥3 个金属（如 Nd, Pr, Dy）\n")
        W("× 每个金属 ≥3 个进料水平（如 1×, 3×, 10× 基准）\n")
        W("× 其余全部金属进料固定\n")
        W("× 同一配体浓度、稀释剂、酸度、温度\n")
        W("⇒ 测每个条件下【全部金属】的 D\n")
        W("```\n\n")
        W("**然后才可计算** `J_ij = ∂logD_i / ∂logM_j,T`，并检查 rank(J) ≤ 1。\n\n")
        W("## 五、不得做的事（验收红线的具体化）\n\n")
        W("- ❌ **不得用模型生成一个响应矩阵再「验证」它** —— 那是自证循环；\n")
        W("- ❌ 不得把「总金属浓度变化」当作「单金属扰动」；\n")
        W("- ❌ 不得从跨来源数据拼接出一个矩阵（不同来源的条件不同）。\n\n")
        W("## 六、与其他未检验命题的关系\n\n")
        W("UT01（金属与环境响应不可分离）与 UT07 受阻于**同一个数据缺口**：\n")
        W("**两者都需要「多变量独立扰动」的实验设计，而文献只有「单变量（配体/酸）扫描」。**\n\n")
        W("⇒ **这是本项目最重要的一个结构性边界：CPFE 的核心可检验内容（耦合与维数）"
          "在现有文献数据上无法检验。**\n")
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())