import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   **★ 补充：PE-G30~G39 汇总（自检补记）**：',
    '>   - **DEC-1036**：**建立本项目的交叉引用一致性自检** `scripts/selfcheck.py`（10 项机械检查），',
    '>     **作为提交前的强制门禁**（任何 FAIL 必须修复后才允许提交）。',
    '>     动机：本日**连续三轮**出现「DECISIONS 已写入、但 PROJECT_STATE / 汇总报告未同步」的',
    '>     **静默失败**（锚点不匹配时脚本不报错也不插入，而我当时未验证插入是否生效）',
    '>   - **DEC-1037**：**自检抓出真实断链** —— DECISIONS.md 中 3 处引用指向 `outputs/c217/` 的 5 个文件，',
    '>     **但这些文件实际全部在 `outputs/c215_exec/`** ⇒ 目录写错导致全部断链（已修正）；',
    '>     另有 30 处初报缺失经逐一追查确认为**假阳性**（裸文件名 / 通配符 / 带 §节号的引用），',
    '>     自检规则已相应收紧。修正后 **PASS 10 / FAIL 0，315 条可机械判定的路径全部存在**',
    '>     ⇒ **★ 说明本项目此前一直存在未被发现的断链**',
]

if 'DEC-1036' not in t:
    # 用「H01 剩余缺口②已在数学上解决」这一句作为锚
    m = re.search(r'^.*H01 剩余缺口②已在数学上解决.*$', t, re.M)
    if m:
        t = t[:m.start()] + "\n".join(BLOCK) + "\n" + t[m.start():]
        print('inserted (before marker)')
    else:
        # 退而求其次：插到版本号行之前
        m2 = re.search(r'^.*已到 \*\*DEC-\d+\*\*.*$', t, re.M)
        if not m2:
            print('NO ANCHOR')
            raise SystemExit(1)
        t = t[:m2.start()] + "\n".join(BLOCK) + "\n" + t[m2.start():]
        print('inserted (before version)')
else:
    print('already present')

t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1037**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

chk = io.open(P, encoding='utf-8').read()
print('DEC-1036 %d；DEC-1037 %d；版本 DEC-1037 %d'
      % (chk.count('DEC-1036'), chk.count('DEC-1037'),
         chk.count('已到 **DEC-1037**')))
