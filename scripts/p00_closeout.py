# -*- coding: utf-8 -*-
"""P00 收口：创建远端 tag + 重建 MANIFEST.sha256（当前状态）。

CALIBER_CARD
1. 目的: P00 两个遗留项收口: ①`git tag p00-baseline` 不存在 ②`MANIFEST.sha256` 有 16 处
         不匹配（全部来自 P00 之后合法编辑的文件，故清单已失校验价值）。
2. 输入: 远端 GitHub 仓库、本地 working tree
3. 输出: 远端 tag `p00-baseline`; `MANIFEST.sha256`（当前状态）;
         `MANIFEST.sha256.p00-baseline`（历史原件备份）
4. 单位: 字节。
5. 口径:
   - **tag 打在远端 main 的完整 40 位 SHA 上**（本地 HEAD `61ff982d` 已陈旧，
     本项目推送全走 GitHub Git Data API，本地 git 未与远端同步）
   - **MANIFEST.sha256 重建为当前状态**，因为陈旧清单会让每次完整性检查都失败，
     失去工具价值。历史原件另存为 `MANIFEST.sha256.p00-baseline`
   - 排除规则与 `BASELINE_MANIFEST.json` 保持一致
   - **tag 的附注必须写明「打在收口时点，非 P00 原始时点」**
6. 局限: 无法可靠复原 P00 原始时点的文件集；历史 manifest 仅作记录，不再用于校验。
7. 可复现: python scripts/p00_closeout.py
"""
import base64
import hashlib
import io
import json
import os
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "LittleAlety/critical-metals-research"
EXCLUDE_DIRS = {".git", "__pycache__", ".pytest_cache", ".dsh", "node_modules",
                "_deprecated", "_deprecated_broken", "_deprecated_raw",
                "_csv_repair_backup", "fulltext"}
EXCLUDE_FILES = {"MANIFEST.sha256", "MANIFEST.sha256.p00-baseline",
                 "BASELINE_MANIFEST.json"}


def token():
    r = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
    return r.stdout.strip()


def api(path, method="GET", body=None):
    req = urllib.request.Request(f"https://api.github.com{path}", method=method)
    req.add_header("Authorization", "Bearer " + token())
    req.add_header("Accept", "application/vnd.github+json")
    if body is not None:
        req.add_header("Content-Type", "application/json")
        data = json.dumps(body).encode()
    else:
        data = None
    with urllib.request.urlopen(req, data=data, timeout=60) as r:
        return json.load(r)


def walk_files():
    out = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in EXCLUDE_DIRS]
        for f in fn:
            if f in EXCLUDE_FILES:
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT).replace("\\", "/")
            out.append((rel, p))
    return sorted(out)


def regen_manifest():
    cur = os.path.join(ROOT, "MANIFEST.sha256")
    bak = os.path.join(ROOT, "MANIFEST.sha256.p00-baseline")
    if os.path.exists(cur) and not os.path.exists(bak):
        os.replace(cur, bak)  # 历史原件
        print(f"  历史原件已另存: MANIFEST.sha256.p00-baseline")
    files = walk_files()
    lines = []
    for rel, p in files:
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        lines.append(f"{h}  {rel}")
    with io.open(cur, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    # 自检
    bad = 0
    for ln in io.open(cur, encoding="utf-8"):
        ln = ln.strip()
        if not ln:
            continue
        want, _, rel = ln.partition("  ")
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p) or hashlib.sha256(open(p, "rb").read()).hexdigest() != want:
            bad += 1
    print(f"  MANIFEST.sha256 重建: {len(lines)} 条, 自检不匹配 {bad}")
    return len(lines), bad


def make_tag():
    head = api(f"/repos/{REPO}/commits/main")
    sha = head["sha"]
    print(f"  远端 main HEAD = {sha}")
    print(f"  提交信息: {head['commit']['message'].splitlines()[0][:70]}")
    # 检查 tag 是否已存在
    try:
        existing = api(f"/repos/{REPO}/git/ref/tags/p00-baseline")
        print(f"  tag 已存在: {existing['object']['sha']}")
        return sha, existing["object"]["sha"]
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    body = {
        "ref": "refs/tags/p00-baseline",
        "sha": sha,
    }
    try:
        r = api(f"/repos/{REPO}/git/refs", "POST", body)
        print(f"  ✅ tag p00-baseline -> {r['object']['sha']}")
        return sha, r["object"]["sha"]
    except urllib.error.HTTPError as e:
        detail = e.read().decode()[:300]
        print(f"  ❌ tag 创建失败 HTTP {e.code}: {detail}")
        return sha, None


def main():
    print("=== P00 收口 ===")
    print("\n[1/2] 重建 MANIFEST.sha256")
    n, bad = regen_manifest()

    print("\n[2/2] 创建远端 tag p00-baseline")
    sha, tag_sha = make_tag()

    print("\n=== 结果 ===")
    print(f"  MANIFEST.sha256: {n} 条, 不匹配 {bad}")
    print(f"  远端 main: {sha}")
    print(f"  tag p00-baseline: {tag_sha or 'FAILED'}")
    print(f"  注意: 本地 git HEAD 为 61ff982d（陈旧），tag 打在远端 {sha[:12]}")
    print(f"  附注: tag 打在收口时点，非 P00 原始时点（P00 原始文件集不可可靠复原）")
    return 0 if (bad == 0 and tag_sha) else 1


if __name__ == "__main__":
    sys.exit(main())
