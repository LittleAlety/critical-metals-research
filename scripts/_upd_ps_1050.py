import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   - **DEC-1050/1051**：**H14 的两个缺口分别收敛与排除** —— '
    '**① 检测限**：仓库检索（1493 文件）确认**本项目 D 数据不含检出限标记**'
    '（D01 审计明载「无 `<` 或 `n.d.` 记法 ⇒ 无法识别删失行……被当作点值记录」，'
    '并称其为「本数据集最重要的质量风险」）；**方向性论证**：D = C_org/C_aq，'
    'C_aq 接近 DL ⇒ **D 被低估 ⇒ SF 被低估而非高估** '
    '⇒ **★ DL 伪影的方向与 H14 担心的「表观高选择性」相反，不可能是 9.4736× 的来源**；'
    '唯一敏感点为**分母端 La**（D_La = 0.28/0.38），'
    '而 **Stamberga 独立体系对同一配体测得 D_La = 4.13（同数量级）⇒ 风险低** '
    '⇒ **缺口实质收敛**；**② 三相**：已被 Liu 2022 原文「全程未观察到三相」**直接排除**。',
    '>     **★ 普适纪律（DEC-1051）**：对以 D/logD 为标签的模型，'
    '必须先标删失、对无标记极低端值做删失检查、并在结论中写出低端是否接近 DL 及其方向影响；'
    '**本项目核心结论（9.4736×）的分子端为高 D 端 ⇒ 不受 DL 影响**。',
]

if 'DEC-1050' not in t:
    m = re.search(r'^.*DEC-1049.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')

t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1051**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1050 %d；DEC-1051 %d；版本 %d'
      % (chk.count('DEC-1050'), chk.count('DEC-1051'),
         chk.count('已到 **DEC-1051**')))
