import io

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   - **DEC-1033**：**Ravi 2016 自己的 Table 1 是权威结构表**（印刷 p.33，给出 R¹/R²）；'
    '**并修正**本项目对 **DBD³DGA** 的 R¹/R² 顺序记录（实为 **Dodecyl | Butyl**，此前记反；'
    'δ、γ 不受影响）；另确认该文酸度范围 0.1–6 M HNO₃、0.1 M DGA/正十二烷、Am 与 Eu 各做、'
    '全部 duplicate',
]

anchor = ">   - **DEC-1032**：H01 的最终证据矩阵（4 条）+ 剩余缺口清单"
if anchor in t and 'DEC-1033' not in t:
    t = t.replace(anchor, anchor + "\n" + "\n".join(BLOCK), 1)
    print('inserted')
elif 'DEC-1033' in t:
    print('already present')
else:
    print('NO ANCHOR')
    raise SystemExit(1)

io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1033 出现 %d 次' % chk.count('DEC-1033'))
