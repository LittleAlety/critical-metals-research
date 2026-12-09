import io

p = 'scripts/pe_g59_h06_quant.py'
t = io.open(p, encoding='utf-8').read()

old = """        delta_h = d['n'] * d['free'] - d['bound']
        calc = delta_h * HARTREE_TO_KJ
        diff = calc - d['preorg']
        ok = abs(diff) <= 3.0          # 印刷 E 3 位小数 ⇒ ±0.001 a.u.×n×2625 ≈ ±8
        ok_all = ok_all and ok
        print("  %-4s n=%d  E_free=%12.3f  E_bound=%12.3f" %
              (el, d['n'], d['free'], d['bound']))
        print("       ΔE = %.6f a.u. ⇒ %.3f kJ/mol ；印刷值 %.3f kJ/mol ；"
              "差 %+.3f %s" %
              (delta_h, calc, d['preorg'], diff, "✓" if ok else "✘"))"""

new = """        # ★ 正确的符号：E(配合物中的配体) − n×E(自由配体) ⇒ 为正
        delta_h = d['bound'] - d['n'] * d['free']
        calc = delta_h * HARTREE_TO_KJ
        diff = calc - d['preorg']
        # 容差：E 列只印到 3 位小数 ⇒ ±0.0005 a.u. × n(3) × 2625.5 ≈ ±3.94 kJ/mol
        ok = abs(diff) <= 4.0
        ok_all = ok_all and ok
        print("  %-4s n=%d  E_free=%12.3f  E_bound=%12.3f" %
              (el, d['n'], d['free'], d['bound']))
        print("       ΔE = E_bound − n·E_free = %.6f a.u. ⇒ %.3f kJ/mol ；"
              "印刷值 %.3f ；差 %+.3f %s" %
              (delta_h, calc, d['preorg'], diff, "✓" if ok else "✘"))"""

assert old in t
t = t.replace(old, new)

# md 段的反算也修正
old2 = """        for el in ('La', 'Eu', 'Yb'):
            d = data[el]
            dh = d['n'] * d['free'] - d['bound']
            calc = dh * HARTREE_TO_KJ"""
new2 = """        for el in ('La', 'Eu', 'Yb'):
            d = data[el]
            dh = d['bound'] - d['n'] * d['free']
            calc = dh * HARTREE_TO_KJ"""
assert old2 in t
t = t.replace(old2, new2)

t = t.replace("f.write(\"**反算自校验**：`preorg_energy = n×E(free) − E(ligands in complex)`\\n\\n\")",
              "f.write(\"**反算自校验**：`preorg_energy = E(ligands in complex) − n×E(free)`"
              "（1 hartree = 2625.4996 kJ/mol；容差 ±4 kJ/mol，"
              "源自 E 列只印 3 位小数）\\n\\n\")")
t = t.replace('f.write("| 金属 | n | E_free (a.u.) | E_bound (a.u.) | ΔE (a.u.) | 反算 (kJ/mol) | 印刷值 | 差 |\\n")',
              'f.write("| 金属 | n | E_free (a.u.) | E_bound (a.u.) | ΔE = E_bound − n·E_free (a.u.) '
              '| 反算 (kJ/mol) | 印刷值 | 差 |\\n")')

# CALIBER_CARD 里的公式也改
t = t.replace("②**反算假设**：`preorg_energy = n×E(free) − E(ligands in complex)`，",
              "②**反算假设**：`preorg_energy = E(ligands in complex) − n×E(free)`，")

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
