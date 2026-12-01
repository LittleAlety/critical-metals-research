# -*- coding: utf-8 -*-
"""对比本地工作区与远端 main 的文件集合，找出差异。

CALIBER_CARD（zip 7 字段）
1. 量: 本地文件数 / 远端文件数 / 只在本地数 / 只在远端数（整数）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 仅集合运算；不推断。
5. 来源: 本地工作区 + GitHub API `git/trees/{sha}?recursive=1`。
6. 独立 n: 独立单位 = 文件路径。
7. 阈值: 合格线 = 「只在本地」为 0（即远端包含全部本地文件）。

可复现: python scripts/compare_with_remote.py
"""
import json
import os
import subprocess
import sys
import urllib.request

REPO = "LittleAlety/critical-metals-research"
EXCL_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules"}


def token():
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()


def get(path, tok):
    req = urllib.request.Request("https://api.github.com/repos/" + REPO + path)
    req.add_header("Authorization", "Bearer " + tok)
    req.add_header("Accept", "application/vnd.github+json")
    return json.load(urllib.request.urlopen(req, timeout=90))


def main():
    tok = token()
    sha = get("/commits/main", tok)["sha"]
    tree = get("/git/trees/" + sha + "?recursive=1", tok)
    remote = {t["path"] for t in tree["tree"] if t["type"] == "blob"}

    local = set()
    for dp, dn, fn in os.walk("."):
        dn[:] = [d for d in dn if d not in EXCL_DIRS]
        for f in fn:
            p = os.path.relpath(os.path.join(dp, f), ".")
            local.add(p.replace(os.sep, "/"))

    only_local = sorted(local - remote)
    only_remote = sorted(remote - local)

    print(f"远端 main : {sha[:12]}")
    print(f"远端文件数: {len(remote)}")
    print(f"本地文件数: {len(local)}")
    print()
    print(f"只在本地（远端缺）: {len(only_local)}")
    for p in only_local[:30]:
        print("  +", p)
    if len(only_local) > 30:
        print(f"  ...共 {len(only_local)}")
    print()
    print(f"只在远端（本地无）: {len(only_remote)}")
    for p in only_remote[:15]:
        print("  -", p)
    print()
    print("判定:", "✅ 远端包含全部本地文件" if not only_local
          else f"⚠ 有 {len(only_local)} 个本地文件未在远端")
    return 0 if not only_local else 1


if __name__ == "__main__":
    sys.exit(main())
