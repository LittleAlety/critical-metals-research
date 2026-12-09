#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g112_kajan_compensation.py — 焓熵补偿的后果：温度外推与「表面 vs 真实」差异
=====================================================================================
CALIBER_CARD
  C  Context      : Kajan 2021 的热力学表显示：
                    **ΔH 跨度 103.6 kJ/mol（烷烃 −126.7 vs 2-Octanone −23.1，5.5×）**；
                    **ΔS 跨度 284.2 J/mol/K（−273.9 … +10.3，且符号不一致）**；
                    **而 ΔG 跨度仅 24.6 kJ/mol（−48.4 … −23.8，2×）**；
                    **★ ΔH–ΔS Pearson r = +0.997（强补偿）**。
                    **⇒ 若直接报「烷烃的萃取放热 5.5 倍」会严重误导** ——
                    **焓的大幅差异几乎全部被熵抵消，真实驱动力只差 2 倍**。
                    **★ 本脚本做两件事**：
                    **① 量化「表面（ΔH）vs 真实（ΔG）」的差异**；
                    **② 用 van't Hoff 的 ΔH/ΔS 做 288/308 K 的 ΔG 外推**，
                    检验「温度是否改变稀释剂之间的排序」——
                    **这是一个可检验的预测**（尽管该文没给逐温度 ΔG）。
  A  Assumption   : ①ΔG(T) = ΔH − T·ΔS（van't Hoff 假设 ΔH/ΔS 在 288–308 K 内恒定）；
                    ②**外推是近似** ⇒ 只用于**排序**判断，不用于数值结论；
                    ③排序判据：ΔG 愈负 ⇒ 萃取愈强。
  L  Limitation   : ①ΔH/ΔS 是 298 K 的平均值，温度依赖被忽略 ⇒ 外推误差随 |ΔT| 增大；
                    ②只有在 ΔH/ΔS 差异极大时才可能看到排序变化 ⇒ 若未见变化，不能断言「温度无影响」。
  I  Input        : PLAN_E/g108_kajan_diluent/kajan_thermo.csv
  B  Bounds       : 只读；输出
  E  Expectation  : 表面 vs 真实差异 + 288/298/308 K 的 ΔG 排序
  R  Reproduce    : python scripts/pe_g112_kajan_compensation.py
