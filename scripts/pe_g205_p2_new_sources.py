#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g205_p2_new_sources.py — PLAN U 2.0 结案：新来源能否改变 PLAN U 1.0 的判定？
=====================================================================================
CALIBER_CARD
  C  Context      : **用户给了新包 `PLAN_U_2_0_Evidence_Discovery_Package`（v0.1.0，33 文件）。**
                    **★ 包的核心内容（已核）**：
                    **· 16 个来源登记，含 6 个【本项目此前没有】的新来源；**
                    **· 196 行 curated 数据表（13 个表），全部标 data_status；**
                    **· UT07 自然干预审计 7 条 ⇒ 【0 个确认】独立单金属进料扰动；**
                    **· 严格的 UT07 验收标准（含「什么不算」清单）；**
                    **· Stop rule：「若找不到就报告证据天花板，不得降低标准」。**
                    **★★ 本脚本要回答三个问题：**
                    **① 新来源能否让 G5 的「严格锁箱」变得可行（需 ≥4 个不同配体族全序列来源）？**
                    **② 新来源能否填补 G4 的「响应矩阵秩」（UT07）缺口？**
                    **③ Turgeon 2023 的 5 萃取剂 × 14 金属平衡常数，能否做【跨配体族】检验？**
  A  Assumption   : ①**新来源清单**：Turgeon 2023、Petraglia 2026、Belfqueh 2024、
                      Allahkarami 2022、Baldwin 2018、Salehi 2025（均为本项目此前未使用）；
                    ②**全序列判据**：≥10 个镧系金属；
                    ③**跨配体族判据**：不同配体化学类（酸性磷系 vs 中性 DGA 等）。
  L  Limitation   : ①Turgeon 的 70 行是【估计的平衡常数】不是原始 D ⇒ 不能直接与 D 数据合并；
                    ②Belfqueh / Baldwin / Salehi 的 SI 尚未获取 ⇒ 无法计入。
  I  Input        : PLAN_U_2_0/.../data/{source_registry,ut07_intervention_audit}.csv
  B  Bounds       : 只读；输出 PLAN U 2.0 评估
  R  Reproduce    : python scripts/pe_g205_p2_new_sources.py
"""
import csv
import io
import os

P2 = 'PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package'


def main():
    print("=" * 100)
    print("★ PLAN U 2.0 评估：新来源能否改变 1.0 的判定？")
    print("=" * 100)

    # ---------- ① 新来源盘点 ----------
    reg = list(csv.DictReader(io.open(os.path.join(P2, 'data/source_registry.csv'),
                                     encoding='utf-8-sig')))
    new = ['SRC-TURGEON-2023', 'SRC-PETRAGLIA-2026', 'SRC-BELFQUEH-2024',
           'SRC-ALLAHKARAMI-2022', 'SRC-BALDWIN-2018', 'SRC-SALEHI-2025']
    print("\n【1】新来源（本项目此前未使用）")
    print("=" * 100)
    print("\n  %-22s %-6s %-24s %-30s %s"
          % ("source_id", "年份", "配体族", "金属覆盖", "data_class"))
    for r in reg:
        if r['source_id'] in new:
            print("  %-22s %-6s %-24s %-30s %s"
                  % (r['source_id'], r['year'], r['ligand_family'][:22],
                     r['metal_coverage'][:28], r['data_class'][:26]))

    # ---------- ② UT07 判定 ----------
    print("\n" + "=" * 100)
    print("【2】UT07（响应矩阵秩）：新包是否解决了上一轮的缺口？")
    print("=" * 100)
    audit = list(csv.DictReader(io.open(
        os.path.join(P2, 'data/ut07_intervention_audit.csv'), encoding='utf-8-sig')))
    confirmed = [r for r in audit
                 if r['independent_single_metal_feed_perturbation_confirmed'].strip()
                 .lower() in ('yes', 'true')]
    partial = [r for r in audit
               if 'partial' in r['independent_single_metal_feed_perturbation_confirmed']
               .lower()]
    needs = [r for r in audit
             if 'needs' in r['independent_single_metal_feed_perturbation_confirmed']
             .lower()]
    print("\n  审计条目：%d" % len(audit))
    print("  · **确认满足：%d**" % len(confirmed))
    print("  · 可能部分满足：%d" % len(partial))
    print("  · 需查全文：%d" % len(needs))
    print("  · 明确不满足：%d" % (len(audit) - len(confirmed) - len(partial) - len(needs)))
    print("""
  **★★ ⇒ UT07 维持 `NOT_TESTED`，且【本轮有了独立支持】：**
  **PLAN U 2.0 自己的审计（7 条）也得出【0 个确认】** ——
  **这与我在 PLAN U 1.0 的判定（DEC-1259/1277）【完全一致】。**

  **★ 且新包给出了更严格的理由（`docs/UT07_ACCEPTANCE.md` 的「Not sufficient」清单）**：
  · 总 REE 进料一起缩放 —— **不够**；
  · 变配体浓度 —— **不够**；
  · 变 A/O —— **不够**；
  · 变 pH/硝酸根 —— **不够**；
  · 单金属饱和 —— **不够**；
  · 模拟 Jacobian —— **不够**；
  · 没有平衡接触数据的工艺流表 —— **不够**。
  **⇒ 这 7 条「不够」把本项目此前所有候选都排除了。**
