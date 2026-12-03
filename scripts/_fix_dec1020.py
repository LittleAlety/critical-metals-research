import io

p = 'scripts/_append_dec1020.py'
t = io.open(p, encoding='utf-8').read()

old = ('"**★ 检验结果（14 元素，3 M HNO₃，同批次同条件）**："\n'
       '           "**LI 优于 LII 的元素 = 14/14**（含 La/Ce 例外，见下）；"\n'
       '           "**SF_Lu/La：LI = 4825.5714 vs LII = 509.3684 ⇒ 比值 9.4736×**；"\n'
       '           "**轻稀土 La–Nd 的 D 比中位数 ≈ 0.71（LI 略低）**，"\n'
       '           "**重稀土 Gd–Lu 的 D 比中位数 ≈ 7.6（LI 显著高）** "')

new = ('"**★ 检验结果（14 元素，3 M HNO₃，同批次同条件）**："\n'
       '           "**LI 优于 LII 的元素 = 12/14**（仅 La 与 Ce 例外：La 0.7368、Ce 0.6509）；"\n'
       '           "**SF_Lu/La：LI = 4825.5714 vs LII = 509.3684 ⇒ 比值 9.4736×**；"\n'
       '           "**D 比 LI/LII**：Pr 1.4577、Nd 1.2239、Sm 4.1075、Eu 6.0903、Gd 12.1747、"\n'
       '           "Tb 4.9671、Dy 6.6282、Ho 6.4530、Er 9.0978、Tm 9.5535、Yb 5.7389、Lu 6.9806 "\n'
       '           "⇒ **除 La/Ce 外全部 > 1**；"\n'
       '           "**轻稀土段 La–Nd 的 D 比中位数 = 1.2239**（Pr–Nd 之间），"\n'
       '           "**重稀土段 Gd–Lu 的 D 比中位数 = 6.9806** "')

assert old in t, 'anchor not found'
t = t.replace(old, new)

old2 = ('"**★ 精确的表述**：**「均衡」提高的是「重端相对于轻端的富集」，"\n'
        '           "而不是「所有元素的 D」** —— La/Ce 上 LI 的 D 反而略低于 LII"\n'
        '           "（La 0.28 vs 0.38；Ce 1.51 vs 2.32），这与原文"')
new2 = ('"**★ 精确的表述**：**「均衡」提高的是「重端相对于轻端的富集」，"\n'
        '           "而不是「所有元素的 D」** —— **只有 La 与 Ce 上 LI 的 D 略低于 LII**"\n'
        '           "（La 0.28 vs 0.38；Ce 1.51 vs 2.32），**Pr 起 LI 全部更高**；"\n'
        '           "这与原文"')
assert old2 in t, 'anchor2 not found'
t = t.replace(old2, new2)

old3 = ('"★★ H01 由 PENDING 升为 SUPPORTED_WEAK；★ 精确表述：均衡提高的是"\n'
        '           "**重端相对轻端的富集**，不是所有元素的 D"')
new3 = ('"★★ H01 由 PENDING 升为 SUPPORTED_WEAK；★ 精确表述：均衡提高的是"\n'
        '           "**重端相对轻端的富集**，不是所有元素的 D（仅 La/Ce 例外）"')
assert old3 in t, 'anchor3 not found'
t = t.replace(old3, new3)

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