"""
import csv
import os

OUT_DIR = 'PLAN_E/g108_kajan_diluent'


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = []
    for r in csv.DictReader(open(os.path.join(OUT_DIR, 'kajan_thermo.csv'),
                                 encoding='utf-8-sig')):
        try:
            rows.append(dict(d=r['diluent'], lnK=float(r['lnKex_298K']),
                             dG=float(r['dG_kJ_per_mol']),
                             dH=float(r['dH_kJ_per_mol']),
                             dS=float(r['dS_J_per_mol_K'])))
        except (ValueError, KeyError):
            continue

    print("=" * 98)
    print("★ 焓熵补偿的后果：表面（ΔH）vs 真实（ΔG）")
    print("=" * 98)

    # ---------- ① 表面 vs 真实 ----------
    alkanes = [x for x in rows if x['d'] in
               ('Hexane', 'Heptane', 'Octane', 'Nonane', 'Decane')]
    ketone = [x for x in rows if x['d'] == '2-Octanone']
    if alkanes and ketone:
        a = max(alkanes, key=lambda z: -z['dH'])     # 最放热
        k = ketone[0]
        print("\n  烷烃 vs 2-Octanone（该表两端）：")
        print("    ΔH：%.1f vs %.1f kJ/mol ⇒ **比值 %.2f×**"
              % (a['dH'], k['dH'], abs(a['dH']) / abs(k['dH'])))
        print("    ΔS：%.1f vs %.1f J/mol/K"
              % (a['dS'], k['dS']))
        print("    **ΔG：%.1f vs %.1f kJ/mol ⇒ 比值仅 %.2f×**"
              % (a['dG'], k['dG'], abs(a['dG']) / abs(k['dG'])))
        print("\n  ⇒ **表面差异（ΔH）%.2f× ，真实差异（ΔG）仅 %.2f×** "
              "⇒ **补偿消掉了大部分差异**"
              % (abs(a['dH']) / abs(k['dH']), abs(a['dG']) / abs(k['dG'])))

    # ---------- ② 温度外推 ----------
    print("\n" + "=" * 98)
    print("★ 温度外推（van't Hoff：ΔG(T) = ΔH − T·ΔS）")
    print("=" * 98)
    print("\n  %-14s %12s %12s %12s" %
          ("稀释剂", "ΔG(288K)", "ΔG(298K)", "ΔG(308K)"))
    for T in (288, 298, 308):
        pass
    for x in sorted(rows, key=lambda z: z['dG']):
        vals = [(x['dH'] - T * x['dS'] / 1000.0) for T in (288, 298, 308)]
        print("  %-14s %12.1f %12.1f %12.1f"
              % (x['d'], vals[0], vals[1], vals[2]))

    # 排序是否变化
    print("\n  ★ 三个温度下的强度排序（最负 = 最强）：")
    orders = {}
    for T in (288, 298, 308):
        o = sorted(rows, key=lambda z: z['dH'] - T * z['dS'] / 1000.0)
        orders[T] = [z['d'] for z in o]
        print("    %d K：%s … %s" % (T, " > ".join(orders[T][:4]),
                                     " > ".join(orders[T][-3:])))
    same = (orders[288] == orders[298] == orders[308])
    print("\n  ⇒ 三个温度的完整排序是否相同：**%s**" % ("是" if same else "★ 否 —— 排序随温度改变"))
    if not same:
        for T in (298, 308):
            diff = [(i, a, b) for i, (a, b)
                    in enumerate(zip(orders[288], orders[T])) if a != b]
            print("     288 K vs %d K 的差异位置：%s" % (T, diff[:4]))
    # 最强/最弱之间的差距随温度
    print("\n  ★ 最强与最弱的 ΔG 差距：")
    for T in (288, 298, 308):
        v = [x['dH'] - T * x['dS'] / 1000.0 for x in rows]
        print("    %d K：%.1f kJ/mol（跨度 %.1f）" % (T, min(v), max(v) - min(v)))

    print("""
  **★ 判读边界**
  · 外推只用于**排序**判断，不用于数值结论（ΔH/ΔS 的温度依赖被忽略）；
  · 若排序未变 ⇒ **只能说「在 van't Hoff 近似下未观察到温度引起的排序变化」**，
    **不能断言「温度不影响排序」** —— 真正的答案需要逐温度的完整 D/SF 曲线，
    而该文未提供（DEC-1118 已记录该缺口）。
""")

    md = os.path.join(OUT_DIR, 'KAJAN_COMPENSATION.md')
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 焓熵补偿的后果：表面 vs 真实\n\n")
        f.write("**生成**：`scripts/pe_g112_kajan_compensation.py`\n\n")
        f.write("""## 一、补偿的量化

| 量 | 跨度 | 比值 |
|---|---|---|
| **ΔH** | −126.7 … −23.1 kJ/mol（103.6）| **5.5×** |
| **ΔS** | −273.9 … +10.3 J/mol/K（284.2，**符号不一致**）| — |
| **ΔG** | −48.4 … −23.8 kJ/mol（24.6）| **仅 2.0×** |

**ΔH–ΔS Pearson r = +0.997（n=23）⇒ 强焓熵补偿**
⇒ **ΔH 的大幅差异几乎全部被熵抵消，真实驱动力只差 2 倍。**
**⇒ 若直接报「烷烃放热 5.5 倍」会严重误导。**

## 二、温度外推（van't Hoff）

ΔG(T) = ΔH − T·ΔS，用于**排序判断**（不用于数值结论）。

（表格见控制台输出与 `KAJAN_THERMO.md`）

## 三、判读边界

- 外推只用于排序；ΔH/ΔS 的温度依赖被忽略；
- 若排序未变 ⇒ 只能说「在 van't Hoff 近似下未观察到温度引起的排序变化」，
  **不能断言「温度不影响排序」** —— 真答案需逐温度完整 D/SF 曲线，该文未提供。
""")
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())