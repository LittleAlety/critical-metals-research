import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1135~1137**：**★★★ H14 彻查的三个结果：术语冲突 + QC 覆盖不足 + 偏差方向逐对相反** —— '
    '**① 术语冲突**：本项目有「**可检出下限 MDE**」（PREREGISTRATION_C218：|Δlogα| ≥ 0.05，'
    '统计设计的最小可检效应，无量纲），**但没有仪器「检测限 LOD」的数值**（浓度单位）'
    '=> **二者正交、不可互替** => **H14 需要 LOD，MDE 不能回答**（已彻查 1735 个文本文件）；',
    '>     **② 找到真 LOD 锚点并算出系统性缺口**：`BLINDING_PLAN.md` §4.2 —— 空白 `< 3xLOD`、'
    '低浓度 QC **1 mM ±10%** => **LOD ≪ 1 mM**；用 C_feed = 3 mM 算出 '
    '**12/14 个点的 C_aq < 1 mM**（Dy 13.4 µM -> Lu 2.2 µM），**13/14 点至少一相 < 1 mM** '
    '=> **QC 的 ±10% 只覆盖 14% 的点** => **数据质量的系统性问题**；',
    '>     **③ 偏差方向按代数算（曾写反，DEC-1072 场景再现）**：D = C_org/C_aq => '
    '**高 D 端 C_aq 被托高 => D 被低估**；**低 D 端 C_org 被托高 => D 被高估** => 两端相反；'
    '=> **SF(Lu/La)=4826 若 Lu 端被低估则【保守】；SF(Nd/Dy)=9.47x 若 Dy 端被低估则【乐观】** '
    '=> **SF 极值不能一律视为乐观或保守，须逐对分析**；'
    '**教训：凡「偏差方向」必须写代数再定符号**。',
]
if 'DEC-1135' not in t:
    m = re.search(r'^.*DEC-1134.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1137**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1135 %d；版本 %d' % (chk.count('DEC-1135'), chk.count('已到 **DEC-1137**')))