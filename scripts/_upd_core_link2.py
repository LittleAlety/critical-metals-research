import io

P = 'outputs/CORE_FINDINGS.md'
t = io.open(P, encoding='utf-8').read()

OLD = ("**成果索引**：逐条证据见 `DECISIONS.md`（DEC-001..DEC-1038）与 "
       "`EVIDENCE_LEDGER.md`（C001..C517）；假说逐条见 "
       "`outputs/H01_H17_CONSOLIDATED_REVIEW.md`")

NEW = """**成果索引**

| 文件 | 内容 |
|---|---|
| `DECISIONS.md` | 逐条决策与证据链（DEC-001..DEC-1049）|
| `EVIDENCE_LEDGER.md` | 逐条台账（C001..C528）|
| `outputs/H01_H17_CONSOLIDATED_REVIEW.md` | 17 个假说的逐条详情 |
| **`outputs/HYPOTHESIS_TERMINAL_TABLE.md`** | **17 个假说的终态总表**（终态 / 依据 / 证据出处 / 缺什么 / 谁来做）|
| `scripts/selfcheck.py` + `scripts/commit_gate.sh` | 交叉引用一致性门禁（11 项检查，退出码判定）|"""

assert OLD in t, 'anchor not found'
t = t.replace(OLD, NEW, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('终态总表链接已加:', 'HYPOTHESIS_TERMINAL_TABLE.md' in chk)
print('行数:', len(chk.split('\n')))
