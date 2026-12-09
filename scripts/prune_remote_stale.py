# -*- coding: utf-8 -*-
"""清理远端仓库中已从本地删除的历史文件（stale files）。

CALIBER_CARD（zip 7 字段）
1. 量: 待删除的远端路径数（整数）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 仅集合运算；不推断。
5. 来源: 本地工作区 + GitHub `git/trees/{sha}?recursive=1`。
6. 独立 n: 独立单位 = 文件路径。
7. 阈值: 合格线 = 删除后「只在远端」为 0（排除按 .gitignore 故意排除的项反向）。

可复现: python scripts/prune_remote_stale.py --dry-run / --apply

注意: 本脚本**只删除远端**中本地已不存在的路径；不会删除本地任何文件。
      .gitignore 排除的路径（datasets/raw 等）本来就未入库，不在比对范围。
"""
import json
import os
import subprocess
import sys
import urllib.request

REPO = "LittleAlety/critical-metals-research"
API = "https://api.github.com/repos/" + REPO
EXCL_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules"}


def tok():
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()


def call(path, method="GET", payload=None, timeout=90):
    t = tok()
    data = json.dumps(payload).encode() if payload else None
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Authorization", "Bearer " + t)
    req.add_header("Accept", "application/vnd.github+json")
    if data:
        req.add_header("Content-Type", "application/json")
    return json.load(urllib.request.urlopen(req, timeout=timeout))


def main():
    apply = "--apply" in sys.argv
    sha = call("/commits/main")["sha"]
    tree = call("/git/trees/" + sha + "?recursive=1")

    local = set()
    for dp, dn, fn in os.walk("."):
        dn[:] = [d for d in dn if d not in EXCL_DIRS]
        for f in fn:
            local.add(os.path.relpath(os.path.join(dp, f), ".").replace(os.sep, "/"))

    stale = sorted(t["path"] for t in tree["tree"]
                   if t["type"] == "blob" and t["path"] not in local)

    print(f"远端 main: {sha[:12]}")
    print(f"远端已无本地对应的路径: {len(stale)}")
    for p in stale:
        print("  -", p)

    if not stale:
        print("\n无需清理。")
        return 0
    if not apply:
        print("\n[dry-run] 加 --apply 才会真正删除。")
        return 0

    # 1) 取当前 commit 的 tree
    parent = call("/commits/" + sha)
    base_tree = parent["commit"]["tree"]["sha"]
    # 2) 建立新 tree：把 stale 路径的 sha 设为 None 即删除
    entries = [{"path": p, "mode": "100644", "type": "blob", "sha": None} for p in stale]
    new_tree = call("/git/trees", method="POST",
                    payload={"base_tree": base_tree, "tree": entries})["sha"]
    # 3) 建 commit
    new_commit = call("/git/commits", method="POST", payload={
        "message": f"chore: prune {len(stale)} stale files superseded locally",
        "tree": new_tree, "parents": [sha]})["sha"]
    # 4) 更新 main
    call("/git/refs/heads/main", method="PATCH", payload={"sha": new_commit, "force": False})
    print(f"\n✅ 已删除 {len(stale)} 个 stale 路径，新 commit: {new_commit[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
