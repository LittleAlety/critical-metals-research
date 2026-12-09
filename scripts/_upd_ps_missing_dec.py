import io

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   **★ 补充：PE-G30~G39 中另行登记的 DEC（自检发现 PROJECT_STATE 曾漏记，此处补齐）**：',
    '>   - **DEC-1028**：Ravi 2016 的 4 配体组提供**两个可分离维度**（两臂是否等价 / 等价两臂的基团身份）；',
    '>     **DEHDODGA 是关键点**（两臂碳数相同但种类不同 ⇒ 把「分配」与「同臂内支化」分离）；',
    '>     跨体系方向一致（Ravi 2016 的 Am/D 与本项目的 Ln/SF ⇒ **真正独立复现**）',
    '>   - **DEC-1029**：**新纪律** —— 表格中的「结构写法」只作线索；凡涉及结构唯一性的判断',
    '>     必须回原始结构图/合成路线核验；若冲突以结构图为准并记录冲突（DEC-1016 的补充）',
    '>   - **DEC-1030**：Ravi 2016 **实际研究了 7 个配体**（本项目此前只记 5 个，**遗漏 THDGA、TDDGA**）；',
    '>     命名经**摘要 + 正文三处独立确认**',
    '>   - **DEC-1031**：**跨文献锚点** —— Ravi 2016 与 Stamberga 2020 测了同一个 TODGA 与同一个 TEHDGA，',
    '>     **两体系中 TODGA 均最高、TEHDGA 均最低 ⇒ 排序一致 ✓**',
    '>     ⇒ **一种新的外部验证形式：不要求同条件，只要求排序一致**',
    '>   - **DEC-1032**：H01 的最终证据矩阵（4 条）+ 剩余缺口清单',
]

anchor = ">   ⇒ **H01 剩余缺口②已在数学上解决**"
if anchor in t and 'DEC-1030' not in t:
    t = t.replace(anchor, "\n".join(BLOCK) + "\n" + anchor, 1)
    print('inserted')
elif 'DEC-1030' in t:
    print('already present')
else:
    print('NO ANCHOR')
    raise SystemExit(1)

io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
for d in (1028, 1029, 1030, 1031, 1032, 1033):
    print('  DEC-%d 出现 %d 次' % (d, chk.count('DEC-%d' % d)))
