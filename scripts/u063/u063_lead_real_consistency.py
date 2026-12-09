# -*- coding: utf-8 -*-
"""
u063_lead_real_consistency.py — 真实的元素/电荷守恒检验（读 REACTION_REGISTRY）
=====================================================================================
CALIBER_CARD
  C  Context      : Agent E 的 `CONSISTENCY_TESTS.csv` 有 24 条，但脚本只统计
                    行数，**不验证任何守恒**。★ 本脚本做真实验证：
                    读 `REACTION_REGISTRY.csv`，逐条检查左右两边
                    每个元素的原子数相等、净电荷相等。
                    ★ 若反应式无法解析，标 `UNPARSEABLE` 而非假装通过。
  A  Assumption   : 反应式写成 `a A + b B -> c C + d D` 形式。
  L. Limitation   : ①只能检查写出来的式子；②不检查热力学一致性（那是另一回事）。
  I  Input        : outputs/u063/REACTION_REGISTRY.csv
  B  Bounds       : 只写 outputs/u063/
  E  Expectation  : 逐条给出元素/电荷守恒判定，不可解析的明确标出。
  R  Reproduce    : python scripts/u063/u063_lead_real_consistency.py
"""
import csv
import io
import os
import re

OUT = os.path.join('outputs', 'u063')

# 常见元素符号（含稀土）
ELEMENTS = set("""H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni
Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr
Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th
Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr""".split())

# 电荷上标映射（常见写法）
CHARGE_MAP = {
    '³⁺': 3, '²⁺': 2, '⁺': 1, '⁴⁺': 4,
    '³⁻': -3, '²⁻': -2, '⁻': -1,
}

# ★ 泛元素符号：M = 任一稀土金属，Ln = 镧系。
#   它们不是具体元素，但在配平时应按「单一物种」计数。
GENERIC = {'M', 'Ln', 'RE'}


def _sub_digits(s):
    """把 Unicode 下标数字转成 ASCII（₂ → 2），否则 `H₂L₂` 会被解析成 H + L"""
    table = str.maketrans('₀₁₂₃₄₅₆₇₈₉', '0123456789')
    return s.translate(table)


