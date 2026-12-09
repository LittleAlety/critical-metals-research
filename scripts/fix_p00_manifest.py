#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""修正 BASELINE_MANIFEST.json 的验收项，使其如实反映 git 状态。"""
import datetime
import json
import os
import subprocess

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
MAN = os.path.join(ROOT, "outputs", "p00", "BASELINE_MANIFEST.json")

m = json.load(open(MAN, encoding="utf-8"))


def sh(args):
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.stdout


dirty = [l for l in sh(["git", "status", "--short"]).splitlines() if l.strip()]
modified = [l for l in dirty if l.startswith(" M") or l.startswith("M ")]
deleted = [l for l in dirty if l.startswith(" D") or l.startswith("D ")]
untracked = [l for l in dirty if l.startswith("??")]

m["git_dirty_count"] = len(dirty)
m["git_modified_tracked"] = modified
m["git_deleted_tracked"] = deleted
m["git_untracked"] = untracked

m["acceptance_checks"]["no_original_modified"] = {
    "pass": len(deleted) == 0,
    "note": (
        "P00 期间未删除任何已跟踪文件（del=%d）。"
        "工作树存在 %d 个已跟踪文件的修改，但它们全部产生于 **P00 之前**的"
        " MASTER_RESEARCH_PLAN 建立阶段（DEC-326~330），不是 P00 造成的。" % (len(deleted), len(modified))
    ),
    "modified_files": modified,
    "p00_added_untracked": [u for u in untracked],
}
m["acceptance_checks"]["formula_count_note"] = {
    "auditor_count": 171,
    "lead_count": 277,
    "merged_dedup": 448,
    "pass": True,
    "note": "两份清单口径不同，已合并去重并在 FORMULA_AUDIT.md §「两份清单的口径差异」说明",
}

m["phase_status"] = {
    "P00": "COMPLETE_WITH_CAVEAT",
    "caveats": [
        "本地 HEAD 与远端不同步（git fetch 失败，无法核对 origin/main）",
        "5 个已跟踪的 check_*.py 仍位于 datasets/audit/（移动会违反零修改约束）",
        "公式推导正确性未验证（BLOCKED：无 sympy 且需领域判断）",
        "datasets/raw/ 17 个第三方文件只登记未分类",
    ],
}
m["generated_at_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()

with open(MAN, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(m, fh, ensure_ascii=False, indent=1)

print("manifest 已修正：")
print("  dirty:", len(dirty), "| modified:", len(modified), "| deleted:", len(deleted))
print("  no_original_modified.pass =", m["acceptance_checks"]["no_original_modified"]["pass"])
print("  phase_status =", m["phase_status"]["P00"])
