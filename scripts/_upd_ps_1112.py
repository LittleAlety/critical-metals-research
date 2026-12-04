import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1112~1114**：**★ 找到本项目第一个「只变一个维度」的隔离案例** —— '
    'Narita & Tanaka 2013（*Solv. Extr. Res. Dev. Jpn.* 20, 115-121，J-STAGE 开放获取）：'
    '**MODGA = DMDODGA = 本项目 LI**，0.1 M / 80% 正十二烷+20% 2-乙基己醇，'
    '**HNO3/HCl/H2SO4 各 0.1-7 M**，金属 **Nd 与 Dy**（正是本项目 SF(Nd/Dy) 的元素对）'
    '=> **只变酸根**（配体/稀释剂/[L]/酸度范围全部固定）'
    '=> **填补 DEC-1003/1010 的「维度隔离」空缺**；',
    '>     **★★ 酸根效应的方向（单维度归因成立）**：原文「almost 100% of Dy(III) is extracted」'
    '且 Nd「nearly 100% at 0.7 M」（HNO3）=> **0.7 M 以上 Dy 与 Nd 萃取率趋同 => Nd/Dy 分离变差**；'
    '而「separation of Nd(III) from Dy(III) is **effectively performed** at ~1 M HCl and ~1 M H2SO4」'
    '=> **仅换酸根就使可分离性从「几乎不可分」变为「可有效分离」** '
    '=> **「萃取能力更高」≠「分离能力更好」，二者可反向（单一维度驱动）** '
    '=> **为统一结论提供第一个「单变量」实例**；',
    '>     **★ 一次被主动放弃的定量提取（DEC-1114）**：三图均为矢量、刻度在文本层，'
    '但①标记被「填充+描边」成对绘制 => 重复计数；②全黑标记需按形状配对图例而未解 '
    '=> **停止微观提取**；**理由：印刷陈述已足以支撑结论方向，精确逐点数值非必要** '
    '=> **不为「更精确」牺牲「可靠」**（DEC-1043/1054 原则第三次应用；版面几何已留档可续做）。',
]
if 'DEC-1112' not in t:
    m = re.search(r'^.*DEC-1111.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1114**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1112 %d；版本 %d' % (chk.count('DEC-1112'), chk.count('已到 **DEC-1114**')))