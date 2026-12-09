import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1104/1105**：**门禁 11 项检查的逐项负向测试完成** —— '
    '**方法**：对每项注入一个已知缺陷（删 DEC 行 / 删台账行 / 改版本号 / 抹最近 DEC / '
    '删假说条目 / 改计数 / 加不存在路径 / 抹 H13 / 抹 DEC-1016+1029），'
    '**断言必须 FAIL**；每项后立即恢复并校验字节一致，最后再跑全绿校验；',
    '>     **★ 结果**：**9 项可测全部正确阻断提交**；**2 项确认为非门禁·信息项**'
    '（台账撤销标记 / 判定表最新更新块，按设计只能 WARN，已在输出中显式标注）；'
    '过程中**修复 1 项「只 WARN 不阻断」缺陷**（判定表覆盖全部假说 → 已升级 FAIL）'
    '=> **11 项 = 9 项真门禁（全部通过负向测试）+ 2 项信息项**；',
    '>     **★ 三次自我纠错（DEC-1105）**：①DEC 行格式是 `| DEC-500 |`（无前导零）；'
    '②`\\bH13\\b` 因 CJK 算 `\\w` 只替换 4/6 处 ⇒ 改用 str.replace；'
    '③关键纪律检查读 DECISIONS.md 而我注入到 PLAN_C '
    '=> **负向测试失败时先怀疑测试本身，而不是被测对象**（DEC-1065 同族）；'
    '**若不纠错会误判「门禁有 2 项不可靠」**。',
]
if 'DEC-1104' not in t:
    m = re.search(r'^.*DEC-1103.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1105**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1104 %d；版本 %d' % (chk.count('DEC-1104'), chk.count('已到 **DEC-1105**')))