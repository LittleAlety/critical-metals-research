import io

p = 'scripts/pe_g128_h10_h13_split.py'
t = io.open(p, encoding='utf-8').read()

old = """        if by:
            print("\\n     %-10s %12s %12s %12s" % ("[HNO3]/M", "D(LI)", "D(LII)", "LI/LII"))
            ratios = []
            for a in sorted(by):
                v = by[a]
                ks = sorted(v)
                if len(ks) >= 2:
                    r = v[ks[0]] / v[ks[1]]
                    ratios.append((a, r))
                    print("     %-10.1f %12.4g %12.4g %12.3f"
                          % (a, v[ks[0]], v[ks[1]], r))"""

new = """        # ★★ 关键口径修正：必须**固定配体浓度** L_M，否则会把 3 个浓度混在一起
        #    （本项目自己的条件是 L_M = 0.024 M ⇒ 取该值）
        L_FIX = 0.024
        byL = {}
        for r in rows:
            try:
                if abs(float(r['L_M']) - L_FIX) > 1e-9:
                    continue
                byL.setdefault(float(r['acid_M']), {})[r['ligand']] = float(r['D_Nd'])
            except (KeyError, ValueError):
                continue
        print("\\n     ★ 固定 L_M = %.3f M（本项目自身条件）；该浓度下 %d 个酸度点"
              % (L_FIX, len(byL)))
        if byL:
            print("     %-10s %12s %12s %12s" % ("[HNO3]/M", "D(LI)", "D(LII)", "LI/LII"))
            ratios = []
            for a in sorted(byL):
                v = byL[a]
                ks = sorted(v)
                if len(ks) >= 2:
                    r = v[ks[0]] / v[ks[1]]
                    ratios.append((a, r))
                    print("     %-10.1f %12.4g %12.4g %12.3f"
                          % (a, v[ks[0]], v[ks[1]], r))"""

assert old in t
t = t.replace(old, new, 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('已修正：固定 L_M = 0.024 M')