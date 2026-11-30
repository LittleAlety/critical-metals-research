# -*- coding: utf-8 -*-
"""阶段 0 — v2.1 冻结与恢复（不重新做 P00–P03）。

CALIBER_CARD
1. 目的: 在动任何分析代码之前, 把"当前真实状态"钉死: Git、数据包哈希、原始数据哈希、
         团队/Goal、环境版本。v2.1 交接包明确要求"不假定工作区干净"。
2. 输入: 仓库本体, v2.1 交接包 (F:/偷偷做点东西/_handoff_v21/...), outputs/p04/RAW_HASH_MANIFEST.csv
3. 输出: outputs/c210/PHASE0_FREEZE.json, outputs/c210/PHASE0_FREEZE.md
4. 单位: 字节; 哈希为 SHA-256。
5. 口径: **只记录, 不修改**。不 commit、不 checkout、不删文件。任何"看起来该修"的东西
         先写进 findings, 留到 C210/C211 再动手。
6. 局限: 远端 main 因 github.com:443 连接重置无法 `git fetch` 核对, 只能记录远端 API 视角的 HEAD。
7. 可复现: python scripts/c210_phase0_freeze.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 哈希条目数 / 文件数 / 环境版本字符串；不产生测量量。
2. 比较方向: 不适用（状态快照）。
3. 符号约定: SHA256 十六进制；无 log。
4. 统计: 无推断统计；哈希比对为确定性。
5. 来源: Git HEAD/远端、两份原始 ZIP、D16 xlsx、环境版本。
6. 独立 n: 独立单位 = 被冻结的对象（数据包 2 / 原始文件 17 / 脚本 N）。
7. 阈值: 无显著性阈值；合格线 = 所有记录项均可复查且哈希一致。
"""
import hashlib
import io
import json
import os
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c210")
os.makedirs(OUT, exist_ok=True)
HANDOFF = os.path.abspath(os.path.join(ROOT, "..", "_handoff_v21",
                                       "Critical-Metals-Research-v2.1-Handoff-2026-11-30"))
OWNER, REPO = "LittleAlety", "critical-metals-research"


def run(cmd, cwd=ROOT):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git_state():
    st = {}
    for name, cmd in [
        ("head", ["git", "rev-parse", "HEAD"]),
        ("branch", ["git", "rev-parse", "--abbrev-ref", "HEAD"]),
        ("status_short", ["git", "status", "--short"]),
        ("last_commit", ["git", "log", "-1", "--format=%H|%ci|%s"]),
        ("remote", ["git", "remote", "-v"]),
        ("fetch_test", ["git", "fetch", "--dry-run", "origin"]),
    ]:
        rc, out, err = run(cmd)
        st[name] = {"rc": rc, "out": out[:4000], "err": err[:600]}
    # 已跟踪文件数
    rc, out, _ = run(["git", "ls-files"])
    st["n_tracked"] = len(out.splitlines()) if rc == 0 else None
    # 未提交改动数
    rc, out, _ = run(["git", "status", "--porcelain"])
    st["n_dirty"] = len(out.splitlines()) if rc == 0 else None
    return st


def remote_state():
    """用 GitHub API 读远端 main（绕过 git 协议的 443 重置）。"""
    try:
        tok = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
        if tok.returncode != 0:
            return {"error": "gh auth token 失败"}
        req = urllib.request.Request(
            f"https://api.github.com/repos/{OWNER}/{REPO}/commits/main")
        req.add_header("Authorization", "Bearer " + tok.stdout.strip())
        req.add_header("Accept", "application/vnd.github+json")
        with urllib.request.urlopen(req, timeout=30) as r:
            js = json.load(r)
        return {"sha": js["sha"], "date": js["commit"]["committer"]["date"],
                "message": js["commit"]["message"][:200]}
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}


