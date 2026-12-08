#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
push_via_api_fixed.py — 修正版的 GitHub 推送脚本
=====================================================================================
CALIBER_CARD
  C  Context      : **原 `push_via_api.py` 有一个真实缺陷**：
                    创建 tree 时给条目传了 `{"content": <base64字符串>, "encoding": "base64"}`。
                    **但 `encoding` 字段只在 `POST /git/blobs` 上有效，
                    在 `POST /git/trees` 上会被忽略。**
                    ⇒ GitHub 把 base64 字符串当成【字面文本】存下来
                    ⇒ 远端二进制文件全部损坏（大小 = base64 长度 ≈ 4/3 原大小）。
                    实测：198 个历史二进制文件（PNG/PDF/XLSX）远端都是 base64 文本。
                    ★ 正确做法：二进制文件先 `POST /git/blobs`（带 encoding=base64）
                    拿到 blob SHA，再用 `sha` 在 tree 里引用，而不是用 `content`。
  A  Assumption   : 文本文件仍可用 `content` 直接写入（GitHub 会按 UTF-8 处理）。
  L. Limitation   : ①只修复二进制；②文本文件若原本是 GBK 会有编码差异（历史问题）。
  I  Input        : 仓库工作区
  B  Bounds       : 推送 main（不改历史、不强推）
  E  Expectation  : 二进制文件推完后远端大小 = 本地大小。
  R  Reproduce    : python scripts/push_via_api_fixed.py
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if not os.path.exists(os.path.join(ROOT, "README.md")):
    raise SystemExit("ROOT 解析错误: %s 下没有 README.md" % ROOT)

EXCLUDE_TOP = {".git", "datasets/raw", "datasets/processed",
               "outputs/p04/fulltext", "outputs/c213/fulltext",
               "outputs/p04/tables"}
EXCLUDE_NAMES = {"MANIFEST.sha256.lock"}
exclude_DIRS = {"__pycache__"}
BATCH = 25


def token():
    t = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
    if t.returncode != 0:
        sys.exit("无法取得 token: " + t.stderr)
    return t.stdout.strip()


TOK = token()


def api(method, path, body=None, retries=4):
    url = "https://api.github.com" + path
    data = json.dumps(body).encode() if body is not None else None
    for a in range(retries):
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Authorization", "Bearer " + TOK)
        req.add_header("Accept", "application/vnd.github+json")
        req.add_header("X-GitHub-Api-Version", "2022-11-28")
        if data:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:400]
            if e.code in (502, 503, 504) or e.code == 409:
                time.sleep(2 * (a + 1))
                continue
            sys.exit("HTTP %d %s %s\n%s" % (e.code, method, path, msg))
        except Exception as e:
            if a == retries - 1:
                sys.exit("网络错误 %s %s: %s" % (method, path, e))
            time.sleep(2 * (a + 1))
    sys.exit("重试用尽: " + path)


def collect():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames
                       if d != ".git" and d not in exclude_DIRS]
        rel_dir = os.path.relpath(dirpath, ROOT).replace("\\", "/")
        if rel_dir == ".":
            rel_dir = ""
        if any(rel_dir == x or rel_dir.startswith(x + "/") for x in EXCLUDE_TOP):
            continue
        for fn in filenames:
            if fn in EXCLUDE_NAMES:
                continue
            rel = (rel_dir + "/" + fn) if rel_dir else fn
            rel = rel.replace("\\", "/")
            if any(rel == x or rel.startswith(x + "/") for x in EXCLUDE_TOP):
                continue
            try:
                raw = open(os.path.join(ROOT, rel), "rb").read()
            except OSError:
                continue
            out.append((rel, raw))
    out.sort(key=lambda t: t[0])
    return out


def is_text(raw):
    try:
        raw.decode("utf-8")
        return True
    except UnicodeDecodeError:
        return False


def main():
    files = collect()
    n_bin = sum(1 for _, raw in files if not is_text(raw))
    print("待上传文件: %d  总字节: %s" % (len(files),
                                     format(sum(len(b) for _, b in files), ',')))
    print("其中二进制: %d（这些将走 blob API，避免 base64 被当文本）" % n_bin)

    ref = api("GET", "/repos/%s/%s/git/ref/heads/%s" % (OWNER, REPO, BRANCH))
    head = ref["object"]["sha"]
    print("当前 branch head: %s" % head)

    # ---------- 关键修正：二进制先建 blob ----------
    if n_bin:
        print("\n[1/2] 为 %d 个二进制文件创建 blob..." % n_bin)
        blob_shas = {}
        for i, (rel, raw) in enumerate(files):
            if is_text(raw):
                continue
            b = api("POST", "/repos/%s/%s/git/blobs" % (OWNER, REPO), {
                "content": base64.b64encode(raw).decode(),
                "encoding": "base64",
            })
            blob_shas[rel] = b["sha"]
            if (len(blob_shas) % 40) == 0:
                print("    已建 %d / %d" % (len(blob_shas), n_bin))
        print("    完成: %d 个 blob" % len(blob_shas))
    else:
        blob_shas = {}

    # ---------- 重建 tree ----------
    print("\n[2/2] 创建 tree...")
    tree_sha = None
    for i in range(0, len(files), BATCH):
        chunk = files[i:i + BATCH]
        entries = []
        for rel, raw in chunk:
            if rel in blob_shas:
                # 二进制：引用 blob SHA（不用 content）
                entries.append({"path": rel, "mode": "100644",
                                "type": "blob", "sha": blob_shas[rel]})
            else:
                entries.append({"path": rel, "mode": "100644",
                                "type": "blob",
                                "content": raw.decode("utf-8")})
        body = {"tree": entries}
        if tree_sha:
            body["base_tree"] = tree_sha
        res = api("POST", "/repos/%s/%s/git/trees" % (OWNER, REPO), body)
        tree_sha = res["sha"]
        print("  批次 %d: %d 文件 → tree %s"
              % (i // BATCH + 1, len(chunk), tree_sha[:10]))

    if not tree_sha:
        sys.exit("未创建任何 tree")

    commit = api("POST", "/repos/%s/%s/git/commits" % (OWNER, REPO), {
        "message": "fix(integrity): push binary files via blob API so they are "
                   "stored as bytes, not base64 text\n\n"
                   "The old push script set an `encoding` field on tree entries, "
                   "but GitHub only honours `encoding` on POST /git/blobs. As a "
                   "result 198 binary files (png/pdf/xlsx) were stored as literal "
                   "base64 strings on the remote. This commit re-pushes them through "
                   "the blob API so remote bytes equal local bytes.",
        "tree": tree_sha,
        "parents": [head],
    })
    print("\ncommit: %s" % commit["sha"])

    api("PATCH", "/repos/%s/%s/git/refs/heads/%s" % (OWNER, REPO, BRANCH), {
        "sha": commit["sha"],
        "force": False,
    })
    print("✅ %s 已更新" % BRANCH)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())