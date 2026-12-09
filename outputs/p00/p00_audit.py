#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P00 仓库审计执行器 —— 生成 outputs/p00/ 下 6 个文件的全部原始数据。

## 口径卡（本项目 CALIBER_CARD 七项）
1. 量      ：文件清单、Git 状态、公式清单、数据文件清单、import 依赖
2. 比较方向：不涉及（本脚本只做清点）
3. 符号约定：无
4. 统计    ：计数与分类；无推断统计
5. 来源    ：仓库工作树 + git 命令输出
6. 独立 n  ：1 个文件 = 1 个条目（不去重、不聚合）
7. 阈值    ：公式识别用 $$...$$ 或 $...$；数据分类按扩展名

设计原则：
- 只读：绝不修改工作树里任何既有文件
- 可复算：所有数字都从文件系统/git 现场取得，不写死
- 找不到就报 BLOCKED，不猜

用法：
    python p00_audit.py
产出：
    outputs/p00/_{raw}.json  （机器可读中间结果）
"""
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "outputs", "p00")
PY = sys.executable

SKIP_DIRS = {".git", "datasets/raw", "datasets/processed", "__pycache__", ".venv", "node_modules"}
DATA_EXT = {".csv", ".tsv", ".json", ".xlsx", ".xls", ".sdf", ".mol", ".cif",
            ".xyz", ".zip", ".pdf", ".out", ".log", ".txt"}
DOC_EXT = {".md"}


def sh(args, cwd=None):
    """跑命令，返回 (rc, stdout, stderr)；失败不抛。"""
    try:
        p = subprocess.run(args, cwd=cwd or ROOT, capture_output=True, text=True,
                           timeout=60, encoding="utf-8", errors="replace")
        return p.returncode, p.stdout, p.stderr
    except Exception as e:
        return -1, "", str(e)


def walk_files():
    """枚举可审计文件（相对路径，posix 风格）。"""
    out = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "__pycache__", ".venv", "node_modules")]
        rel_dir = os.path.relpath(dp, ROOT).replace("\\", "/")
        if rel_dir == ".":
            rel_dir = ""
        if any(rel_dir == s or rel_dir.startswith(s + "/") for s in SKIP_DIRS):
            continue
        for f in fn:
            rel = (rel_dir + "/" + f) if rel_dir else f
            if any(rel == s or rel.startswith(s + "/") for s in SKIP_DIRS):
                continue
            out.append(rel)
    return sorted(out)


def sha256_of(path):
    h = hashlib.sha256()
    try:
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


# ---------------------------------------------------------------- Git
def audit_git():
    d = {"blocked": []}
    rc, out, err = sh(["git", "rev-parse", "--is-inside-work-tree"])
    if rc != 0:
        d["blocked"].append({"item": "git", "reason": err.strip()[:200]})
        return d
    d["inside_worktree"] = out.strip()
    d["remote"] = [l.strip() for l in sh(["git", "remote", "-v"])[1].splitlines() if l.strip()]
    d["branch"] = sh(["git", "branch", "--show-current"])[1].strip()
    d["head"] = sh(["git", "log", "--oneline", "-1"])[1].strip()
    d["commit_count"] = sh(["git", "rev-list", "--count", "HEAD"])[1].strip()
    d["recent20"] = [l.strip() for l in sh(["git", "log", "--oneline", "-20"])[1].splitlines() if l.strip()]
    d["branches"] = [l.strip() for l in sh(["git", "branch", "-a"])[1].splitlines() if l.strip()]
    st = sh(["git", "status", "--short"])[1]
    d["dirty"] = [l for l in st.splitlines() if l.strip()]
    d["dirty_count"] = len(d["dirty"])
    d["tags"] = [l.strip() for l in sh(["git", "tag", "-l"])[1].splitlines() if l.strip()]

    # 远端 HEAD（若有 origin/main 引用）
    rc2, out2, _ = sh(["git", "rev-parse", "origin/main"])
    d["origin_main"] = out2.strip() if rc2 == 0 else None
    rc3, out3, _ = sh(["git", "rev-parse", "HEAD"])
    d["head_sha"] = out3.strip() if rc3 == 0 else None
    if d.get("origin_main") and d.get("head_sha"):
        d["local_remote_in_sync"] = (d["origin_main"] == d["head_sha"])
    else:
        d["local_remote_in_sync"] = None
    return d


# ---------------------------------------------------------------- 知识库
def audit_docs(files):
    rows = []
    for rel in files:
        if os.path.splitext(rel)[1].lower() not in DOC_EXT:
            continue
        p = os.path.join(ROOT, rel)
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            rows.append({"path": rel, "lines": -1, "status": "UNREADABLE"})
            continue
        nl = txt.count("\n") + (0 if txt.endswith("\n") else 1)
        has_formula = bool(re.search(r"\$\$[\s\S]+?\$\$", txt))
        has_refs = bool(re.search(r"^#{1,4}\s*(References|参考文献|引用)", txt, re.M))
        has_example = bool(re.search(r"(Worked Example|数值示例|示例计算|Example calculation)", txt, re.I))
        rows.append({
            "path": rel,
            "lines": nl,
            "bytes": len(txt.encode("utf-8")),
            "has_formula": has_formula,
            "has_reference_list": has_refs,
            "has_worked_example": has_example,
            "audit_status": "UNAUDITED",
        })
    return rows


# ---------------------------------------------------------------- 公式
FORMULA_BLOCK = re.compile(r"\$\$([\s\S]+?)\$\$")
FORMULA_INLINE = re.compile(r"(?<!\$)\$([^$\n]{3,120}?)\$(?!\$)")


def audit_formulas(files, limit_per_file=40):
    rows = []
    for rel in files:
        if os.path.splitext(rel)[1].lower() not in DOC_EXT:
            continue
        p = os.path.join(ROOT, rel)
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for i, m in enumerate(FORMULA_BLOCK.finditer(txt)):
            if i >= limit_per_file:
                break
            line = txt[: m.start()].count("\n") + 1
            rows.append({"file": rel, "line": line, "kind": "block",
                         "latex": " ".join(m.group(1).split())[:200]})
        base = len(rows)
        for i, m in enumerate(FORMULA_INLINE.finditer(txt)):
            if i >= limit_per_file or len(rows) - base >= limit_per_file:
                break
            line = txt[: m.start()].count("\n") + 1
            rows.append({"file": rel, "line": line, "kind": "inline",
                         "latex": m.group(1).strip()[:200]})
    return rows


# ---------------------------------------------------------------- 数据
DECLARED_HINTS = [
    (r"raw", "RAW_EXPERIMENT_OR_THIRDPARTY"),
    (r"audit", "ANALYSIS_OUTPUT"),
    (r"processed", "DERIVED"),
    (r"structures", "COMPUTED"),
]


def audit_data(files):
    rows = []
    for rel in files:
        ext = os.path.splitext(rel)[1].lower()
        if ext not in DATA_EXT:
            continue
        p = os.path.join(ROOT, rel)
        try:
            size = os.path.getsize(p)
        except OSError:
            size = -1
        hint = "UNKNOWN"
        for pat, label in DECLARED_HINTS:
            if re.search(pat, rel, re.I):
                hint = label
                break
        # 只对 csv 数行，其余不解析（避免误判）
        rows_n = None
        if ext in (".csv", ".tsv") and size > 0 and size < 60_000_000:
            try:
                with open(p, encoding="utf-8", errors="replace") as fh:
                    rows_n = sum(1 for _ in fh) - 1
            except OSError:
                rows_n = None
        rows.append({
            "path": rel, "bytes": size, "format": ext.lstrip("."),
            "rows_or_records": rows_n if rows_n is not None else "未解析",
            "location_hint": hint,
            "has_provenance": "UNKNOWN",
            "redistributable": "NO" if rel.startswith("datasets/raw") else "UNKNOWN",
        })
    return rows


# ---------------------------------------------------------------- 依赖
IMPORT_RE = re.compile(r"^\s*(?:from\s+([A-Za-z_][\w\.]*)|import\s+([A-Za-z_][\w\.]*))", re.M)


def audit_deps(files):
    per_file = {}
    for rel in files:
        if not rel.endswith(".py"):
            continue
        try:
            txt = open(os.path.join(ROOT, rel), encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        mods = set()
        for m in IMPORT_RE.finditer(txt):
            mod = (m.group(1) or m.group(2) or "").split(".")[0]
            if mod:
                mods.add(mod)
        per_file[rel] = sorted(mods)

    allmods = sorted({m for v in per_file.values() for m in v})
    stdlib_probe = {}
    for mod in allmods:
        rc, _, _ = sh([PY, "-c", f"import {mod}"])
        stdlib_probe[mod] = (rc == 0)
    return {"per_file": per_file, "modules": allmods, "available": stdlib_probe}


def main():
    os.makedirs(OUT, exist_ok=True)
    files = walk_files()

    git = audit_git()
    docs = audit_docs(files)
    formulas = audit_formulas(files)
    data = audit_data(files)
    deps = audit_deps(files)

    raw = {
        "generated_by": "p00_audit.py",
        "python": PY,
        "file_count": len(files),
        "total_bytes": sum(os.path.getsize(os.path.join(ROOT, f)) for f in files
                           if os.path.isfile(os.path.join(ROOT, f))),
        "git": git,
        "docs": docs,
        "formulas": formulas,
        "data": data,
        "deps": deps,
    }
    with open(os.path.join(OUT, "_raw.json"), "w", encoding="utf-8") as fh:
        json.dump(raw, fh, ensure_ascii=False, indent=1)

    print(f"files={len(files)} docs={len(docs)} formulas={len(formulas)} data={len(data)}")
    print(f"deps_modules={len(deps['modules'])} "
          f"missing={[m for m, ok in deps['available'].items() if not ok]}")
    print(f"git head={git.get('head_sha', '')[:10]} origin/main={(git.get('origin_main') or '')[:10]} "
          f"in_sync={git.get('local_remote_in_sync')} dirty={git.get('dirty_count')}")
    print(f"→ {os.path.join(OUT, '_raw.json')}")


if __name__ == "__main__":
    main()
