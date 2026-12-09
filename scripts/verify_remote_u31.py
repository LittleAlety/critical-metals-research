# -*- coding: utf-8 -*-
"""通过 GitHub API 直接核对远端 main 的真实状态（绕过 git 协议限制）"""
import json
import subprocess
import sys
import urllib.request
import urllib.error
import time

OWNER = "LittleAlety"
REPO = "critical-metals-research"
BRANCH = "main"


def token():
    t = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
    if t.returncode != 0:
        sys.exit("无法取得 gh token: " + t.stderr)
    return t.stdout.strip()


TOK = token()


def api(path, retries=5):
    url = "https://api.github.com" + path
    for attempt in range(retries):
        req = urllib.request.Request(url)
        req.add_header("Authorization", "Bearer " + TOK)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (502, 503, 504) and attempt < retries - 1:
                time.sleep(2 * (attempt + 1))
                continue
            sys.exit("HTTP %d on %s\n%s" % (e.code, path, e.read().decode(errors="replace")[:300]))
        except Exception as e:
            if attempt == retries - 1:
                sys.exit("网络错误 %s: %s" % (path, e))
            time.sleep(2 * (attempt + 1))
    sys.exit("重试用尽")


ref = api("/repos/%s/%s/git/ref/heads/%s" % (OWNER, REPO, BRANCH))
sha = ref["object"]["sha"]
print("remote main SHA : %s" % sha)

commit = api("/repos/%s/%s/git/commits/%s" % (OWNER, REPO, sha))
print("commit message  : %s" % commit["message"])
print("tree SHA        : %s" % commit["tree"]["sha"])
print("parents         : %s" % [p["sha"][:10] for p in commit.get("parents", [])])

# 递归列树
tree = api("/repos/%s/%s/git/trees/%s?recursive=1" % (OWNER, REPO, commit["tree"]["sha"]))
paths = {t["path"]: t.get("size") for t in tree["tree"] if t["type"] == "blob"}
print("total blobs     : %d" % len(paths))

CRITICAL = [
    "outputs/u31/PLAN_U31_FINAL_REPORT.md",
    "outputs/u31/PLAN_U31_FINAL_VERDICT.json",
    "outputs/u31/PLAN_U31_LIMITATIONS.md",
    "outputs/u31/PLAN_U31_REPRODUCIBILITY_REPORT.md",
    "outputs/u31/PLAN_U31_DELIVERABLE_INDEX.md",
    "outputs/u31/PLAN_U31_SHA256SUMS",
    "outputs/u054/U054_THEORY.md",
    "outputs/u054/U054_CROSSOVER_RESOLUTION.md",
    "outputs/u057/U057_VERDICT.json",
    "outputs/u057/U057_CORRECTION_TESTABILITY.md",
    "outputs/u055/U055_THERMO_FRAMEWORK.md",
    "outputs/u055/U055_VERDICT.json",
    "outputs/u056/U056_VERDICT.json",
    "outputs/u058/U058_VERDICT.json",
    "outputs/u051_2/U051_2_VARBAR_SINGULARITY.md",
    "outputs/u31_review/U31_REVIEW_VERDICT.json",
    "scripts/cpfe_multimetal.py",
    "scripts/u055/u055_minimal_system.py",
    "scripts/u056/u056_verify.py",
]

print("\n--- critical files on remote ---")
missing = 0
for c in CRITICAL:
    if c in paths:
        print("  OK   %-56s %s bytes" % (c, paths[c]))
    else:
        print("  MISS %s" % c)
        missing += 1

print("\nmissing critical: %d" % missing)

# 内容核对：抓关键文件确认已修正
print("\n--- content spot checks ---")
import base64


def blob_text(path):
    b = api("/repos/%s/%s/contents/%s?ref=%s" % (OWNER, REPO, path, sha))
    return base64.b64decode(b["content"]).decode("utf-8", errors="replace")


checks = [
    ("outputs/u054/U054_THEORY.md", "CORRECTED 2026-12-08", True),
    ("outputs/u054/U054_THEORY.md", "crossover falsifies M2 (direct acid effect", False),
    ("outputs/u057/U057_VERDICT.json", "APPROXIMATELY_TESTABLE", True),
    ("outputs/u057/U057_VERDICT.json", '"testability": "NOT_TESTABLE"', False),
]
for path, needle, should_exist in checks:
    try:
        txt = blob_text(path)
    except SystemExit:
        print("  ERROR reading %s" % path)
        continue
    found = needle in txt
    ok = (found == should_exist)
    print("  %s  %-42s %-40s expect=%s got=%s"
          % ("OK " if ok else "BAD", path, needle[:38],
             should_exist, found))
    if not ok:
        missing += 1

print("\nFINAL: %s" % ("ALL GOOD" if missing == 0 else "PROBLEMS: %d" % missing))
sys.exit(0 if missing == 0 else 1)
