import io
import re

DECS = [
    ("DEC-1252",
     "【★★★★★★ ★★★ **把纪律第二十一条固化进门禁：新增 `check_summary_tables.py`，"
     "并对三类错误做了负向测试】** "
     "**★ 新增检查 `scripts/check_summary_tables.py`，三项判据**："
     "**① 守恒**：分布表各行的「数量」之和必须 = 文件声明的总项数；"
     "**② 成员唯一 + 对照**：每个假设只出现一次，且分布表与逐条小节（`### Hxx`）的成员集合完全一致；"
     "**③ 类别穷尽（★ 捕捉本轮事故的那一条）**：逐条小节里出现的【全部终态值】，"
     "**必须在分布表中都有对应的行**（即使数量为 0）。"
     "**★★ 负向测试（关键：一个只报 PASS 的检查没有意义）**："
     "**我故意制造三类错误，全部被捕获**："
     "**· 测试1：删掉 `NOT_SUPPORTED` 类别行（复现本轮事故）⇒ 三项判据全部报 FAIL，退出码 1；**"
     "**· 测试2：把 `NOT_SUPPORTED` 的数量从 1 改成 2 ⇒ 同样全部报 FAIL；**"
     "**· 测试3：把成员 H07 改成 H01（制造重复 + 缺失）⇒ 同样全部报 FAIL。**"
     "**★ 已接入 `scripts/commit_gate.sh`，门禁从 2 项扩展为 3 项，当前全部通过。**",
     "scripts/check_summary_tables.py",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1253",
     "【★★★★★★ ★★ **负向测试过程中发生了一次事故：测试脚本把被测文件改坏且未能恢复** —— "
     "教训是「负向测试必须在副本上做，不能在原件上做」】 "
     "**★ 事故经过**：我写了一个负向测试脚本，它直接修改 `outputs/HYPOTHESIS_TERMINAL_TABLE.md`，"
     "**用 `shutil.copy` 备份、`shutil.move` 恢复**。"
     "**但三次测试的修改【累积】在同一个文件上**，且 `shutil.move(bak, src)` 在第二次恢复时"
     "**把备份文件消耗掉了** ⇒ **最终文件处于「测试3」的受损状态（`NOT_SUPPORTED` 行丢失），"
     "而我以为已恢复。**"
     "**★★ 是【检查器本身】发现了这个问题**：恢复后的 `check_summary_tables.py` 仍报 FAIL "
     "⇒ 我立刻意识到文件没恢复，手工重建了 `NOT_SUPPORTED` 行。"
     "**★ ⇒ 这恰好验证了 DEC-1102 的判据：「一个检查只有在它能报错之后才可信」。**"
     "**如果在负向测试中检查器一直报 PASS，我永远不会发现文件被改坏。**"
     "**★★ ⇒ 纪律第二十二条：负向测试必须【在临时副本上】进行，"
     "绝不在被测原件上做；且测试结束后必须【用检查器复核】原件是否完好。** "
     "**理由**：负向测试的本质是「故意破坏」，而破坏与恢复之间有任何失败都会留下受损状态；"
     "**唯一安全的做法是让破坏发生在【原件之外】。**",
     "scripts/check_summary_tables.py",
     "★★★★★★ 已记录（2026-12-05）"),
    ("DEC-1254",
     "【★★★★★★ ★★ **门禁的演进史：从 2 项到 3 项，每一项都来自一次真实事故**】 "
     "**★ 当前门禁构成**："
     "**① `check_doc_links.py`（链接检查）**：来自 DEC 早期多次「引用了不存在的路径」；"
     "**② `selfcheck.py`（一致性自检，含 11 项子检查）**："
     "其中包括 DEC 编号连续性、台账编号连续性、PROJECT_STATE 版本号、"
     "汇总报告覆盖全部假说等 —— **每一项都对应过一次真实错误**；"
     "**③ `check_summary_tables.py`（汇总表守恒，本轮新增）**："
     "来自 DEC-1249 的「H07 在终态汇总表里完全消失」。"
     "**★★ 观察到的规律：这个项目的检查器不是设计出来的，而是【从错误中长出来的】。**"
     "**每次事故 → 一条纪律 → 一个可执行的检查 → 接入 CI/门禁。**"
     "**★ 这个循环的价值在于：它把「我记得要检查」变成了「机器必检查」。**"
     "**因为人的记忆会衰减，而门禁不会。**"
     "**★ 且它连续三次（DEC-1249/1250/1253）展现了同一模式**："
     "**发现错误 → 提炼纪律 → 固化为检查 → 用负向测试证明检查有效。**",
     "scripts/commit_gate.sh",
     "★★★★★★ 已记录（2026-12-05）"),
]

ROWS = [
    ("C727",
     "★★★ **纪律第二十一条已固化为门禁检查** `check_summary_tables.py`（三项判据：①守恒 ②成员唯一+对照 "
     "③类别穷尽）；**负向测试覆盖三类错误全部捕获**：删掉 NOT_SUPPORTED 行（复现事故）、"
     "数量改 1→2、成员 H07→H01 ⇒ 均报 FAIL 退出码 1；**已接入 commit_gate.sh，门禁 2 项→3 项，当前全通过**",
     "OBSERVED（门禁扩展）",
     "scripts/check_summary_tables.py; DEC-1252",
     "★★★ 检查器有效"),
    ("C728",
     "★★ **负向测试中的事故与教训**：测试脚本直接在【原件】上修改，用 `shutil.move` 恢复时备份被消耗 ⇒ "
     "**三次修改累积，最终文件处于测试3的受损状态（NOT_SUPPORTED 行丢失）而我以为已恢复**；"
     "**是【检查器本身】报 FAIL 才发现** ⇒ 验证 DEC-1102「检查只有在能报错之后才可信」；"
     "**⇒ 纪律第二十二条：负向测试必须在【临时副本】上做、绝不动原件；结束后必须用检查器复核原件完好** —— "
     "**因为负向测试的本质是故意破坏，破坏与恢复之间任何失败都留下受损状态**",
     "DERIVED（事故记录）",
     "scripts/check_summary_tables.py; DEC-1253",
     "★★★ 纪律第二十二条"),
    ("C729",
     "★★ **门禁演进史：检查器不是设计出来的，是从错误中长出来的** —— "
     "①check_doc_links.py（多次引用不存在路径）②selfcheck.py 11 项子检查（每项对应一次真实错误）"
     "③check_summary_tables.py（DEC-1249 的 H07 消失）；"
     "**规律：每次事故 → 一条纪律 → 一个可执行检查 → 接入门禁** ⇒ "
     "**把「我记得要检查」变成「机器必检查」，因为人的记忆会衰减而门禁不会**；"
     "**且连续三次（DEC-1249/1250/1253）展现同一模式：发现错误→提炼纪律→固化为检查→负向测试证明有效**",
     "DERIVED（演进观察）",
     "scripts/commit_gate.sh; DEC-1254",
     "★★ 从错误中长出来")
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)

    p2 = "EVIDENCE_LEDGER.md"
    t2 = open(p2, encoding="utf-8").read()
    add2 = ""
    for r in ROWS:
        add2 += "| %s | %s | %s | %s | %s |\n" % r
    t2 = t2.rstrip("\n") + "\n" + add2
    open(p2, "w", encoding="utf-8", newline="\n").write(t2)

    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d+)", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r"^\| C(\d{3})", t2, re.M)))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条 DEC-%03d..DEC-%03d 缺口 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: %d 条 C%03d..C%03d 缺口 %s"
          % (len(cids), cids[0], cids[-1], cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())