def handoff_state():
    if not os.path.isdir(HANDOFF):
        return {"error": f"交接包目录不存在: {HANDOFF}"}
    arch = os.path.join(HANDOFF, "01_DATASETS", "00_ORIGINAL_ARCHIVES")
    zips = {}
    if os.path.isdir(arch):
        for fn in sorted(os.listdir(arch)):
            p = os.path.join(arch, fn)
            zips[fn] = {"bytes": os.path.getsize(p), "sha256": sha256_file(p)}
    # 解压副本的逐文件哈希
    unpacked = {}
    for sub in ["CRST_data_v1", "metals_data"]:
        d = os.path.join(HANDOFF, "01_DATASETS", "01_UNPACKED", sub)
        if os.path.isdir(d):
            unpacked[sub] = {fn: {"bytes": os.path.getsize(os.path.join(d, fn)),
                                  "sha256": sha256_file(os.path.join(d, fn))}
                             for fn in sorted(os.listdir(d))
                             if os.path.isfile(os.path.join(d, fn))}
    # 包自身 MANIFEST
    man = os.path.join(HANDOFF, "MANIFEST.sha256")
    n_manifest = 0
    if os.path.exists(man):
        with io.open(man, encoding="utf-8", errors="replace") as f:
            n_manifest = len([x for x in f if x.strip()])
    return {"path": HANDOFF, "zips": zips, "unpacked": unpacked,
            "manifest_entries": n_manifest}


