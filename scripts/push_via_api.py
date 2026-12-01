#!/usr/bin/env python3
"""
通过 GitHub Git Data API 上传全部文件（绕过 github.com:443 的 git 协议限制）。

流程：
  1. 取当前 main 的 commit（空仓库则无）
  2. 分批 create tree（带 base_tree 累积）
  3. create commit
  4. update ref

依赖：urllib（stdlib）
"""

import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

OWNER = "LittleAlety"
REPO = "critical-metals-research"
BRANCH = "main"
# 脚本位于 <repo>/scripts/ 下 => 上溯 2 层才是仓库根。
# 【2026-11-30 修复】原代码上溯 3 层, 在 datasets/audit/ 下恰好等于仓库根,
# 但脚本移到 scripts/ 后就退到了父目录 F:/偷偷做点东西,
# 导致整棵树被错误地加上了 "Critical-Metals-Research-v0.2/" 前缀。
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if not os.path.exists(os.path.join(ROOT, "README.md")):
    raise SystemExit(f"ROOT 解析错误: {ROOT} 下没有 README.md, 拒绝上传")

EXCLUDE_TOP = {".git", "datasets/raw", "datasets/processed",
               "outputs/p04/fulltext", "outputs/c213/fulltext",
               "outputs/p04/tables"}
EXCLUDE_NAMES = {"MANIFEST.sha256.lock"}
# 不入库的目录: 仅字节码缓存
# **`_selftest` 不再排除** —— 它是 P04 抽取校验器的合成夹具（13 个 JSON + README），
# 不含任何第三方文献内容, 且是「校验证据」, 应随仓库分发（2026-12-01 修正）。
exclude_DIRS = {"__pycache__"}


def token():
    t = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
    if t.returncode != 0:
        sys.exit("无法取得 gh token: " + t.stderr)
    return t.stdout.strip()


TOK = token()


def api(method, path, body=None, retries=3):
    url = "https://api.github.com" + path
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", "Bearer " + TOK)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        if data:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:400]
            if e.code in (502, 503, 504) or e.code == 409:
                time.sleep(2 * (attempt + 1))
                continue
            sys.exit(f"HTTP {e.code} on {method} {path}\n{msg}")
        except Exception as e:
            if attempt == retries - 1:
                sys.exit(f"网络错误 {method} {path}: {e}")
            time.sleep(2 * (attempt + 1))
    sys.exit("重试用尽: " + path)


def collect():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d != ".git" and d not in exclude_DIRS]
        rel_dir = os.path.relpath(dirpath, ROOT).replace("\\", "/")
        if rel_dir == ".":
            rel_dir = ""
        if any(rel_dir == x or rel_dir.startswith(x + "/") for x in EXCLUDE_TOP):
            continue
        for fn in filenames:
            if fn in EXCLUDE_NAMES:
                continue
            full = os.path.join(dirpath, fn)
            rel = (rel_dir + "/" + fn) if rel_dir else fn
            rel = rel.replace("\\", "/")
            if any(rel == x or rel.startswith(x + "/") for x in EXCLUDE_TOP):
                continue
            try:
                raw = open(full, "rb").read()
            except OSError:
                continue
            out.append((rel, raw))
    out.sort(key=lambda t: t[0])
    return out


def main():
    files = collect()
    print(f"待上传文件: {len(files)}  总字节: {sum(len(b) for _, b in files):,}")

    # 1) 当前 branch 头
    base_commit = None
    try:
        ref = api("GET", f"/repos/{OWNER}/{REPO}/git/ref/heads/{BRANCH}")
        base_commit = ref["object"]["sha"]
        print("当前 main HEAD:", base_commit[:10])
    except SystemExit:
        print("main 为空（新仓库）")

    base_tree = None
    if base_commit:
        c = api("GET", f"/repos/{OWNER}/{REPO}/git/commits/{base_commit}")
        base_tree = c["tree"]["sha"]
        print("base_tree:", base_tree[:10])

    # 2) 分批建 tree
    BATCH = 25
    tree_sha = base_tree
    total = len(files)
    for i in range(0, total, BATCH):
        chunk = files[i:i + BATCH]
        entries = []
        for rel, raw in chunk:
            try:
                text = raw.decode("utf-8")
                entries.append({
                    "path": rel, "mode": "100644", "type": "blob", "content": text,
                })
            except UnicodeDecodeError:
                entries.append({
                    "path": rel, "mode": "100644", "type": "blob",
                    "content": base64.b64encode(raw).decode(), "encoding": "base64",
                })
        body = {"tree": entries}
        if tree_sha:
            body["base_tree"] = tree_sha
        res = api("POST", f"/repos/{OWNER}/{REPO}/git/trees", body)
        tree_sha = res["sha"]
        print(f"  批次 {i//BATCH+1}: {len(chunk)} 文件 → tree {tree_sha[:10]}")

    if not tree_sha:
        sys.exit("未生成 tree")

    # 3) commit
    message = (
        "docs: critical metals research evidence base (v0.3)\n\n"
        "稀土选择性分离的预研判定与证据链。\n\n"
        "核心结论：在 O 给体酰胺类配体中，「有没有醚氧」决定 Nd/Dy 等金属对的方向\n"
        "（有醚→重稀土优先、无醚→轻稀土优先）。Nd/Dy 的留一文献交叉验证精度 92.6%，\n"
        "并经过 6 个独立角度检验（cluster-robust 置换 p=0.0010–0.0230、柔性匹配 8/8、\n"
        "只换连接基 4/6 翻转、组内一致 9/12、分子量分层 2×2、首个独立数据集 D24）。\n\n"
        "同时明确记录 7 项「测不了」的边界及其原因，以及本项目自己犯过的 11 次口径错误。\n\n"
        "- 判定书 v9 + 单页判定摘要\n"
        "- 数据需求书 v4（112 D 值最小设计）\n"
        "- 可复算分析脚本 40 个（w24 起 100% 带七项口径卡）\n"
        "- 16 份独立审校报告\n"
        "- DECISIONS 325 条 / EVIDENCE_LEDGER 236 条\n\n"
        "第三方原始数据未纳入版本控制（见 DATA_NOTICE.md）。"
    )
    cbody = {"message": message, "tree": tree_sha}
    if base_commit:
        cbody["parents"] = [base_commit]
    commit = api("POST", f"/repos/{OWNER}/{REPO}/git/commits", cbody)
    print("commit:", commit["sha"][:10])

    # 4) 更新 ref
    if base_commit:
        api("PATCH", f"/repos/{OWNER}/{REPO}/git/refs/heads/{BRANCH}",
            {"sha": commit["sha"], "force": False})
    else:
        api("POST", f"/repos/{OWNER}/{REPO}/git/refs",
            {"ref": f"refs/heads/{BRANCH}", "sha": commit["sha"]})
    print("✅ main 已更新")


if __name__ == "__main__":
    main()
