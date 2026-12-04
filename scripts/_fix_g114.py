import io

p = 'scripts/pe_g114_gergoric_matrix.py'
t = io.open(p, encoding='utf-8').read()

# 1) 修正二维交互的判读（数据是非单调 + 排序反转，不是「压缩」）
old = '''    print("\\n  ⇒ 随浓度升高，稀释剂间比值 %s"
          % ("**单调压缩** ⇒ **稀释剂维度的相对权重随浓度下降**"
             if dec else ("单调扩大" if inc else "非单调")))
    print("  ⇒ **%.2f× → %.2f×**（从 %.2f M 到 %.2f M）"
          % (ratios[0][1], ratios[-1][1], ratios[0][0], ratios[-1][0]))'''

new = '''    print("\\n  ⇒ 随浓度升高，稀释剂间比值 %s"
          % ("单调压缩" if dec else ("单调扩大" if inc else
                                     "**非单调**（既未压缩也未扩大）")))
    print("  ⇒ **%.2f× → %.2f×**（0.01 M → 0.40 M），"
          "**峰值 %.2f× 出现在 %.2f M**"
          % (ratios[0][1], ratios[-1][1],
             max(r for _, r in ratios),
             max(ratios, key=lambda z: z[1])[0]))

    # ★ 逐浓度检查「稀释剂排序是否反转」
    print("\\n  ★ 稀释剂排序是否随浓度反转：")
    order = []
    for ci in range(5):
        c = RAW['Solvent70'][ci][0]
        o = sorted(RAW, key=lambda d: -RAW[d][ci][1])
        order.append((c, o))
        print("     %.2f M：%s > %s" % (c, o[0], o[1]))
    rev = [(order[i][0], order[i + 1][0]) for i in range(len(order) - 1)
           if order[i][1] != order[i + 1][1]]
    print("     ⇒ 排序%s" % ("**发生反转**（反转处：%s）" % rev if rev else "不变"))'''

assert old in t
t = t.replace(old, new)

# 2) 修正结尾「判读」段里的预设结论
old2 = '''  · **稀释剂维度的效应随浓度压缩**：稀释剂间最大/最小比值从 **1.27×**（0.01 M）
    收敛到 **1.67×**…（见上表实测）；
  · **⇒ 两个维度的相对权重不是常数，而随另一维度改变** ——
    这正是 DEC-1120 从 van't Hoff 外推得到的**推论**，
    **在本数据源上获得【实测】支持**（每格带不确定度）。'''

new2 = '''  · **稀释剂维度的效应非单调**：稀释剂间最大/最小比值 **1.27× → 1.48× → 1.33×
    → 3.14× → 1.67×**（0.01→0.40 M），**峰值 3.14× 出现在 0.20 M**；
  · **★ 稀释剂排序在 0.05 M 处反转**：0.01 M 时 Solvent70(39.0) > Hexane(30.8)，
    **0.05 M 时 Hexane(9.2) > Solvent70(6.2)**；
  · **★ 且 Hexane 的 SF 本身非单调**（30.8 → 9.2 → 3.6 → 1.4 → **1.5**，末端回升）；
  · **⇒ 两个维度的相对权重不是常数，且其变化不是「单调压缩」而是「反转 + 尖峰」** ——
    这**比 DEC-1120 的 van't Hoff 推论更强**：本数据是**实测**（每格带不确定度）。'''

assert old2 in t
t = t.replace(old2, new2)

# 3) 同步修正 markdown 段
t = t.replace(
    '**② 稀释剂维度的效应随浓度改变** ⇒ **两个维度的相对权重不是常数** ——\n'
    '这正是 DEC-1120 从 van\'t Hoff 外推得到的**推论**，**在此获得实测支持（每格带不确定度）**。',
    '**② 稀释剂维度的效应非单调，且排序在 0.05 M 处反转**（Solvent70 vs Hexane）；\n'
    '**Hexane 的 SF 本身也非单调**（末端回升 1.4 → 1.5）\n'
    '⇒ **两个维度的相对权重不是常数，且变化形式是「反转 + 尖峰」而非单调压缩** ——\n'
    '**这比 DEC-1120 的 van\'t Hoff 推论更强：本数据是实测（每格带不确定度）**。')

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('判读已修正为与数据一致')