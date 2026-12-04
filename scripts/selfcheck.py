#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
selfcheck.py — 本项目**交叉引用一致性自检**
=====================================================================================
CALIBER_CARD
  C  Context      : 本项目在 2026-12-04 连续三轮出现「**记录已写入 DECISIONS，但
                    PROJECT_STATE / 汇总报告未同步**」的静默失败（脚本不报错但锚点
                    未命中），另有六次「结构判断用近似规则导致错误」。
                    **⇒ 本脚本把「记录之间是否一致」变成**可自动检查**的事项**，
                    使「记录了但没同步」这类问题**在提交前暴露**。
  A  Assumption   : ①检查项均为**可机械判定**的（编号连续、计数一致、条目对应、链接存在）；
                    ②不检查语义正确性（那仍靠评审与自校验）；
                    ③**任何 FAIL 都必须修复后才允许提交**。
  L  Limitation   : ①文本匹配的假阴性（表述差异导致漏报）——故对每项同时报 WARN 与 FAIL；
                    ②不覆盖 PDF 内的内容。
  I  Input        : DECISIONS.md / EVIDENCE_LEDGER.md / PROJECT_STATE.md /
                    outputs/H01_H17_CONSOLIDATED_REVIEW.md /
                    PLAN_C/PLAN_C_COMPLETION_REPORT.md / PLAN_E/H01_H17_PLAN_D_frozen.csv
  B  Bounds       : 只读；输出检查报告（stdout + Markdown）
  E  Expectation  : 全部检查项 PASS，或给出明确的 FAIL 清单
  R  Reproduce    : python scripts/selfcheck.py [--write]
