import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1213/1214**：**★★★★★ 图例争议三检验裁决 + 队员反驳的价值** —— '
    '**争议**：figure-extractor 反驳「第 6 列 likely extra data」；我原只有单一理由（x 超界）怀疑是图例。'
    '**★ 三独立检验**：**A)** Nd 第 6 列 5 个 y = 66.9/85.2/101.5/118.9/136.2 与图例文字 '
    '65.2/82.5/99.9/117.2/134.5 **5/5 匹配，Δy≤2.7 px、顺序一致、间隔≈图例行距 17.3 px**；'
    '**B)** 第 6 列 x=490–491 同列，图例文字最左 x=507.5 ⇒ 标记在左侧 16 px；'
    '**C)** Nd 0.40M maxD=495 而第 6 列 D 跨 35.28…5.03e4（3 数量级、最小值低于低浓度）⇒ 物理不自洽；'
    '**决定性：Table 2 最大 TODGA=0.40 M，p6 的「0.1,1,…,6 M」是硝酸不是 TODGA** => **第 6 列是图例，须剔除**；',
    '>     **★★ 反驳的价值（修正 DEC-1204）**：**它反驳「是 extra data」逼我拿出 5/5 逐点匹配 + '
    '物理不自洽 + Table 2 上限三重硬证据**，把「单一理由的怀疑」升级为「三重证据的裁定」；'
    '**且它反驳对了部分**：**三 panel y 尺度不同正是我 0.402 漂移的第一来源**、其标定残差 <0.03 px；'
    '**⇒ 修正 DEC-1204（原暗示反驳是负面的）：反驳的价值不取决于它是否对，'
    '而取决于它是否【迫使对方把弱证据变成强证据】；此条同样适用于我复核队员时**。',
]
if 'DEC-1213' not in t:
    m = re.search(r'^.*DEC-1212.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1214**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1213 %d; version %d' % (chk.count('DEC-1213'), chk.count('已到 **DEC-1214**')))