# -*- coding: utf-8 -*-
"""u32_verify_remote.py — 通过 GitHub API 核实 U3.2 交付物已在远端且内容正确"""
import base64
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request

OWNER = "LittleAlety"
REPO = "critical-metals-research"
BRANCH = "main"


def token():
    t = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
    if t.returncode != 0:
        sys.exit("no token: " + t.stderr)
    return t.stdout.strip()


TOK = token()


def api(path, retries=5):
    url = "https://api.github.com" + path
    for a in range(retries):
        req = urllib.request.Request(url)
        req.add_header("Authorization", "Bearer " + TOK)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (502, 503, 504) and a < retries - 1:
                time.sleep(2 * (a + 1))
                continue
            sys.exit("HTTP %d %s\n%s" % (e.code, path,
                                         e.read().decode(errors="replace")[:300]))
        except Exception as e:
            if a == retries - 1:
                sys.exit("net %s: %s" % (path, e))
            time.sleep(2 * (a + 1))
    sys.exit("retries exhausted")


ref = api("/repos/%s/%s/git/ref/heads/%s" % (OWNER, REPO, BRANCH))
sha = ref["object"]["sha"]
commit = api("/repos/%s/%s/git/commits/%s" % (OWNER, REPO, sha))
print("remote main SHA : %s" % sha)
print("message         : %s" % commit["message"].split("\n")[0][:100])
print("tree            : %s" % commit["tree"]["sha"])
print("parents         : %s" % [p["sha"][:10] for p in commit.get("parents", [])])

tree = api("/repos/%s/%s/git/trees/%s?recursive=1"
           % (OWNER, REPO, commit["tree"]["sha"]))
paths = {t["path"]: t.get("size") for t in tree["tree"] if t["type"] == "blob"}
print("total blobs     : %d" % len(paths))

CRIT = [
    "outputs/u32/PLAN_U32_FINAL_REPORT.md",
    "outputs/u32/PLAN_U32_FINAL_VERDICT.json",
    "outputs/u32/PLAN_U32_LIMITATIONS.md",
    "outputs/u32/PLAN_U32_REPRODUCIBILITY_REPORT.md",
    "outputs/u32/PLAN_U32_DELIVERABLE_INDEX.md",
    "outputs/u32/PLAN_U32_SHA256SUMS",
    "outputs/u32/CLAIM_EVIDENCE_MATRIX.csv",
    "outputs/u32/GATE_STATUS.csv",
    "outputs/u32/TASK_BOARD.csv",
    "outputs/u32/REVIEW_INDEX.json",
    "outputs/u32/baseline/BASELINE.json",
    "outputs/u32/MAJOR_FINDING_D01_RANK_TEST.md",
    "outputs/u32/CONSISTENCY_AUDIT.md",
    "outputs/u32/reviews/0bc72b292a40450dc4e845307062fbe33b92595f/20261208T1128_G7_review/REVIEW_VERDICT.json",
    "outputs/u32/reviews/0bc72b292a40450dc4e845307062fbe33b92595f/20261208T1128_G7_review/PACKAGE_VERDICTS.csv",
    "outputs/u059/U059_VERDICT.json",
    "outputs/u059/CORRECTION_MATRIX.csv",
    "outputs/u060/U060_VERDICT.json",
    "outputs/u061/U061_VERDICT.json",
    "outputs/u062/U062_VERDICT.json",
    "outputs/u063/U063_VERDICT.json",
    "outputs/u063/REACTION_REGISTRY_STRUCTURED.json",
    "outputs/u064/U064_VERDICT.json",
    "PLAN_U_3_2/MASTER_PROMPT.md",
    "scripts/u32/u32_independent_recheck.py",
]

print("\n--- critical files on remote ---")
miss = 0
for c in CRIT:
    if c in paths:
        print("  OK   %-72s %s B" % (c, paths[c]))
    else:
        print("  MISS %s" % c)
        miss += 1
print("\nmissing critical: %d" % miss)


def blob_text(path):
    """用 Blobs API 取文件内容（支持 >1MB，contents API 对大文件返回空）"""
    tree_all = api("/repos/%s/%s/git/trees/%s?recursive=1"
                   % (OWNER, REPO, commit["tree"]["sha"]))
    sha_map = {t["path"]: t["sha"] for t in tree_all["tree"] if t["type"] == "blob"}
    if path not in sha_map:
        raise KeyError(path)
    b = api("/repos/%s/%s/git/blobs/%s" % (OWNER, REPO, sha_map[path]))
    return base64.b64decode(b["content"]).decode("utf-8", errors="replace")


print("\n--- content spot checks ---")
checks = [
    ("outputs/u32/PLAN_U32_FINAL_VERDICT.json", '"overall_verdict": "PARTIAL"', True),
    ("outputs/u32/GATE_STATUS.csv", "BLOCKED_BY_DESIGN", True),
    ("outputs/u32/MAJOR_FINDING_D01_RANK_TEST.md", "已撤回", True),
    ("outputs/u32/REVIEW_INDEX.json", '"status": "PARTIAL"', True),
    ("outputs/u32/PLAN_U32_FINAL_REPORT.md", "数学与代码是否成立", True),
    ("outputs/u32/PLAN_U32_FINAL_REPORT.md", "实验支持", True),
    ("DECISIONS.md", "DEC-1470", True),
    ("EVIDENCE_LEDGER.md", "C946", True),
]
for path, needle, want in checks:
    try:
        txt = blob_text(path)
    except SystemExit:
        print("  ERROR reading %s" % path)
        miss += 1
        continue
    found = needle in txt
    ok = (found == want)
    print("  %s %-52s %-28s expect=%s got=%s"
          % ("OK " if ok else "BAD", path, needle[:26], want, found))
    if not ok:
        miss += 1

print("\nFINAL: %s" % ("ALL GOOD" if miss == 0 else "PROBLEMS %d" % miss))
sys.exit(0 if miss == 0 else 1)