"""
import csv
import os
import re
import sys
from collections import Counter, defaultdict

ROOT = os.getcwd()
DEC = "DECISIONS.md"
LED = "EVIDENCE_LEDGER.md"
PS = "PROJECT_STATE.md"
REV = "outputs/H01_H17_CONSOLIDATED_REVIEW.md"
PCR = "PLAN_C/PLAN_C_COMPLETION_REPORT.md"
REG = "PLAN_E/H01_H17_PLAN_D_frozen.csv"

RESULTS = []      # (level, name, detail)
COUNTS = {}


def add(level, name, detail=""):
    RESULTS.append((level, name, detail))


def read(path):
    if not os.path.exists(path):
        add("FAIL", "文件存在：%s" % path, "文件缺失")
        return None
    with open(path, encoding="utf-8") as f:
        t = f.read()
    COUNTS[path] = len(t)
    return t


def main():
    write = "--write" in sys.argv

    # ---------- 读取 ----------
    t_dec = read(DEC)
    t_led = read(LED)
    t_ps = read(PS)
    t_rev = read(REV)
    t_pcr = read(PCR)
    if None in (t_dec, t_led, t_ps, t_rev, t_pcr):
        return report(write)

    # ---------- 1) DEC 编号连续性 ----------
    dec_ids = sorted(set(int(x) for x in re.findall(r"DEC-(\d+)", t_dec)))
    COUNTS["DEC_count"] = len(dec_ids)
    COUNTS["DEC_max"] = dec_ids[-1]
    gaps = [n for n in range(dec_ids[0], dec_ids[-1] + 1) if n not in dec_ids]
    if gaps:
        add("FAIL", "DEC 编号连续性", "缺口 %s" % gaps[:20])
    else:
        add("PASS", "DEC 编号连续性",
            "%d 条（DEC-%03d..DEC-%03d），无缺口" % (len(dec_ids), dec_ids[0], dec_ids[-1]))

    # ---------- 2) 台账编号连续性 ----------
    led_ids = sorted(set(int(x) for x in re.findall(r"^\| C(\d{3})", t_led, re.M)))
    COUNTS["C_count"] = len(led_ids)
    lgaps = [n for n in range(led_ids[0], led_ids[-1] + 1) if n not in led_ids]
    if lgaps:
        add("FAIL", "台账编号连续性", "缺口 %s" % lgaps[:20])
    else:
        add("PASS", "台账编号连续性",
            "%d 条（C%03d..C%03d），无缺口" % (len(led_ids), led_ids[0], led_ids[-1]))

    # ---------- 3) 撤��标记的台账行数 ----------
    withdrawn = len(re.findall(r"WITHDRAWN", t_led))
    COUNTS["C_withdrawn"] = withdrawn
    add("PASS" if withdrawn <= 6 else "WARN", "台账撤销标记（非门禁·信息项）",
        "%d 条标记 WITHDRAWN（≤6 为正常）" % withdrawn)

    # ---------- 4) PROJECT_STATE 的版本号与 DEC 最大值一致 ----------
    m = re.search(r"已到 \*\*DEC-(\d+)\*\*", t_ps)
    if not m:
        add("FAIL", "PROJECT_STATE 版本号", "未找到「已到 DEC-xxxx」标记")
    else:
        ps_dec = int(m.group(1))
        COUNTS["PS_DEC"] = ps_dec
        if ps_dec != dec_ids[-1]:
            add("FAIL", "PROJECT_STATE 版本号",
                "PS 写 DEC-%d，但 DECISIONS 最新为 DEC-%d（相差 %d）"
                % (ps_dec, dec_ids[-1], dec_ids[-1] - ps_dec))
        else:
            add("PASS", "PROJECT_STATE 版本号", "DEC-%d ✓" % ps_dec)

    # ---------- 5) 最近的 N 条 DEC 是否在 PROJECT_STATE 中被提及 ----------
    recent = dec_ids[-12:]
    # 允许区间表述（如 "DEC-1033~1035"）与 "DEC-1033~1035" 形式覆盖
    ranges = re.findall(r"DEC-(\d+)\s*[~～/]\s*(\d+)", t_ps)
    covered = set()
    for a, b in ranges:
        for d in range(int(a), int(b) + 1):
            covered.add(d)
    # 形如「DEC-1048/1049」或「DEC-1048~1049」的并列表述也算覆盖
    for grp in re.findall(r"DEC-(\d+(?:\s*[~～/]\s*\d+)+)", t_ps):
        for num in re.findall(r"\d+", grp):
            covered.add(int(num))
    miss = [d for d in recent
            if ("DEC-%d" % d) not in t_ps and d not in covered]
    COUNTS["PS_missing_recent"] = len(miss)
    if miss:
        add("FAIL", "PROJECT_STATE 覆盖最近 DEC",
            "未提及 %s" % ["DEC-%d" % d for d in miss])
    else:
        add("PASS", "PROJECT_STATE 覆盖最近 DEC",
            "最近 12 条（DEC-%d..DEC-%d）全部提及 ✓" % (recent[0], recent[-1]))

    # ---------- 6) 假说判定在四处是否一致 ----------
    reg = list(csv.DictReader(open(REG, encoding="utf-8-sig")))
    COUNTS["n_hypotheses"] = len(reg)
    status_by_rev = {}
    for m in re.finditer(r"### (H\d{2})[^\n]*——\s*([A-Z_]+)", t_rev):
        status_by_rev[m.group(1)] = m.group(2)
    COUNTS["rev_status_count"] = len(status_by_rev)
    missing_rev = [r["id"] for r in reg if r["id"] not in status_by_rev]
    if missing_rev:
        add("FAIL", "汇总报告覆盖全部假说",
            "缺少 %s" % missing_rev)
    else:
        add("PASS", "汇总报告覆盖全部假说",
            "%d/%d ✓" % (len(status_by_rev), len(reg)))

    # 汇总报告里的判定计数是否与实际条目相符
    cnt = Counter(status_by_rev.values())
    COUNTS["rev_status_dist"] = dict(cnt)
    # 核对汇总报告的「一、判定计数」小节与实际条目分布是否一致
    sec = re.search(r"## 一、判定计数(.*?)\n## ", t_rev, re.S)
    if sec:
        body = sec.group(1)
        rows_ok = True
        detail = []
        for st, n_exp in cnt.items():
            # 该小节里应出现该判定的次数（或一个与计数一致的数字）
            if st not in body:
                rows_ok = False
                detail.append("%s 未出现在计数小节" % st)
        # 逐行核对：表里的数字应等于实际条目数
        # ★ 支持表格里加粗的数字（`| **2** |`）—— 旧正则匹配不了，导致假 PASS
        for m in re.finditer(r"\|\s*\**([A-Z_]+)\**\s*\|[^|]*?\*\*?(\d+)\*\*?\s*\|", body):
            st, n_txt = m.group(1), int(m.group(2))
            if st in cnt and cnt[st] != n_txt:
                rows_ok = False
                detail.append("%s 计数写 %d，实际 %d" % (st, n_txt, cnt[st]))
        if rows_ok:
            add("PASS", "汇总报告判定计数行",
                "与实际条目分布一致 %s" % dict(cnt))
        else:
            add("FAIL", "汇总报告判定计数行", "；".join(detail) or "计数小节格式未识别")
    else:
        add("FAIL", "汇总报告判定计数行", "未定位到「## 一、判定计数」小节")

    # ---------- 7) 判定表（PLAN_C 报告）的最新更新块是否与最近 DEC 对应 ----------
    dec_blocks = re.findall(r"#### 判定更新（PE-G\d+[^）]*）", t_pcr)
    COUNTS["pcr_update_blocks"] = len(dec_blocks)
    last_block = dec_blocks[-1] if dec_blocks else ""
    m2 = re.search(r"PE-G(\d+)", last_block)
    if m2:
        add("PASS", "判定表最新更新块（非门禁·信息项）", last_block[:60])
    else:
        add("WARN", "判定表最新更新块（非门禁·信息项）", "未识别 PE-G 编号")

    # ---------- 8) DEC 引用的路径是否存在 ----------
    # ★ 只取**带目录前缀**的引用（裸文件名如 `DOE_PROPOSAL.md` 是同目录引用，
    #   其位置取决于所在章节，不做机械判定 ⇒ 不计入 FAIL）
    raw_paths = set(re.findall(r"`((?:PLAN_[A-Z]|outputs|scripts)/[^`]+)`", t_dec))

    def path_key(s):
        """把引用串规约为可检查的路径：去掉 §节号、括号说明、集合展开、尾部分隔符"""
        s = s.split(" §")[0].strip()
        s = re.split(r"\s*[（(]", s)[0].strip()
        s = s.split(" +")[0].strip()
        s = s.rstrip("/,;")
        # 「PLAN_D/{raw,normalized,...}」这类集合展开 → 取第一个存在的分支
        if "{" in s:
            head, tail = s.split("{", 1)
            inner = tail.split("}", 1)[0]
            for part in inner.split(","):
                cand = head + part.strip()
                if os.path.exists(cand):
                    return cand
            return head + inner.split(",")[0].strip()
        return s

    paths = sorted({path_key(x) for x in raw_paths})
    missing_paths = []
    skipped = 0
    for p in paths:
        if not p:
            continue
        if not (p.startswith("PLAN_") or p.startswith("outputs/")
                or p.startswith("scripts/")):
            continue
        # 含 glob 通配符、多路径分隔、中文说明 ⇒ 无法机械判定 ⇒ 跳过（不计入 FAIL）
        if any(ch in p for ch in "*?;、，" + chr(0x3001) + chr(0xFF08)):
            skipped += 1
            continue
        # 含省略号 ⇒ 占位引用（如 `PLAN_C/...md`）⇒ 不可机械判定
        if "..." in p:
            skipped += 1
            continue
        # ★ 必须是**完整文件名**（有已知扩展名）才是可机械判定的路径；
        #   否则是「目录 + 说明文字」或「目录片段」⇒ 跳过
        if not re.search(r"\.(md|json|csv|txt|py|png|jpe?g|svg|pdf|xlsx?)$", p):
            skipped += 1
            continue
        if not os.path.exists(p):
            missing_paths.append(p)
    COUNTS["DEC_paths_skipped_undecidable"] = skipped
    COUNTS["DEC_paths_raw"] = len(raw_paths)
    COUNTS["DEC_paths"] = len(paths)
    COUNTS["DEC_paths_missing"] = len(missing_paths)
    if missing_paths:
        add("FAIL", "DEC 引用的路径存在", "缺失 %s" % missing_paths[:10])
    else:
        add("PASS", "DEC 引用的路径存在",
            "%d 条可机械判定的路径全部存在 ✓（另有 %d 条含通配符/多路径/说明文字，跳过）"
            % (len(paths) - skipped, skipped))

    # ---------- 9) 汇总报告与判定表都提到 H01..H17 ----------
    miss_h = [r["id"] for r in reg if r["id"] not in t_pcr]
    if miss_h:
        # ★ 负向测试（PE-G98）确认该项能检出缺陷，但只 WARN ⇒ 不阻断提交
        #   ⇒ 升级为 FAIL（缺假说条目是实质缺陷，必须阻断）
        add("FAIL", "判定表覆盖全部假说", "未提及 %s" % miss_h)
    else:
        add("PASS", "判定表覆盖全部假说", "%d/%d ✓" % (len(reg), len(reg)))

    # ---------- 10) 关键纪律文件是否登记 ----------
    for fname, kw in (("DECISIONS.md", "DEC-"), ("EVIDENCE_LEDGER.md", "| C")):
        pass
    if re.search(r"DEC-1016", t_dec) and re.search(r"DEC-1029", t_dec):
        add("PASS", "关键纪律已登记",
            "DEC-1016（总组成判据）与 DEC-1029（结构图核验）均在册 ✓")
    else:
        add("FAIL", "关键纪律已登记", "缺 DEC-1016 或 DEC-1029")

    return report(write)


def report(write):
    npass = sum(1 for r in RESULTS if r[0] == "PASS")
    nfail = sum(1 for r in RESULTS if r[0] == "FAIL")
    nwarn = sum(1 for r in RESULTS if r[0] == "WARN")
    print("=" * 92)
    print("★ 本项目交叉引用一致性自检")
    print("=" * 92)
    for lvl, name, detail in RESULTS:
        mark = {"PASS": "✔", "WARN": "!", "FAIL": "✘"}[lvl]
        print("  %s %-26s %s" % (mark, name, detail))
    print("\n  合计：PASS %d / WARN %d / FAIL %d" % (npass, nwarn, nfail))
    print("  统计：%s" % COUNTS)

    if write:
        out = "outputs/SELFCHECK_REPORT.md"
        os.makedirs("outputs", exist_ok=True)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write("# 本项目交叉引用一致性自检报告\n\n")
            f.write("**生成**：`scripts/selfcheck.py --write`\n\n")
            f.write("| 结果 | 检查项 | 说明 |\n|---|---|---|\n")
            for lvl, name, detail in RESULTS:
                f.write("| %s | %s | %s |\n"
                        % ({"PASS": "✔ PASS", "WARN": "! WARN", "FAIL": "✘ FAIL"}[lvl],
                           name, detail))
            f.write("\n**合计：PASS %d / WARN %d / FAIL %d**\n\n"
                    % (npass, nwarn, nfail))
            f.write("## 统计\n\n```\n%s\n```\n" % COUNTS)
            f.write("\n## 说明\n\n"
                    "- 本检查只覆盖**可机械判定**的一致性（编号连续、计数一致、条目对应、"
                    "路径存在），**不覆盖语义正确性**。\n"
                    "- 语义正确性仍依赖：①各提取脚本的**自校验**（反标定残差、"
                    "Table 1 复现）；②`check_doc_links.py`；③本脚本。\n"
                    "- **任何 FAIL 都必须修复后才允许提交。**\n")
        print("\n-> %s" % out)

    if nfail:
        print("\n  ★ 有 %d 项 FAIL ⇒ 不可提交，须先修复" % nfail)
        return 1
    print("\n  ★ 无 FAIL ⇒ 可提交")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
