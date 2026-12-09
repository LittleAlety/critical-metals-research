import io
import re

DECS = [
    ("DEC-1433",
     "【★★★★★★ ★★★ ★★ **U2.1.1 正式关闭：`PASS_WITH_PROCESS_DEFECT`，"
     "8/8 必需产物 + 10/10 追加产物全部存在**】 "
     "**★ 关闭时刻的实测数字**：**DEC 唯一编号 **1432**（DEC-1..1432）；"
     "台账唯一编号 **907**（C1..C907）、行数 **913**（含 **6 处冲突**）；MANIFEST 非空行 **2655**。**"
     "**★ 产物**：**§3.5 要求的 8 个 **8/8 存在**；追加的 10 个（含 `FROZEN_BASELINE.json`、"
     "`U2111_CONSOLIDATED_VERDICT.md`、`LEDGER_COLLISION_*`）**10/10 存在**。**"
     "**★★★ 已完成 7 项**：Git 基线审计、四处数字不一致修复、MANIFEST 逐项核对（2586 OK/0 MISSING，"
     "旧哈希保留）、文献索引 13 列（五状态互不派生已实测验证）、五维独立性框架（5/5 案例）、"
     "**发现 6 处台账编号冲突**、**建立冻结基线**。**"
     "**★★ 未完成 5 项（不隐瞒）**：①验收报告被覆盖（应改追加式）；②报告引用未实测数字"
     "（应要求一条命令可复现）；③6 处冲突仅止损未根治；④修订日志只记一次性快照；⑤台账无 `written_at` 字段。**"
     "**★ 关闭 ≠ 完美** —— **5 项未完成已全部列出。**",
     "outputs/u2111/U2111_FINAL_CLOSURE.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1434",
     "【★★★★★★ ★★★ **三次验收结论【并列保留】而非只留最后一个 —— "
     "「结论如何演变」本身就是证据**】 "
     "**★ 三个版本并列**："
     "**| 次序 | 篇幅 | 判定 | 关键数字 | 问题 |**"
     "**| 第 1 次 | 3,571 字符 | PASS（8 项全过）| DGDGA=UNCERTAIN | **已销毁，不可复核** |**"
     "**| 第 2 次 | 373 字符（现存）| FAIL | 1424/905/2648 正确 | **误把时间差当系统性偏差** |**"
     "**| 第 3 次（转述）| — | PASS | 称 DEC-999 / C-894 | **数字与实测不符** |**"
     "**★★★ ⇒ 保留的意义**：**「结论如何演变」本身是证据** —— "
     "**它证明的不是「最终哪个对」，而是「我们的验收机制会产出互相矛盾的结论」。**"
     "**★ 这与一般做法不同**：通常会把「最终结论」盖上旧的。**本轮相反：三次全留。**"
     "**⇒ 因为若只留最后一次，未来的人会以为「验收一次就 PASS」，"
     "而实际上【验收本身是最大的不确定源】。**",
     "outputs/u2111/U2111_FINAL_CLOSURE.md",
     "★★★★★★ 已记录（2026-12-07）"),
    ("DEC-1435",
     "【★★★★★★ ★★ **关闭文件提供【三步复现】，不需要读任何报告**】 "
     "**★ 三步（写进 `U2111_FINAL_CLOSURE.md`）**："
     "**① 核对基线**：`python -c \"... hashlib.sha256(open(k,'rb').read()).hexdigest()==v['sha256'] ...\"` "
     "（对着 `FROZEN_BASELINE.json`）；"
     "**② 重算 DEC 数**：`python -c \"import re;t=open('DECISIONS.md').read();"
     "print(len(set(re.findall(r'^\\|\\s*DEC-(\\d+)\\s*\\|',t,re.M))))\"`；"
     "**③ 检查编号冲突**：`python scripts/pe_g271_u2111_collision_audit.py`。**"
     "**★★ ⇒ 设计意图**：**「任何人不需要读 8 份报告，就能验证关键结论」** —— "
     "**这正是 §8.2（可复现性）要求的：输入、代码、参数、输出、日志。**"
     "**★ 而这三步【不依赖我写的任何叙述】** —— **只看文件与脚本。**",
     "outputs/u2111/U2111_FINAL_CLOSURE.md",
     "★★★★★★ 已记录（2026-12-07）"),
]

ROWS = [
    ("C908",
     "★★★ **U2.1.1 正式关闭 PASS_WITH_PROCESS_DEFECT：8/8 必需 + 10/10 追加产物全在** —— "
     "**关闭时刻实测：DEC 1432、台账 907/913（冲突 6）、MANIFEST 2655**；"
     "**已完成 7 项（Git 审计/四数字修复/MANIFEST 核对 2586OK/索引 13 列/五维 5-5/发现 6 处冲突/建冻结基线）；"
     "未完成 5 项（报告被覆盖、引用未实测数字、冲突仅止损、日志一次性快照、无 written_at）** ⇒ "
     "**关闭≠完美，5 项未完成全列出**",
     "DERIVED（正式关闭）",
     "outputs/u2111/U2111_FINAL_CLOSURE.md; DEC-1433",
     "★★★ 8/8+10/10"),
    ("C909",
     "★★★ **三次验收结论并列保留而非只留最后一个：「结论如何演变」本身是证据** —— "
     "**①3,571字符PASS(已销毁)②373字符FAIL(误判时间差)③转述PASS(数字错)** ⇒ "
     "**保留的意义：证明的不是「最终哪个对」，而是「我们的验收机制会产出互相矛盾的结论」** ⇒ "
     "**与通常做法相反（通常盖上旧的）——因为若只留最后一次，未来的人会以为「验收一次就 PASS」，"
     "而实际上验收本身是最大的不确定源**",
     "DERIVED（证据保留）",
     "outputs/u2111/U2111_FINAL_CLOSURE.md; DEC-1434",
     "★★★ 全留"),
    ("C910",
     "★★ **关闭文件提供三步复现，不需要读任何报告** —— "
     "**①核对基线（对 FROZEN_BASELINE.json 算 SHA256）②重算 DEC 数（正则+set）③检查编号冲突（跑脚本）** ⇒ "
     "**设计意图：任何人不需要读 8 份报告就能验证关键结论 ⇒ 不依赖我写的任何叙述，只看文件与脚本** ⇒ "
     "**正是 §8.2 可复现性要求的（输入/代码/参数/输出/日志）**",
     "DERIVED（可复现性）",
     "outputs/u2111/U2111_FINAL_CLOSURE.md; DEC-1435",
     "★★ 三步复现")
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

    ids = sorted(set(int(i) for i in re.findall(r'^\|\s*DEC-(\d+)\s*\|', txt, re.M)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    cids = sorted(set(int(m) for m in re.findall(r'^\| C(\d{3})', t2, re.M)))
    ctotal = len(re.findall(r'^\| C(\d{3})', t2, re.M))
    cgaps = [n for n in range(cids[0], cids[-1] + 1) if n not in cids]
    print("DEC: %d 条（DEC-%d..%d），缺号 %s"
          % (len(ids), ids[0], ids[-1], gaps if gaps else "无"))
    print("台账: 行数 %d / 唯一 %d（差 %d），C%d..C%d，缺号 %s"
          % (ctotal, len(cids), ctotal - len(cids), cids[0], cids[-1],
             cgaps if cgaps else "无"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())