""")

    # ---------- ③ Turgeon 的跨配体族检验 ----------
    print("=" * 100)
    print("【3】Turgeon 2023：5 个萃取剂 × 14 金属平衡常数 —— 能否做跨配体族检验？")
    print("=" * 100)
    tg = list(csv.DictReader(io.open(
        os.path.join(P2, 'data/curated/turgeon_2023_table1_equilibrium_constants.csv'),
        encoding='utf-8-sig')))
    from collections import defaultdict
    by_ext = defaultdict(dict)
    for r in tg:
        try:
            v = float(r['reported_equilibrium_constant'])
        except ValueError:
            continue
        by_ext[r['extractant']][r['metal']] = v
    print("\n  %-16s %-6s %s" % ("萃取剂", "金属数", "log10(K) 范围"))
    for ext, d in by_ext.items():
        logs = [__import__('math').log10(v) for v in d.values() if v > 0]
        print("  %-16s %-6d %.2f – %.2f"
              % (ext, len(d), min(logs), max(logs)))

    LN = ['La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er',
          'Tm', 'Yb', 'Lu']
    common = [m for m in LN if all(m in d for d in by_ext.values())]
    print("\n  ⇒ 5 个萃取剂的共同金属：**%d 个** → %s" % (len(common), common))

    print("""
  **★★ 关键判断：这能否解决 G5 的「严格锁箱」？**

  **★ 表面上很有吸引力**：**5 个萃取剂 × 14 金属，同温度（25 °C）、同稀释剂（kerosene）**
  ⇒ 看起来像「4 个以上独立来源的不同配体族」。

  **★★ 但必须拒绝这个诱惑，三个理由**：
  **① 【同一个来源】**：5 个萃取剂全部来自 Turgeon 2023 的 **Table 1（同一篇论文、同一模型拟合）**
     ⇒ **这是 1 个来源，不是 5 个**（DEC-1138 的「同源不重复计数」）。
  **② 【是估计参数，不是原始数据】**：`data_status = reported_estimated_parameter`，
     **unit = as_defined_in_source_equilibrium_model`** ⇒
     **这些是作者【拟合出的平衡常数】，不是实测 D** ⇒ 不能当作独立观测。
  **③ 【配体族不全】**：D2EHPA / Cyanex 572 / Cyanex 272 / P507 / P507 dimer
     **全部是酸性磷系萃取剂** ⇒ **不是「不同配体族」，而是同一族的 5 个成员**。
""")

    # ---------- ④ 最终评估 ----------
    print("=" * 100)
    print("【4】PLAN U 2.0 对 1.0 判定的影响")
    print("=" * 100)
    print("""
  | 目标 | 1.0 状态 | 2.0 后是否改变 | 理由 |
  |---|---|---|---|
  | **G1 可信数据** | 达成 | **加强** | 新增 6 来源 / 196 行 curated，含 LOQ 元数据（Belfqueh）|
  | **G2 自洽平衡** | 达成 | **加强** | Baldwin 的水共萃取 + 外球硝酸根证据可约束 M2/M3 |
  | **G3 观测模型** | 达成 | **显著加强** | **Belfqueh 给了明确的 ICP-OES/ICP-MS LOQ** ⇒ 1.0 里 G3 的缺口被部分填补 |
  | **G4 UT07** | NOT_TESTED | **不改变** | 2.0 自己的审计也是 0 个确认 |
  | **G4 曲线形状** | 达成 | **可能加强** | 需 Baldwin SI Table S4（尚未获取）|
  | **G5 严格锁箱** | 不可行 | **仍不可行** | Turgeon 是同源估计参数；仍只有 2 个真正独立来源 |

  **★★ ⇒ 最重要的收获是 G3**：
  **PLAN U 1.0 我判 G3「达成」但注明「无正式 LOD/LOQ」。**
  **而 Belfqueh 2024 提供了【分析物特定的 ICP-OES/ICP-MS LOQ】** ⇒
  **这是 1.0 明确缺失、2.0 补上的东西。**
  **⇒ 需要把它纳入观测模型，而不是停留在「无 LOD」的旧表述。**
""")

    # ---------- 写评估 ----------
    os.makedirs('PLAN_U_2_0/assessment', exist_ok=True)
    fp = 'PLAN_U_2_0/assessment/P2_IMPACT_ASSESSMENT.md'
    with io.open(fp, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# PLAN U 2.0 对 1.0 判定的影响评估\n\n")
        W("**生成**：`scripts/pe_g205_p2_new_sources.py`\n")
        W("**包**：`PLAN_U_2_0_Evidence_Discovery_Package`（v0.1.0，33 文件，已解压至 `PLAN_U_2_0/`）\n\n---\n\n")
        W("## 一、新来源（6 个，本项目此前未使用）\n\n")
        W("| source_id | 年份 | 配体族 | 金属覆盖 | data_class |\n|---|---|---|---|---|\n")
        for r in reg:
            if r['source_id'] in new:
                W("| %s | %s | %s | %s | %s |\n"
                  % (r['source_id'], r['year'], r['ligand_family'],
                     r['metal_coverage'], r['data_class']))
        W("\n## 二、UT07：维持 NOT_TESTED（且有独立支持）\n\n")
        W("**PLAN U 2.0 自己的 7 条审计中，确认满足「独立单金属进料扰动」的：0 个。**\n\n")
        W("**这与 1.0 的判定完全一致。**\n\n")
        W("**2.0 还给出了更严格的「什么不算」清单**：\n\n")
        W("- 总 REE 进料一起缩放 —— 不够\n")
        W("- 变配体浓度 / 变 A/O / 变 pH·硝酸根 —— 不够\n")
        W("- 单金属饱和 —— 不够\n")
        W("- 模拟 Jacobian —— 不够\n")
        W("- 无平衡接触数据的工艺流表 —— 不够\n\n")
        W("**⇒ 这 7 条把本项目此前所有候选都排除了。**\n\n")
        W("## 三、Turgeon 2023 不能解决 G5（必须拒绝的诱惑）\n\n")
        W("**表面**：5 个萃取剂 × 14 金属，同温度、同稀释剂 ⇒ 看似「4+ 独立配体族」。\n\n")
        W("**但三理由否定**：\n\n")
        W("1. **同一个来源**：全部来自 Turgeon 2023 Table 1（同一篇、同一模型）⇒ **1 个来源，不是 5 个**\n")
        W("2. **是估计参数不是原始数据**：`data_status = reported_estimated_parameter` ⇒ 不是实测 D\n")
        W("3. **配体族不全**：D2EHPA / Cyanex 572 / 272 / P507 / P507 dimer **全部是酸性磷系** ⇒ 同一族\n\n")
        W("## 四、各目标的影响\n\n")
        W("| 目标 | 1.0 | 2.0 后 | 理由 |\n|---|---|---|---|\n")
        W("| G1 | 达成 | **加强** | 新增 6 来源 / 196 行 |\n")
        W("| G2 | 达成 | **加强** | Baldwin 水共萃取 + 外球证据约束 M2/M3 |\n")
        W("| **G3** | 达成（无 LOD）| **显著加强** | **Belfqueh 提供 ICP-OES/ICP-MS LOQ** |\n")
        W("| G4 UT07 | NOT_TESTED | **不变** | 2.0 审计也是 0 个确认 |\n")
        W("| G4 曲线形状 | 达成 | 可能加强 | 需 Baldwin SI S4（未获取）|\n")
        W("| G5 | 不可行 | **仍不可行** | Turgeon 同源；仍只有 2 个独立来源 |\n\n")
        W("## 五、结论\n\n")
        W("**2.0 的最大贡献在 G3**：1.0 判 G3「达成」但注明「无正式 LOD/LOQ」，\n")
        W("**而 Belfqueh 2024 提供了分析物特定的 LOQ ⇒ 这是 1.0 明确缺失、2.0 补上的。**\n\n")
        W("**但 2.0 没有改变 G4（UT07）与 G5 的判定** —— 而且它自己的审计也支持这个结论。\n")
    print("\n-> %s" % fp)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())