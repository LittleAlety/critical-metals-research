import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1210~1212**：**★★★★★ U030 终于做通 —— 偏差 SD 从 0.402 降到 0.166** —— '
    '**三步修正链**：①figure-extractor 已按 DEC-1207 权威标定重算；'
    '**②但它仍未剔除图例**：88 行每金属 6 列，第 6 列 `ligand_M` = Nd 1.02–1.05 / Pr 0.99 / '
    'Dy 0.81–0.84 M（**超名义上限 0.40 M 达 2–2.6 倍**）；'
    '**③我按 `ligand_M>0.45` 剔除 15 点 ⇒ 保留 73 点**（Nd 25/Pr 23/Dy 25）；',
    '>     **★★ 结果**：偏差 SD 中位 **0.402（DEC-1205）→ 0.166（本轮）** ⇒ **可信（<0.3）**；'
    '逐稀释剂 SD：**Hexane 0.133 / Cyclohexanone 0.058 / Toluene 0.166 / Solvent 70 0.201 / '
    '1-Octanol 0.253**，全部 <0.3 ⇒ **稀释剂标签分配可信，U030 首次在正确标定下成立**；'
    '**可用数据 73 点**，Nd↔Dy 差值与 Table 2 独立 SF 一致 ⇒ 可用于 U032 拟合、UT03 峰值判定、'
    'UT06 逐稀释剂检验；**但标签是「SF 排序推断」非原文标注，下游必须声明**；',
    '>     **★★★ 方法学（纪律第十三条）**：U030 五轮 ①伪造→列恒等检测 ②35点字段缺失 '
    '③75点 ligand_M 全 0.1 + b=+0.71 偏置 ④88点三 panel 标定不同 + 第 6 列不明 → **读 PDF 文本层解决** '
    '⑤剔图例后 SD 0.166；**关键：35→75→88 点增加没解决问题，而「读文本层真实刻度 + 认出图例」'
    '一个动作让 SD 从 0.402 降到 0.166** ⇒ **任务反复失败时优先怀疑【判据本身】（标定/分列/'
    '哪些点算数据），而非增加样本或换方法**（同型：DEC-1156 先怀疑测试、DEC-1181 先读源码）'
    '=> **且这次是拿自己先前犯的错（DEC-1205 单一标定）当线索找到的**。',
]
if 'DEC-1210' not in t:
    m = re.search(r'^.*DEC-1209.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1212**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1210 %d; version %d' % (chk.count('DEC-1210'), chk.count('已到 **DEC-1212**')))