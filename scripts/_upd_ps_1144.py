import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1144~1146**：**★★★★★ H16 判定升级 PENDING -> SUPPORTED_WEAK（缺口完全闭合）** —— '
    '**★ 主数据集来源确认**：`li_lii_table1.csv` = **d1ra07020g**（*RSC Adv.* 2022，PMC8978646，gold OA）'
    'Table 1，**14/14 元素逐位相同**；**获取路径**：RSC Cloudflare 拦 + scihub captcha '
    '=> 由 OpenAlex 取 PMC 编号 => PMC 全文 HTML；'
    '**★ 口径事实**：该表 **Lᴵ 列是「Literature 16 Previous study」转抄（来自 Liu 2020）、'
    'Lᴵᴵ 列为新测** => **「Lᴵ vs Lᴵᴵ」的比较是跨研究比较**；',
    '>     **★★★ 缺口四项本来都已满足**（第三次「以为缺、其实已有」）：'
    '同分异构体对 ✓ / 同一介质 ✓ / **逐元素 14 个** ✓ / '
    '**误差棒 ✓（`li_lii_table1.csv` 本来就有 unc_LI 与 unc_LII 两列，'
    '我此前写「无误差棒」是没看自己的数据表）**；',
    '>     **★★ 实测交叉在 Ce–Pr**：La 0.737、Ce 0.651（Lᴵᴵ 更高）→ **Pr 1.458（Lᴵ 更高）**；'
    '**14/14 元素 |ΔD| 均超两侧不确定度之和**；Pr 处 2.93±0.02 vs 2.01±0.03'
    '（Δ=0.92 对不确定度和 0.05 => **超 18 倍**）=> 交叉不是噪声；'
    '**★ 第二对（α/β，6 元素）：3/6 有交叉、3/6 无** => '
    '**精化形式获支持：「交叉的存在性与位置都是『配体对 x 金属对』的联合属性」**；'
    '**只能是 WEAK**（仅两对独立对、Lᴵ 列跨研究转抄、α/β 只 6 元素 5 酸度点）；',
    '>     **★ 新分布：SUPPORTED_WEAK 6 / PARTIAL_DESCRIPTIVE 1 / NOT_SUPPORTED 1 / '
    'PENDING 5 / NOT_IDENTIFIABLE 4**。',
]
if 'DEC-1144' not in t:
    m = re.search(r'^.*DEC-1143.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1146**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1144 %d；版本 %d' % (chk.count('DEC-1144'), chk.count('已到 **DEC-1146**')))