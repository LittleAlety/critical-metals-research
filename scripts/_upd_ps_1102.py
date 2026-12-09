import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1102/1103**：**发现并修复门禁的假 PASS bug + H04 跨文档同步** —— '
    '**假 PASS**：汇总报告判定计数的逐行核对**从未执行**'
    '（正则匹配不了加粗的 `| **2** |`）=> 计数小节长期写 2/8/1/6 而实际 5/7/1/4，'
    '门禁却一直报「一致」；已修正正则 + 升级为 FAIL + **负向测试验证生效**'
    '（故意改 5->3 时门禁正确报 FAIL）'
    '=> **「检查通过」只在检查器被负向测试验证过之后才有意义**（其余 10 项待验证）；',
    '>     **H04 跨文档同步**：汇总报告标题改 SUPPORTED_WEAK + 补正文升级块'
    '（8 金属 D 序列 / C6 峰 / 与 SF 并列关系 / 四条边界 / 两处修正）；'
    '计数小节同步 **5 / 7 / 1 / 4**；'
    '**暴露盲区：门禁不检查「汇总报告状态 vs 判定表状态」的一致性**。',
]
if 'DEC-1102' not in t:
    m = re.search(r'^.*DEC-1101.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1103**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1102 %d；版本 %d' % (chk.count('DEC-1102'), chk.count('已到 **DEC-1103**')))