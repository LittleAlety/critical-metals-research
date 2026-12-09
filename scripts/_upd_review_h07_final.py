import io
import re

P = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
t = io.open(P, encoding='utf-8').read()

# 1) 标题与判定
t2 = re.sub(r'### H07 [^\n]*—— NOT_IDENTIFIABLE',
            '### H07 平台位置是否随取代基移动 —— PENDING（★ 形态改变）', t)
if t2 != t:
    print('title updated')
t = t2

# 2) 在 H07 条目末尾插入判定更新
m = re.search(r'### H07[^\n]*\n', t)
if m:
    start = m.end()
    nxt = t.find('\n### ', start)
    if nxt < 0:
        nxt = len(t)
    block = t[start:nxt]
    NEW = """
**★★★★ 2026-12-04 PE-G44：判定形态实质改变 —— 从「不可识别」到「已得否定结果，但单对不足以定论」**

**★ 匹配性已满足**：H07 的 `new_data_required` 是「matched full curves」，而本项目**已经具备**：
- **Lᴵ 与 Lᴵᴵ 是同分异构体对**（总组成同为 Me×2+Oct×2，仅两端分配方式不同；DEC-1018 确认）
- **同一课题组、同一条件**（3 M HNO₃ / 40-60 辛醇-煤油 / O:A=1:1 / [L]=0.024 M）
- **两图的酸度扫描点集一致**（0.5 / 1 / 2 / 3 / 4 / 6 M）

**★ 两条原文判据**

| 配体 | 原文 | 机理 |
|---|---|---|
| **Lᴵ**（Liu 2020）| 「D_Ln **increases firstly, then gradually declines**……the D_Ln value **saturates at higher HNO₃**」| 质量作用定律 + **NO₃⁻ 盐析** |
| **Lᴵᴵ**（Liu 2022）| 「D_Ln **increases and then slightly decreases**……**maximum value of D_Ln appears at about 3.0 M or 4.0 M HNO₃**」| 盐析 + **H⁺ 竞争** |

**⇒ 形状相同、机理同源、平台位置相同 ⇒ 在这一对配体上，平台未随取代基移动
⇒ H07 的原始命题得到否定结果。**

**★ 口径准确说明**：**Lᴵ 的曲线来自 Liu 2020**（Liu 2022 的 Table 1 中 Lᴵ 列标「Literature: 16」），
**Lᴵᴵ 的曲线来自 Liu 2022 的新测** ⇒ 同课题组同条件下的两条曲线，
**但严格说不是同一张实验表的两列**（DEC-921）。

**★ 四个剩余缺口**
1. **只有一对配体** ⇒ 不能排除「更大结构跨度上平台会移动」
2. **平台位置相同 ≠ 平台高度相同** ⇒ 需逐元素比较峰值 D（现有只有 3 M 一点）
3. **逐元素峰值酸度未做成可复算的数值表** ⇒ **判定等级为 L2**（印刷表格 + 原文判据）
4. **曲线各点误差棒未系统给出** ⇒ `new_data_required` 的「uncertainties」未完全满足

**★ 方法学决策（记录在案）**：本轮**放弃像素级提取路线**（Lᴵ 图图例行检测出 17 组而非 14 组、
Lᴵᴵ 图为 0 组），改用「印刷表格 + 原文判据 + 图面结构确认」判定
—— 理由是**像素提取的投入产出比已持续下降，而 H07 的问题并不依赖新的像素提取**。
"""
    if 'PE-G44' not in block:
        t = t[:nxt] + NEW + t[nxt:]
        print('H07 block updated')

io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('含 PE-G44:', 'PE-G44' in chk)
print('H07 标题:', re.search(r'### H07[^\n]*', chk).group(0))
