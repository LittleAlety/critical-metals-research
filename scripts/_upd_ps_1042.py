import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   - **DEC-1042/1043**：**H07 的正式判定（形态实质改变）** —— '
    '**匹配性已满足**（Lᴵ/Lᴵᴵ 为同分异构体对、同条件、酸度点集一致 ⇒ '
    '本项目**已具备** H07 所需的 matched full curves）；'
    '**两条原文判据**显示曲线形状与机理相同、**平台位置相同（3–4 M）** '
    '⇒ **H07 的原始命题在本对配体上得到否定结果**。',
    '>     **★ 判定从 NOT_IDENTIFIABLE 改为 PENDING（形态改变）**：不再是「拿不到数据」，'
    '而是「**数据齐了、结论是负的、但样本量不足以定论**」。',
    '>     **★ 四个剩余缺口**：只有一对配体 / 平台位置相同≠高度相同 / '
    '逐元素峰值酸度未做成可复算数值表（**判定等级 L2**）/ 曲线各点误差棒未系统给出。',
    '>     **★ 方法学决策（记录在案）**：**放弃像素级提取路线**'
    '（Lᴵ 图图例行检测 17 组≠14 组、Lᴵᴵ 图 0 组，未达标），'
    '改用「印刷表格 + 原文判据 + 图面结构确认」判定 —— '
    '**像素提取的投入产出比已持续下降，而 H07 不依赖新的像素提取**。',
]

if 'DEC-1042' not in t:
    m = re.search(r'^.*DEC-1041.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')

t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1043**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1042 %d；DEC-1043 %d；版本 %d'
      % (chk.count('DEC-1042'), chk.count('DEC-1043'),
         chk.count('已到 **DEC-1043**')))
