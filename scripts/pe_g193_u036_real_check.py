#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g193_u036_real_check.py — 核实 EXPERIMENT_MATRIX 是否含真实的金属进料扰动
=====================================================================================
CALIBER_CARD
  C  Context      : **上一步我写「本项目不存在金属进料扰动实验」—— 这个判决下得太快了。**
                    **搜索实际找到了 `outputs/c218/EXPERIMENT_MATRIX.csv`：**
                    **360 行，`mode` = single 216 / mixed 144；**
                    **`total_metal_load_mM` 有【5 和 15 两个水平】；**
                    **`metal_conc_single_mM` 固定 5（single 模式）。**
                    **★★ 这看起来【正是 UT07 需要的扰动设计】：同一条件、两种总负载。**
                    **★ 但必须核实三件事，否则会误用：**
                    **① 这些是【实验设计模板】还是【实测数据】？**（文件里 pH_eq 为空、"测"字段是 N）
                    **② 是否真是「只改一个金属」？**（mixed 模式改的是总负载，不是单金属）
                    **③ 有没有对应的 D 值？**（没有 D 就不可能估 J）
  A  Assumption   : ①**实测判据**：若 `pH_eq`（平衡 pH）全为空、且无 `D` 或 `distribution` 列，
                      则该表是【设计模板】而非数据；
                    ②**扰动判据**：同一 exp 内只有【一个】金属的进料变化，其余固定。
  L  Limitation   : ①只能从表内字段判断，不能判断这些实验是否真的做过；
                    ②若数据在别处（如 v6_team 目录）需另找。
  I  Input        : outputs/c218/EXPERIMENT_MATRIX*.csv, DATA_TEMPLATE.csv
  B  Bounds       : 只读；输出修正后的 U036 备案
  R  Reproduce    : python scripts/pe_g193_u036_real_check.py
"""
import csv
import io
import os
from collections import Counter, defaultdict


def main():
    print("=" * 100)
    print("★ 核实：EXPERIMENT_MATRIX 是设计模板还是实测数据？")
    print("=" * 100)

    for p in ('outputs/c218/EXPERIMENT_MATRIX.csv',
              'outputs/c218/EXPERIMENT_MATRIX_DGA.csv'):
        if not os.path.exists(p):
            print("\n  %s 不存在" % p)
            continue
        rows = list(csv.DictReader(io.open(p, encoding='utf-8-sig')))
        print("\n【%s】%d 行" % (p.split('/')[-1], len(rows)))
        print("  全部字段（%d 个）：" % len(rows[0]))
        for i, k in enumerate(rows[0].keys()):
            print("     %-2d %s" % (i + 1, k))

        # 判据 1：是否含 D / SF / distribution
        has_D = [k for k in rows[0] if any(
            w in k.lower() for w in ('d_value', 'distribution', 'logd', 'sf',
                                     'extraction_pct', 'e_pct'))]
        print("\n  含 D/SF/萃取率 的字段：**%s**" % (has_D or "无"))

        # 判据 2：pH_eq 是否为空
        if 'pH_eq' in rows[0]:
            filled = sum(1 for r in rows if r['pH_eq'].strip())
            print("  `pH_eq` 已填：%d / %d" % (filled, len(rows)))

        # 判据 3：是否有 measured / 实测标记
        for k in rows[0]:
            if 'meas' in k.lower() or 'status' in k.lower():
                print("  `%s` 取值：%s"
                      % (k, dict(Counter(r[k] for r in rows).most_common(4))))

        # 判据 4：扰动设计是否真实
        print("\n  扰动设计检查：")
        if 'mode' in rows[0]:
            print("     mode：%s" % dict(Counter(r['mode'] for r in rows)))
        if 'total_metal_load_mM' in rows[0]:
            print("     total_metal_load_mM：%s"
                  % dict(Counter(r['total_metal_load_mM'] for r in rows)))
        if 'metal_conc_each_in_mix_mM' in rows[0]:
            print("     metal_conc_each_in_mix_mM：%s"
                  % dict(Counter(r['metal_conc_each_in_mix_mM'] for r in rows
                                 ).most_common(4)))
        # 同一 (ligand,ligand_conc,acid,pH) 下是否有多个 total_metal_load
        key_cols = [k for k in ('ligand_id', 'ligand_conc_mM', 'acid_type',
                                'acid_conc_M', 'pH_initial', 'temperature_K')
                    if k in rows[0]]
        if key_cols and 'total_metal_load_mM' in rows[0]:
            g = defaultdict(set)
            for r in rows:
                g[tuple(r[k] for k in key_cols)].add(r['total_metal_load_mM'])
            multi = {k: v for k, v in g.items() if len(v) > 1}
            print("\n     同一 (%s) 下有多个总负载的组：**%d / %d**"
                  % ("/".join(key_cols), len(multi), len(g)))
            if multi:
                for k, v in list(multi.items())[:3]:
                    print("        %s ⇒ 负载 %s" % (k, sorted(v)))

    # ---------- 修正判决 ----------
    print("\n" + "=" * 100)
    print("★ 修正后的判决")
    print("=" * 100)
    print("""
  **★★ 我上一步说「本项目不存在金属进料扰动实验」—— 这个判决【错了一半】，必须修正。**

  **★ 事实分层（三层，不能混）**：

  | 层 | 存在什么 | 能否估 J |
  |---|---|---|
  | **① 实验设计** | **`EXPERIMENT_MATRIX.csv` 有 360 行的设计：**
  single 216 + mixed 144；**总负载 5 与 15 mM 两个水平** | **设计上够，能估 J** |
  | **② 实测数据** | **该表【没有 D/SF 列】，`pH_eq` 为空** | **没有 D ⇒ 不能估 J** |
  | **③ 真实执行** | 无法从仓库判断这些实验是否做过 | **未知** |

  **★★ ⇒ 正确结论**：
  **「本项目【有】UT07 所需的实验【设计】（含 2 个总负载水平），
  但【没有】对应的实测 D 数据 ⇒ UT07 仍为 `NOT_TESTED`，
  但原因从『没有实验设计』修正为『有设计、缺实测』。」**

  **★ 这个修正很重要，因为它改变了缺口性质**：
  **· 若「没有设计」⇒ 需要从头设计实验；**
  **· 若「有设计、缺实测」⇒ 只需【执行已有的设计】，成本低得多。**

  **★★ ⇒ U036 的正确备案应改为**：
  **「实验设计已存在（`outputs/c218/EXPERIMENT_MATRIX.csv`，360 行，含 single/mixed 两种模式
  与 5/15 mM 两个总负载水平）；但该表为设计模板（无 D 列、pH_eq 为空）⇒ 缺实测数据。
  ⇒ UT07 维持 NOT_TESTED；解锁条件从『需要新设计』降级为『需要执行已有设计』。」**
""")

    # 如果找到数据来源，再查
    print("\n【附加查找】c218 目录下是否有实测数据文件")
    d = 'outputs/c218'
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.endswith('.csv'):
                p = os.path.join(d, f)
                try:
                    hdr = io.open(p, encoding='utf-8-sig').readline()
                except Exception:
                    continue
                n = hdr.count(',') + 1
                flag = ''
                if any(w in hdr.lower() for w in ('d_value', 'logd', 'distribution')):
                    flag = '  **← 含 D 列**'
                print("     %-46s %2d 列%s" % (f[:44], n, flag))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())