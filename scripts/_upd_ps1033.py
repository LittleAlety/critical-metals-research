import io

p = 'scripts/_upd_ps1033.py'
t = io.open(p, encoding='utf-8').read()
if 'NEW = """' in t:
    NEW_BLOCK = '''NEW = (
    ">   **★ 新纪律（DEC-1029）：表格中的「结构写法」只作线索；凡涉及结构唯一性的判断，"
    ">   **㊷ ★★★★ PE-G39：Ravi 2016 自己的 Table 1（权威）+ 「第三维度」发现（DEC-1033~1035）**。"
    ">   **★ Table 1 修正**：Ravi 2016 自己的结构表给出 R¹/R² —— "
    "**DBD³DGA 实为 R¹=Dodecyl、R²=Butyl**（本项目此前记反了；δ、γ 不受影响）。"
    ">   **★ 主效应分离检验**：在 **C32H98 同总组成子集**内，"
    "log10(D_Am) ~ [1, δ, γ] 的 **设计矩阵秩 = 3（满秩）⇒ δ 与 γ 的主效应可分离 ✓**；"
    "拟合 **−0.0906 − 0.7044·δ + 0.1118·γ** ⇒ **δ↑ ⇒ 绝对萃取变弱**。"
    ">   **★★ 但模型严重失配**：**TODGA 与 TEHDGA 的 (δ,γ) 同为 (0,0)，"
    "而 D_Am 相差 54.45×**（5.990 vs 0.110）⇒ 残差 **±0.868 log 单位**（全部点中最大）"
    ">   ⇒ **★ 「δ（碳数分配）+ γ（身份差异）」两维度不足以描述同总组成系列**；"
    ">   **缺失的第三维度是「基团的绝对属性（支化程度/位阻）」** —— "
    "它**不是「两臂之间」的差异**，而是分子整体的绝对属性"
    ">   ⇒ **★ 修正 DEC-1026 的「两维度」为「两相对维度（δ, γ）+ 一绝对维度（基团属性）」**。"
    ">   **★ ⇒ H01 剩余缺口②已在数学上解决**；更新后的缺口为："
    "①同介质 5 点 SF、②介质复现、**③ 新增：三维模型需更多点**。"
)
'''
    lines = t.split('\n')
    out = []
    skip = False
    for l in lines:
        if l.startswith('NEW = """') or l.startswith('NEW = ('):
            out.append(NEW_BLOCK.rstrip('\n'))
            skip = True
            continue
        if skip:
            if l.strip() in ('"""', ')'):
                skip = False
            continue
        out.append(l)
    t = '\n'.join(out)
    t = t.replace('("已到 **DEC-1032**", "已到 **DEC-1035**")',
                  '("已到 **DEC-1032**", "已到 **DEC-1035**")')
    t = t.replace('"2026-12-04 12:45 更新", "2026-12-04 13:10 更新"',
                  '"2026-12-04 12:45 更新", "2026-12-04 13:10 更新"')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
    print('rewritten')
else:
    print('already ok')
