import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1124~1126**：**★★★ 补全 Gergoric 完整 5x5 矩阵 => 发现【整体排序重排】** —— '
    '**0.01 M**：Solvent70(39.0) > Hexane(30.8) > 1-Octanol(30.0) > Cyclohexanone(14.4) > Toluene(14.0)；'
    '**0.05 M**：**Toluene(18.4) > Cyclohexanone(11.8) > 1-Octanol(11.7) > Hexane(9.2) > Solvent70(6.2)** '
    '=> **Solvent70 第1->第5、Toluene 第5->第1**；'
    '排名轨迹 Solvent70 **[1,5,3,2,1]**、Toluene **[5,1,1,1,3]**；'
    '**5 个稀释剂中 3 个自身非单调**（Hexane 末端回升、Cyclohexanone 回升、Toluene 峰值@0.05 M）；',
    '>     **★★★ 反转的统计检验**：40 个「浓度对 x 稀释剂对」比较中 **17 个反转（42%）**，'
    '**其中 9 个两侧幅度均超过不确定度之和**；'
    '**最强者：Solvent70 在 0.01 M 优于全部其余四个、在 0.05 M 劣于全部四个** '
    '（四处同时反转且全超不确定度）=> **一对一阶维度的整体否定，非局部扰动** '
    '=> **★ 这是统一结论「维度间交互」最强的单条证据**；',
    '>     **★ 方法学（DEC-1126）**：**「矩阵的完整性」本身影响结论强度** —— '
    '只提取 2 列时看到「两对交换 + 尖峰」，补齐 5 列后看到「整体重排」'
    '=> **凡「排序/反转」类结论必须确认矩阵完整覆盖该维度全部取值**；'
    '**只覆盖部分取值时，结论只能表述为「在已覆盖的取值上……」**。',
]
if 'DEC-1124' not in t:
    m = re.search(r'^.*DEC-1123.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1126**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1124 %d；版本 %d' % (chk.count('DEC-1124'), chk.count('已到 **DEC-1126**')))