def parse_side(side):
    """解析一侧，返回 {元素: 计数} 与净电荷"""
    side = _sub_digits(side)
    counts = {}
    charge = 0
    # 先处理电荷上标
    for sym, q in CHARGE_MAP.items():
        if sym in side:
            n = side.count(sym)
            charge += q * n
            side = side.replace(sym, '')
    # 处理 "3+" / "3-" 这种写法
    for m in re.finditer(r'(\d+)([+-])\b', side):
        val = int(m.group(1))
        charge += val if m.group(2) == '+' else -val
        side = side.replace(m.group(0), '')

    # 拆物种
    parts = re.split(r'\s*\+\s*', side)
    for part in parts:
        part = part.strip()
        if not part:
            continue
        # 取前导系数
        m = re.match(r'^(\d+(?:\.\d+)?)\s*(.*)$', part)
        if m:
            try:
                coeff = float(m.group(1))
            except ValueError:
                coeff = 1.0
            rest = m.group(2)
        else:
            coeff = 1.0
            rest = part
        # 去掉括号里的相标记，如 (org) (aq)
        rest = re.sub(r'\([^)]*\)', '', rest)
        # ★ 处理「系数+分子式」形式，如 `3NO3`、`2H2O`、`3/2 H2L2`
        #   把 `3NO3` 展开为 `NO3 NO3 NO3` 的等价计数
        for fm in re.finditer(r'(\d+)\s*([A-Z][A-Za-z0-9]*)', rest):
            mult = int(fm.group(1))
            frag = fm.group(2)
            for em in re.finditer(r'([A-Z][a-z]?)(\d*)', frag):
                el = em.group(1)
                if el not in ELEMENTS and el not in GENERIC:
                    continue
                n = int(em.group(2)) if em.group(2) else 1
                counts[el] = counts.get(el, 0.0) + coeff * mult * n
        # 若命中过「系数+分子式」，就不再按裸分子式重复计数
        had_mult = bool(re.search(r'\d+\s*[A-Z][A-Za-z0-9]*', rest))
        if had_mult:
            continue
        # 提取元素与下标
        for em in re.finditer(r'([A-Z][a-z]?)(\d*)', rest):
            el = em.group(1)
            # ★ 泛元素符号（M = 任一稀土金属，Ln 等同）也计入，
            #   但要单独标注，因为它不是具体元素。
            if el not in ELEMENTS and el not in GENERIC:
                continue
            n = int(em.group(2)) if em.group(2) else 1
            counts[el] = counts.get(el, 0.0) + coeff * n
    return counts, charge


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U063 Lead 真实一致性检验：元素与电荷守恒")
    print("=" * 100)

    src = os.path.join(OUT, 'REACTION_REGISTRY.csv')
    if not os.path.exists(src):
        print("  ★ REACTION_REGISTRY.csv 不存在")
        return 1

    rows = list(csv.DictReader(io.open(src, encoding='utf-8-sig')))
    print("  反应条目: %d" % len(rows))
    print("  列: %s" % list(rows[0].keys()))

    # 找反应式列（★ 优先精确匹配 equation，避免抓到 reaction_id）
    eq_col = None
    cols = list(rows[0].keys())
    for pref in ('reaction_equation', 'equation', 'reaction', 'stoichiometry'):
        for c in cols:
            if c and c.lower() == pref:
                eq_col = c
                break
        if eq_col:
            break
    if eq_col is None:
        for c in cols:
            if c and 'equation' in c.lower():
                eq_col = c
                break
    if eq_col is None:
        print("  ★ 找不到反应式列，可用列: %s" % cols)
        return 1
    print("  反应式列: `%s`" % eq_col)

    results = []
    print("\n" + "=" * 100)
    print("【逐条检验】")
    print("=" * 100)

    for i, r in enumerate(rows):
        rid = r.get('reaction_id') or r.get('id') or 'R%d' % (i + 1)
        eq = (r.get(eq_col) or '').strip()
        print("\n  [%s] %s" % (rid, eq[:90] if eq else '(空)'))

        if not eq:
            print("    ⇒ `NO_EQUATION`")
            results.append((rid, eq, 'NO_EQUATION', '', '', ''))
            continue

        # 拆分左右
        m = re.split(r'\s*(?:<=>|⇌|→|->|↔)\s*', eq)
        if len(m) != 2:
            print("    ⇒ `UNPARSEABLE`（无法找到唯一反应箭头）")
            results.append((rid, eq, 'UNPARSEABLE', '', '', ''))
            continue

        left, right = m
        lc, lq = parse_side(left)
        rc, rq = parse_side(right)

        all_el = sorted(set(lc) | set(rc))
        bad = []
        for el in all_el:
            a, b = lc.get(el, 0.0), rc.get(el, 0.0)
            if abs(a - b) > 1e-9:
                bad.append((el, a, b))

        charge_ok = abs(lq - rq) < 1e-9
        elem_ok = not bad

        print("    左: %s | 电荷 %+d" % (dict((k, v) for k, v in lc.items()), lq))
        print("    右: %s | 电荷 %+d" % (dict((k, v) for k, v in rc.items()), rq))
        if elem_ok:
            print("    元素守恒: ✅")
        else:
            print("    元素守恒: ❌ %s" % bad[:3])
        print("    电荷守恒: %s（左 %+d vs 右 %+d）"
              % ('✅' if charge_ok else '❌', lq, rq))

        status = ('PASS' if (elem_ok and charge_ok) else
                  ('ELEMENT_FAIL' if not elem_ok else 'CHARGE_FAIL'))
        results.append((rid, eq, status,
                        ';'.join('%s:%g/%g' % (e, a, b) for e, a, b in bad),
                        lq, rq))

    # ---------- 汇总 ----------
    print("\n" + "=" * 100)
    print("【汇总】")
    print("=" * 100)
    from collections import Counter
    cnt = Counter(r[2] for r in results)
    for k, v in sorted(cnt.items()):
        print("  %-16s %d" % (k, v))

    n_pass = cnt.get('PASS', 0)
    n_total = len(results)
    print("\n  ⇒ 通过 %d / %d" % (n_pass, n_total))

    unparseable = [r for r in results if r[2] in ('UNPARSEABLE', 'NO_EQUATION')]
    if unparseable:
        print("""
  **★ 有 %d 条无法自动解析。**
  **⇒ 这不是「通过」，也不是「失败」——是【无法判定】。**
  **⇒ 必须标 `UNPARSEABLE`，不能混进 PASS。**
""" % len(unparseable))

    # 写 CSV
    p = os.path.join(OUT, 'LEAD_REAL_CONSISTENCY.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['reaction_id', 'equation', 'status',
                    'element_mismatches', 'left_charge', 'right_charge'])
        for r in results:
            w.writerow(list(r))
    print("-> %s (%d rows)" % (p, len(results)))

    # Markdown
    md = os.path.join(OUT, 'LEAD_REAL_CONSISTENCY.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U063 真实一致性检验（元素/电荷守恒）\n\n")
        W("**生成**：`scripts/u063/u063_lead_real_consistency.py`\n\n")
        W("**背景**：Agent E 的脚本只统计 CSV 行数，不验证守恒。本脚本做真实验证。\n\n---\n\n")
        W("## 逐条结果\n\n")
        W("| 反应 | 判定 | 元素不符 | 左电荷 | 右电荷 |\n|---|---|---|---|---|\n")
        for rid, eq, st, bad, lq, rq in results:
            W("| `%s` | **%s** | %s | %s | %s |\n"
              % (rid, st, bad or '—', lq, rq))
        W("\n## 汇总\n\n")
        for k, v in sorted(cnt.items()):
            W("- **%s**: %d\n" % (k, v))
        W("\n**⇒ 通过 %d / %d**\n" % (n_pass, n_total))
        if unparseable:
            W("\n**★ %d 条无法自动解析 ⇒ 标 `UNPARSEABLE`，不混进 PASS。**\n"
              % len(unparseable))
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
