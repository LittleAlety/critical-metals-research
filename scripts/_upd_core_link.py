import io
import re

# ---- 1) CORE_FINDINGS.md 增加配套交付物指引 ----
P = 'outputs/CORE_FINDINGS.md'
t = io.open(P, encoding='utf-8').read()
OLD = """**成果索引**：逐条证据见 `DECISIONS.md`（DEC-001..DEC-1038）与 "
      "`EVIDENCE_LEDGER.md`（C001..C517）；假说逐条见 "
      "`outputs/H01_H17_CONSOLIDATED_REVIEW.md`"""
NEW = """**成果索引**
| 文件 | 内容 |
|---|---|
| `DECISIONS.md` | 逐条决策与证据链（DEC-001..DEC-1049）|
| `EVIDENCE_LEDGER.md` | 逐条台账（C001..C528）|
| `outputs/H01_H17_CONSOLIDATED_REVIEW.md` | 17 个假说的逐条详情 |
| **`outputs/HYPOTHESIS_TERMINAL_TABLE.md`** | **17 个假说的终态总表**（终态 / 依据 / 证据出处 / 缺什么 / 谁来做）|
| `scripts/selfcheck.py` + `scripts/commit_gate.sh` | 交叉引用一致性门禁（11 项检查，退出码判定）|"""
if OLD in t:
    t = t.replace(OLD, NEW, 1)
    print('CORE_FINDINGS 索引已更新')
else:
    print('CORE_FINDINGS 锚点未找到')
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)

# ---- 2) PROJECT_STATE 补记 ----
P2 = 'PROJECT_STATE.md'
s = io.open(P2, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1048/1049**：**生成「假设完全结论」的可交付形态** —— '
    '`outputs/HYPOTHESIS_TERMINAL_TABLE.md`（17 个假说终态总表，254 行，每行 6 项：'
    '终态/判定依据/证据出处/还缺什么/谁能补上/不可识别成因）；',
    '>     **终态分布**：SUPPORTED_WEAK **3**（H01、H08、H15）、PARTIAL_DESCRIPTIVE **1**（H05）、'
    'PENDING **8**（H03、H04、H06、H07、H10、H13、H14、H16）、NOT_IDENTIFIABLE **5**'
    '（H02、H09、H11、H12、H17）；',
    '>     **★ 生成时内置两项自动校验并实际触发修正**：'
    '**① 引用可追溯性**（每行引用的台账/DEC 编号必须真实存在）✓；'
    '**② 定义单一来源**（17 条原始定义须与冻结登记表完全一致）'
    '**✘ 本轮不通过 —— 我硬编码的 6 条定义有漂移，其中 H07 被误贴成 H16 的定义** '
    '⇒ 已改为**以冻结登记表为唯一权威自动校正**，现通过；',
    '>     **★ 「假设完全结论」的正式定义**：17 个假说各自定位到可判定或结构性不可判定的终态 '
    '+ 隔离条件 + 缺口清单 + 可交付形态，**其中 4 个析出已成立的子命题**'
    '（H12 聚集与性能均非单调；H17 的 ①②；H15 三类改变是不同变量 + 非单调；'
    'H01 均衡 ⇒ 重端相对富集）；',
    '>     **★ 约束下可达边界**：文献可得 **9**（H01、H03、H04、H06、H07、H08、H14、H15、H16）、'
    '口径澄清 **1**（H05）、需新实验 **6**（H09、H10、H11、H12、H13、H17）',
]
if 'DEC-1048' not in s:
    m = re.search(r'^.*DEC-1047.*$', s, re.M)
    if m:
        s = s[:m.end()] + "\n" + "\n".join(BLOCK) + s[m.end():]
        print('PROJECT_STATE 已补记')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
s = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1049**', s)
io.open(P2, 'w', encoding='utf-8', newline='\n').write(s)
chk = io.open(P2, encoding='utf-8').read()
print('DEC-1048 %d；DEC-1049 %d；版本 %d'
      % (chk.count('DEC-1048'), chk.count('DEC-1049'),
         chk.count('已到 **DEC-1049**')))
