import io

p = 'scripts/_upd_ps1030.py'
t = io.open(p, encoding='utf-8').read()

NEW_BLOCK = '''NEW = (
    ">   **★ 新纪律（DEC-1029）：表格中的「结构写法」只作线索；凡涉及结构唯一性的判断，"
    ">   **㊶ ★★★★ PE-G36~G38：Ravi 2016 的 7 配体、5 点同组成序列、跨文献锚点（DEC-1030~1032）**。"
    ">   **★ 命名核实（DEC-1029 纪律）**：Ravi 2016 的完整命名在**摘要 + 正文三处独立确认**；"
    ">   **★ 该文实际研究了 7 个配体**（本项目此前只记 5 个，**遗漏 THDGA 与 TDDGA**）。"
    ">   **★ 5 点「同总组成 C32H98、不同分配」序列**（原文自述「these DGAs are **structural"
    ">   isomers**, having the same carbon to oxygen ratio」）："
    ">   **TODGA** δ=0 γ=0、**TEHDGA** δ=0 γ=0、**DEHDODGA** δ=0 γ=1、"
    ">   **D²DHDGA** δ=0.25 γ=1、**DBD³DGA** δ=0.50 γ=1"
    ">   ⇒ **δ×γ 二维平面被良好覆盖** ⇒ 可用于分离「分配」与「身份」两维度。"
    ">   **★ 跨文献锚点**：**Ravi 2016 与 Stamberga 2020 测了同一个 TODGA 与同一个 TEHDGA**"
    ">   ⇒ **TODGA 两体系均最高（5.99 / 90）、TEHDGA 均最低（0.11 / 2）⇒ 排序一致 ✓**"
    ">   ⇒ **一种新的外部验证形式：不要求同条件，只要求排序一致**。"
    ">   **★ H01 的证据矩阵补全至 4 条**（本项目同组成对 / Stamberga 独立体系 /"
    ">   Ravi 5 点序列 / 跨文献锚点）**全部同向** ⇒ **维持 SUPPORTED_WEAK**；"
    ">   **剩余缺口**：同介质 5 点 SF、δ 与 γ 主效应分离、介质复现。"
)
'''

lines = t.split('\n')
out = []
skip = False
for i, l in enumerate(lines):
    if l.startswith('NEW = (') or l.startswith('NEW = """'):
        out.append(NEW_BLOCK.rstrip('\n'))
        skip = True
        continue
    if skip:
        if l.strip() in (')', '"""'):
            skip = False
        continue
    out.append(l)
io.open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print('rewritten')