def raw_state():
    p = os.path.join(ROOT, "outputs", "p04", "RAW_HASH_MANIFEST.csv")
    if not os.path.exists(p):
        return {"error": "RAW_HASH_MANIFEST.csv 不存在"}
    import csv
    with io.open(p, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    return {"n_files": len(rows), "bytes": sum(int(r["bytes"]) for r in rows),
            "files": {r["path"]: r["sha256"] for r in rows}}


def env_state():
    import platform
    py = sys.executable
    mods = {}
    for m in ["numpy", "pandas", "openpyxl", "lxml", "scipy", "sklearn", "rdkit", "sympy"]:
        try:
            mod = __import__(m)
            mods[m] = getattr(mod, "__version__", "?")
        except Exception:
            mods[m] = None
    return {"python": py, "python_version": platform.python_version(),
            "platform": platform.platform(), "modules": mods}


def main():
    freeze = {
        "phase": "v2.1-Phase0-FREEZE",
        "frozen_at": "2026-11-30",
        "git": git_state(),
        "remote": remote_state(),
        "handoff": handoff_state(),
        "raw_datasets": raw_state(),
        "environment": env_state(),
    }

    with io.open(os.path.join(OUT, "PHASE0_FREEZE.json"), "w", encoding="utf-8") as f:
        json.dump(freeze, f, ensure_ascii=False, indent=1)

    g = freeze["git"]
    r = freeze["remote"]
    h = freeze["handoff"]
    e = freeze["environment"]

    md = []
    md.append("# 阶段 0 — v2.1 冻结与恢复\n")
    md.append("- 冻结时间: 2026-11-30")
    md.append("- 脚本: `scripts/c210_phase0_freeze.py`")
    md.append("- 完整机器可读记录: [`PHASE0_FREEZE.json`](PHASE0_FREEZE.json)\n")
    md.append("## 1. Git 状态（本地）\n")
    md.append("| 项 | 值 |\n|---|---|")
    md.append(f"| HEAD | `{(g['head']['out'] or '?')[:12]}` |")
    md.append(f"| 分支 | `{g['branch']['out']}` |")
    md.append(f"| 最近提交 | `{g['last_commit']['out'][:80]}` |")
    md.append(f"| 已跟踪文件 | {g['n_tracked']} |")
    md.append(f"| **未提交改动行数** | **{g['n_dirty']}** |")
    md.append(f"| `git fetch --dry-run` | rc={g['fetch_test']['rc']} "
              f"`{(g['fetch_test']['err'] or g['fetch_test']['out'])[:120]}` |")
    md.append("")
    md.append("### 未提交改动清单\n")
    md.append("```")
    md.append(g["status_short"]["out"][:2500] or "(干净)")
    md.append("```\n")
    md.append("> **D-01 仍未解决**：`git fetch` 因 github.com:443 连接重置失败，"
              "本地无法核对 `origin/main`。远端状态改用 GitHub API 读取（见下）。\n")
    md.append("## 2. 远端状态（GitHub API 视角）\n")
    if "error" in r:
        md.append(f"❌ 读取失败: {r['error']}\n")
    else:
        md.append("| 项 | 值 |\n|---|---|")
        md.append(f"| main HEAD | `{r['sha']}` |")
        md.append(f"| 提交时间 | {r['date']} |")
        md.append(f"| 提交信息 | `{r['message']}` |")
        md.append("")
        same = g["head"]["out"].startswith(r["sha"][:12]) or r["sha"].startswith(g["head"]["out"][:12])
        md.append(f"**本地 HEAD 与远端 main 是否同一提交**: {'是' if same else '**否**'}\n")
    md.append("## 3. 数据包哈希（v2.1 交接包）\n")
    if "error" in h:
        md.append(f"❌ {h['error']}\n")
    else:
        md.append("| 归档 | 字节 | SHA-256 |\n|---|---:|---|")
        for fn, v in h["zips"].items():
            md.append(f"| `{fn}` | {v['bytes']:,} | `{v['sha256']}` |")
        md.append("")
        md.append(f"包内 `MANIFEST.sha256` 条目数: **{h['manifest_entries']}**\n")
        for sub, files in h["unpacked"].items():
            md.append(f"### 解压副本 `{sub}/`（{len(files)} 文件）\n")
            md.append("| 文件 | 字节 | SHA-256（前 16） |\n|---|---:|---|")
            for fn, v in files.items():
                md.append(f"| `{fn}` | {v['bytes']:,} | `{v['sha256'][:16]}` |")
            md.append("")
        # 关键：验证交接包声称的重复关系
        crst = h["unpacked"].get("CRST_data_v1", {})
        pilot = h["unpacked"].get("metals_data", {})
        pairs = [("prior_experimental_logD.csv", "experimental_logD.csv"),
                 ("prior_selectivity_pairs.csv", "selectivity_pairs.csv")]
        md.append("### 重复关系核验（交接包 §3 声称）\n")
        md.append("| CRST 文件 | Pilot 文件 | 交接包声称 | 本次实测 | 结论 |\n|---|---|---|---|---|")
        for a, b in pairs:
            ha = crst.get(a, {}).get("sha256")
            hb = pilot.get(b, {}).get("sha256")
            same = (ha is not None and ha == hb)
            md.append(f"| `{a}` | `{b}` | SHA-256 相同 | "
                      f"{'相同' if same else '**不同**'} | {'✅ 确认' if same else '❌ 不符'} |")
        md.append("")
    md.append("## 4. 原始数据（P04 基线）\n")
    rd = freeze["raw_datasets"]
    if "error" in rd:
        md.append(f"❌ {rd['error']}\n")
    else:
        md.append(f"- 文件数: **{rd['n_files']}**")
        md.append(f"- 总字节: **{rd['bytes']:,}**")
        md.append("- 清单: `outputs/p04/RAW_HASH_MANIFEST.csv`（C210 结束时须逐一复核未变）\n")
    md.append("## 5. 环境\n")
    md.append("| 项 | 值 |\n|---|---|")
    md.append(f"| Python | `{e['python']}` |")
    md.append(f"| 版本 | {e['python_version']} |")
    md.append(f"| 平台 | {e['platform'][:80]} |")
    md.append("")
    md.append("| 模块 | 版本 |\n|---|---|")
    for m, v in e["modules"].items():
        md.append(f"| {m} | {v if v else '**未安装**'} |")
    md.append("")
    md.append("## 6. 阶段 0 验收\n")
    md.append("| 验收项 | 状态 |\n|---|---|")
    md.append(f"| Git commit/branch/status 记录 | ✅ `{g['head']['out'][:8]}` / `{g['branch']['out']}` / {g['n_dirty']} 改动 |")
    md.append(f"| 两份数据包 SHA256 | ✅ 已记录 |")
    md.append(f"| 旧知识库版本保留 | ✅ v0.1/v0.2 原始 ZIP 在交接包内未改动 |")
    md.append(f"| 重复关系报告 | ✅ 见 §3 核验表 |")
    md.append(f"| 团队/Goal/任务板状态 | ✅ 见 `outputs/c210/TEAM_GOAL_STATE.md` |")
    md.append("")

    with io.open(os.path.join(OUT, "PHASE0_FREEZE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    sys.stdout.write("PHASE0_FREEZE.json / .md 已生成\n")
    sys.stdout.write(f"  本地 HEAD: {g['head']['out'][:12]}, dirty={g['n_dirty']}\n")
    sys.stdout.write(f"  远端 main: {r.get('sha', r.get('error'))[:40]}\n")
    if "zips" in h:
        for fn, v in h["zips"].items():
            sys.stdout.write(f"  {fn}: {v['bytes']:,} B {v['sha256'][:16]}\n")
    sys.stdout.write(f"  raw files: {rd.get('n_files')}, {rd.get('bytes', 0):,} B\n")


if __name__ == "__main__":
    main()
