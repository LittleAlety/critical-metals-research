import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   - **DEC-1058/1059**：**「重新定位」模式形式化并应用到剩余 4 个 PENDING**'
    '（H06/H16/H10/H13）—— 定位四元组（问什么/证据到哪/缺什么/定位类型）；'
    '**H06 → ⑤**（机理证据已在手，缺本项目条件下的复现）、'
    '**H16 → ⑤**（三组判据已在手，缺第二对同分异构体的逐元素交叉区间）、'
    '**H10 → ①**（内球水侧已排除，缺口仅剩「有机相总水」）、'
    '**H13 → ①**（「水相已被控制」已明确，缺口为「进料扫描 + 分相」）；',
    '>     **★ 累计效果**：8 个 PENDING 中 **5 个（H03、H04、H07、H06、H16）完成形态改变 + 缺口精确化**，'
    '2 个（H10、H13）确认为需新实验但缺口已收敛，1 个（H05）缺口已明确；'
    '**★ 终态总表已同步更新（281 行，新增「定位类型」节与 8 个 PENDING 的当前形态表）**。',
]

if 'DEC-1058' not in t:
    m = re.search(r'^.*DEC-1057.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')

t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1059**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1058 %d；DEC-1059 %d；版本 %d'
      % (chk.count('DEC-1058'), chk.count('DEC-1059'),
         chk.count('已到 **DEC-1059**')))
