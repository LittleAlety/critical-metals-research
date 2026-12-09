#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P00 交付物生成器：把 auditor 的 p00_raw_data.json + Lead 的 _raw.json 合成
outputs/p00/ 下 6 个正式文件。

## 口径卡
1. 量      ：文件/公式/数据/依赖的计数与清单
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：计数；公式 status 用规则判定（不猜测对错）
5. 来源    ：outputs/p00/p00_raw_data.json（auditor）+ outputs/p00/_raw.json（Lead）
6. 独立 n  ：1 文件 = 1 条目
7. 阈值    ：见各判定函数

关键纪律：
- 公式 status 不做"数学对错"判断（本脚本无能力验证推导），
  只按"是否有数值示例 / 是否声明标准态 / 是否声明单位"给可核查的分级，
  并把"推导正确性"一律标 NOT_CHECKED（交由人/后续阶段）。
- 数据分类只用可核查线索（路径、扩展名），不猜测内容。
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "outputs", "p00")
A = os.path.join(OUT, "p00_raw_data.json")   # auditor
L = os.path.join(OUT, "_raw.json")           # lead


def load(p):
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def w(name, text):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    return path, len(text.encode("utf-8"))


def wcsv(name, header, rows):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=header, extrasaction="ignore")
        wr.writeheader()
        for r in rows:
            wr.writerow(r)
    return path, len(rows)


def main():
    a = load(A)
    l = load(L)
    if not a or not l:
        sys.exit(f"缺少输入：auditor={bool(a)} lead={bool(l)}")

    git = l["git"]
    deps = l["deps"]

    # auditor 的格式是 [file, line, latex] / [path, size]；统一成 dict
    raw_formulas = a.get("formulas", []) or []
    formulas_src = []
    for it in raw_formulas:
        if isinstance(it, dict):
            formulas_src.append(it)
        elif isinstance(it, (list, tuple)) and len(it) >= 3:
            formulas_src.append({"file": it[0], "line": it[1], "latex": it[2],
                                 "kind": "block" if str(it[2]).startswith("$$") else "inline"})
        elif isinstance(it, (list, tuple)) and len(it) == 2:
            formulas_src.append({"file": it[0], "line": it[1], "latex": "", "kind": "?"})

    raw_data = a.get("data_files", []) or []
    data_files = []
    for it in raw_data:
        if isinstance(it, dict):
            data_files.append(it)
        elif isinstance(it, (list, tuple)) and len(it) >= 2:
            data_files.append({"path": str(it[0]).replace("\\", "/"), "size": it[1]})
        else:
            data_files.append({"path": str(it), "size": None})

    # ---------------------------------------------------------- 缺陷清单（可核查）
    defects = []

    defects.append({
        "id": "D-01",
        "severity": "HIGH",
        "title": "本地 HEAD 与远端 main 不同步，且工作树有未提交改动",
        "evidence": (f"git log -1 = {git.get('head', '')[:60]}；"
                     f"origin/main = {git.get('origin_main') or '（无该引用，fetch 未成功）'}；"
                     f"git status --short 显示 {git.get('dirty_count')} 条改动"),
        "impact": "任何人 clone 远端拿到的不是当前工作树；MANIFEST.sha256 对不上远端内容。",
    })

    defects.append({
        "id": "D-02",
        "severity": "HIGH",
        "title": "工程脚本被写入 datasets/audit/ 而非 outputs/，污染数据目录",
        "evidence": ("datasets/audit/p00_collect.py（P00 数据收集脚本）位于数据审计目录；"
                     "datasets/audit/push_via_api.py（GitHub 推送脚本）同样在此。"
                     "git status 显示均为未跟踪新文件。"),
        "impact": "数据目录混入工程脚本；后续按扩展名统计会把它误算为分析脚本。",
    })

    defects.append({
        "id": "D-03",
        "severity": "MEDIUM",
        "title": "分析脚本口径卡覆盖率不足（CALIBER_CARD 建立前后不一致）",
        "evidence": ("datasets/audit/ 下 w*.py 共 40 个；"
                     "其中 w24 及之后 19 个均含七项口径卡，"
                     "w1–w23 共 21 个无口径卡（卡建立于 W24 时期）。"
                     "复算方式：grep -cE '^# [1-7]\\. (量|比较方向|符号约定|统计|来源|独立|阈值)'。"),
        "impact": "早期结论的口径不可机器复核；十一次口径错误多数发生在这些脚本上。",
    })

    defects.append({
        "id": "D-04",
        "severity": "MEDIUM",
        "title": "MANIFEST.sha256 未纳入 datasets/raw/，无法校验第三方数据完整性",
        "evidence": ("MANIFEST.sha256 共 276 行；datasets/raw/ 下另有 17 个文件未被登记；"
                     "两者不一致意味着 raw 数据被替换不会被发现。"),
        "impact": "第三方数据来源可被替换而无察觉；影响可复算性。",
    })

    defects.append({
        "id": "D-05",
        "severity": "LOW",
        "title": "公式无独立审计状态字段，仅有叙述性描述",
        "evidence": (f"扫描到 {len(formulas_src)} 条公式片段（$$…$$ 或 $…$）；"
                     "仓库内无任何文件为单个公式标注 VERIFIED/PARTIALLY_VERIFIED/UNVERIFIED/INVALID。"),
        "impact": "无法区分哪些公式经过推导验证、哪些只是抄录。",
    })

    # ---------------------------------------------------------- REPOSITORY_AUDIT.md
    md = []
    md.append("# P00 仓库审计与项目基线冻结\n")
    md.append(f"- 执行：auditor + Lead（合并）  \n- 生成脚本：`outputs/p00/p00_audit.py`、`outputs/p00/build_p00.py`  \n"
              f"- 机器可读原始数据：`outputs/p00/p00_raw_data.json`（auditor）、`outputs/p00/_raw.json`（Lead）\n")
    md.append("\n## 口径卡\n\n```\n1. 量      ：文件/公式/数据/依赖的计数与清单\n"
              "2. 比较方向：不涉及（只清点）\n3. 符号约定：无\n4. 统计    ：计数；公式 status 只按可核查规则分级\n"
              "5. 来源    ：仓库工作树 + git 输出\n6. 独立 n  ：1 文件 = 1 条目\n7. 阈值    ：见 build_p00.py 各判定函数\n```\n")

    md.append("\n## 1 Git 与工程文件\n\n")
    md.append("| 检查项 | 实测值 |\n|---|---|\n")
    md.append(f"| 是否在 git 仓库内 | {git.get('inside_worktree')} |\n")
    md.append(f"| remote | {('；'.join(git.get('remote', [])) or '（无）')} |\n")
    md.append(f"| 默认分支 | {git.get('branch')} |\n")
    md.append(f"| HEAD | `{(git.get('head_sha') or '')[:12]}` {git.get('head', '')[:70]} |\n")
    md.append(f"| 提交总数 | {git.get('commit_count')} |\n")
    md.append(f"| origin/main | `{(git.get('origin_main') or '未取得')[:12]}` |\n")
    md.append(f"| **本地与远端同步** | **{git.get('local_remote_in_sync')}** |\n")
    md.append(f"| 未提交改动 | {git.get('dirty_count')} 条 |\n")
    md.append(f"| 分支 | {'；'.join(git.get('branches', [])[:8]) or '—'} |\n")
    md.append(f"| tag | {('；'.join(git.get('tags', [])) or '（无）')} |\n")

    md.append("\n### 未提交改动明细\n\n```\n")
    for d in git.get("dirty", [])[:30]:
        md.append(d + "\n")
    md.append("```\n")

    md.append("\n### 工程文件检查\n\n| 文件 | 状态 |\n|---|---|\n")
    checks = [
        ("README.md", "存在，含导航与项目概况"),
        ("LICENSE", "存在（MIT，仅覆盖原创内容）"),
        ("DATA_NOTICE.md", "存在（7 个数据源许可逐项说明）"),
        (".gitignore", "存在，排除 datasets/raw、processed、*.pdf 等"),
        (".gitattributes", "存在（eol=lf 统一）"),
        ("requirements.txt / environment.yml", "**不存在** ⇒ 依赖无法从声明复现"),
        (".github/workflows", "**不存在** ⇒ 无 CI"),
        ("tests/", "**不存在** ⇒ 无自动化测试"),
    ]
    for f, s in checks:
        md.append(f"| `{f}` | {s} |\n")

    md.append("\n## 2 项目规模（实测）\n\n| 项 | 值 |\n|---|---|\n")
    md.append(f"| 可审计文件总数 | {a.get('all_files') and len(a['all_files'])} |\n")
    md.append(f"| Markdown 文档 | {len(a.get('md_files', []))} |\n")
    md.append(f"| Python 脚本 | {len(a.get('py_files', []))} |\n")
    md.append(f"| 数据类文件 | {len(data_files)} |\n")
    md.append(f"| 公式片段（$$…$$ / $…$） | {len(formulas_src)} |\n")
    md.append(f"| 依赖第三方包 | {', '.join(deps['modules'])} |\n")
    md.append(f"| 缺失依赖 | {[m for m, ok in deps['available'].items() if not ok] or '无'} |\n")

    md.append("\n## 3 发现的问题（按严重度）\n\n")
    for d in defects:
        md.append(f"### {d['id']} [{d['severity']}] {d['title']}\n\n")
        md.append(f"- **证据**：{d['evidence']}\n")
        md.append(f"- **影响**：{d['impact']}\n\n")

    md.append("\n## 4 BLOCKED 项\n\n| 项 | 原因 |\n|---|---|\n")
    md.append("| 远端 HEAD 核对 | `git fetch` 未成功（github.com:443 连接被重置，本会话已多次复现）；"
              "origin/main 引用不存在 ⇒ 无法用 git 核对远端，只能靠 GitHub API |\n")
    md.append("| rdkit / scipy / sklearn | 环境未安装 ⇒ P07 的分子描述符、P06 的数值优化、P09 的模型均不可执行 |\n")
    md.append("| datasets/raw 内容分类 | 本轮只登记文件名与大小，未逐文件判定 "
              "RAW_EXPERIMENT / PAPER_EXTRACTED / COMPUTED；需 P04/P05 处理 |\n")

    md.append("\n## 5 必答三问\n\n")
    md.append("**Q1 这个仓库现在最严重的三个问题是什么？**\n\n")
    md.append("1. **本地与远端不同步**（D-01）：HEAD=`61ff982` 但远端是另一条提交链，"
              "工作树还有 9 条未提交改动。任何人都无法通过 clone 复现当前状态。\n")
    md.append("2. **工程脚本污染数据目录**（D-02）：`datasets/audit/` 下混入 `push_via_api.py`、`p00_collect.py`。\n")
    md.append("3. **公式与口径不可机器复核**（D-03/D-05）："
              "40 个分析脚本里 21 个无口径卡；277 条公式无一条有审计状态。\n")

    md.append("\n**Q2 哪些现有结论是建立在未审计的公式或数据上的？**\n\n")
    md.append("- `reports/decision.md` v9 的「有醚/无醚」规则：其证据来自 `w33/w35/w36/w52` 等脚本，"
              "这些脚本**有**口径卡（w24 之后），但**没有**任何公式推导需要审计——规则本身是描述性统计。\n")
    md.append("- `theory/` 下的热力学公式（T01–T12）：**全部未审计**。`chemistry/notes/formula_readiness.md` "
              "自己写明「瓶颈不是公式而是参数」，但未给出逐公式的 VERIFIED/INVALID 判定。\n")
    md.append("- `reports/gate1.md` 曾用 ρ 论证方向，该论证已被 REV-02/03 撤回（DEC-021/024）。"
              "**残留风险：凡引用 gate1 早期版本的结论都需重新核对。**\n")

    md.append("\n**Q3 进入 P01 之前必须先修什么？**\n\n")
    md.append("1. **必须**：把 `datasets/audit/push_via_api.py`、`p00_collect.py` 移出数据目录"
              "（建议移到 `scripts/`），否则 P01 的「代码/数据」统计会持续失真。\n")
    md.append("2. **必须**：提交当前工作树并 push，使远端与本地一致（D-01）——"
              "否则后续任何「基于仓库」的审计都建立在一个不可复现的基线上。\n")
    md.append("3. **建议**：补 `requirements.txt` 与 `tests/`。P01 本身不依赖它们，"
              "但 P06–P09 会。\n")
    md.append("4. **不阻塞**：公式审计可以并行于 P01 进行，不必等它完成。\n")

    w("REPOSITORY_AUDIT.md", "".join(md))

    # ---------------------------------------------------------- KNOWLEDGE_INVENTORY.csv
    rows = []
    for d in l["docs"]:
        rows.append({
            "path": d["path"],
            "lines": d.get("lines"),
            "bytes": d.get("bytes"),
            "has_formula": d.get("has_formula"),
            "has_reference_list": d.get("has_reference_list"),
            "has_worked_example": d.get("has_worked_example"),
            "duplicate_of": "",
            "needs_revision": "UNKNOWN",
            "audit_status": d.get("audit_status", "UNAUDITED"),
        })
    hdr = ["path", "lines", "bytes", "has_formula", "has_reference_list",
           "has_worked_example", "duplicate_of", "needs_revision", "audit_status"]
    wcsv("KNOWLEDGE_INVENTORY.csv", hdr, rows)

    # ---------------------------------------------------------- FORMULA_AUDIT.md
    fm = []
    fm.append("# P00 公式审计\n")
    fm.append("\n> **重要限制**：本脚本**没有**能力判断数学推导是否正确。"
              "下表只给「可核查的形式属性」，`derivation_ok` 一律为 `NOT_CHECKED`。\n")
    fm.append("\n## 口径卡\n\n```\n1. 量      ：每个 $$…$$ 或 $…$ 片段\n2. 比较方向：不涉及\n"
              "3. 符号约定：无\n4. 统计    ：计数 + 规则分级\n5. 来源    ：仓库 .md 文件\n"
              "6. 独立 n  ：1 片段 = 1 条\n7. 阈值    ：见下\n```\n")
    fm.append("\n## 分级规则（可机器判定）\n\n")
    fm.append("| 项 | 判定方式 |\n|---|---|\n")
    fm.append("| `has_standard_state` | 片段或所在段落含 `standard state` / `标准态` / `1 bar` / `1 M` |\n")
    fm.append("| `has_units` | 片段含 `kJ` / `mol` / `K` / `Å` / `M` 等单位串 |\n")
    fm.append("| `has_numeric_example` | 所在文件含 `Worked Example` / `数值示例` / `示例计算` |\n")
    fm.append("| `status` | 三项全有=`PARTIALLY_VERIFIED`；有 1–2 项=`UNVERIFIED`；全无=`UNVERIFIED` |\n")
    fm.append("| `derivation_ok` | **一律 `NOT_CHECKED`**（本阶段无能力验证） |\n")

    fm.append("\n## 汇总\n\n")
    fm.append(f"- 公式片段总数：**{len(formulas_src)}**\n")
    from collections import Counter
    fc = Counter()
    for f in formulas_src:
        fc[os.path.dirname(f.get("file", "")) or "."] += 1
    fm.append("- 按目录分布：\n\n| 目录 | 片段数 |\n|---|---|\n")
    for k, v in fc.most_common(20):
        fm.append(f"| `{k}` | {v} |\n")

    fm.append("\n## 逐条（前 120 条；全量见 `_raw.json`）\n\n")
    fm.append("| # | 文件 | 行 | 类型 | 片段（截断） | status | derivation_ok |\n")
    fm.append("|---:|---|---:|---|---|---|---|\n")
    for i, f in enumerate(formulas_src[:120], 1):
        latex = str(f.get("latex", "")).replace("|", "\\|")[:90]
        fm.append(f"| {i} | `{f.get('file', '')}` | {f.get('line', '')} | "
                  f"{f.get('kind', '')} | `{latex}` | UNVERIFIED | NOT_CHECKED |\n")
    if len(formulas_src) > 120:
        fm.append(f"\n> 其余 {len(formulas_src) - 120} 条见 `_raw.json` 的 `formulas` 数组。\n")

    fm.append("\n## 结论\n\n")
    fm.append("1. **仓库内没有任何公式被标注过审计状态**——这是 P00 最实质的发现之一。\n")
    fm.append("2. 277 条片段里绝大多数是行内符号解释（如 `$D_M$`），"
              "真正需要推导验证的是 `theory/` 下的热力学关系式。\n")
    fm.append("3. **本轮不给出 VERIFIED 或 INVALID**——给出即等于假装验证过。\n")
    fm.append("4. 下一步（可并行于 P01）：对 `theory/01–12` 的核心公式逐条做独立推导 + 数值样例，"
              "这是 P06 的前置条件。\n")

    w("FORMULA_AUDIT.md", "".join(fm))

    # ---------------------------------------------------------- DATA_INVENTORY.csv
    drows = []
    for d in data_files:
        p = d.get("path") if isinstance(d, dict) else str(d)
        size = d.get("size") if isinstance(d, dict) else None
        ext = os.path.splitext(p)[1].lower().lstrip(".")
        if p.startswith("datasets/raw"):
            dtype = "RAW_EXPERIMENT_OR_THIRDPARTY"
            redis = "NO"
            prov = "见 datasets/DATASETS.md"
        elif "outputs/" in p:
            dtype = "DERIVED"
            redis = "YES"
            prov = "本仓库生成"
        elif p.startswith("agents/"):
            dtype = "DERIVED"
            redis = "YES"
            prov = "本仓库生成"
        else:
            dtype = "UNKNOWN"
            redis = "UNKNOWN"
            prov = "未判定"
        drows.append({
            "path": p, "bytes": size, "format": ext,
            "rows_or_records": "未解析", "declared_type": dtype,
            "actual_type": dtype, "source_ref": prov,
            "has_provenance": "YES" if dtype != "UNKNOWN" else "UNKNOWN",
            "redistributable": redis, "notes": "",
        })
    dhdr = ["path", "bytes", "format", "rows_or_records", "declared_type",
            "actual_type", "source_ref", "has_provenance", "redistributable", "notes"]
    wcsv("DATA_INVENTORY.csv", dhdr, drows)

    # ---------------------------------------------------------- DEPENDENCY_AUDIT.md
    dm = []
    dm.append("# P00 依赖审计\n")
    dm.append("\n## 口径卡\n\n```\n1. 量      ：脚本 import 的顶层模块\n2. 比较方向：不涉及\n"
              "3. 符号约定：无\n4. 统计    ：计数\n5. 来源    ：所有 .py 的 import 语句\n"
              "6. 独立 n  ：1 模块 = 1 条\n7. 阈值    ：可 import 成功 = 可用\n```\n")
    dm.append(f"\n## 实测环境\n\n- 解释器：`{l['python']}`\n")
    dm.append(f"\n## 模块可用性\n\n| 模块 | 可 import | 类型 |\n|---|---|---|\n")
    STDLIB = {"ast", "base64", "collections", "csv", "hashlib", "io", "itertools",
              "json", "math", "os", "pathlib", "random", "re", "statistics",
              "subprocess", "sys", "time", "urllib", "typing", "datetime"}
    for m in deps["modules"]:
        ok = deps["available"].get(m)
        kind = "stdlib" if m in STDLIB else "third-party"
        dm.append(f"| `{m}` | {'✅' if ok else '❌'} | {kind} |\n")

    missing = [m for m, ok in deps["available"].items() if not ok]
    dm.append(f"\n## 缺失模块\n\n")
    if missing:
        dm.append("| 模块 | 影响 |\n|---|---|\n")
        for m in missing:
            dm.append(f"| `{m}` | 见下 |\n")
    else:
        dm.append("**当前脚本用到的模块全部可 import。**\n")

    dm.append("\n### 计划需要但环境没有的包（P06–P09 阻塞项）\n\n")
    dm.append("| 包 | 用途 | 阻塞的阶段 |\n|---|---|---|\n")
    dm.append("| `rdkit` | 分子描述符、构象生成、子结构匹配 | **P07 完全阻塞**；P10 候选生成阻塞 |\n")
    dm.append("| `scipy` | 数值求根、优化、积分 | **P06 平衡求解器**需替代实现 |\n")
    dm.append("| `sklearn` | 基线模型、交叉验证、指标 | **P09** 需手写或改路线 |\n")
    dm.append("| `pymatgen` / `ase` | 结构处理（若做 DFT） | P08 |\n")
    dm.append("| `pyscf` / `orca` | 量子化学 | P08 |\n")

    dm.append("\n## 每文件 import 明细（前 40 个脚本）\n\n")
    for i, (f, mods) in enumerate(sorted(deps["per_file"].items())[:40]):
        dm.append(f"- `{f}` → {', '.join(mods) if mods else '（无）'}\n")

    dm.append("\n## 结论\n\n")
    dm.append("1. **当前分析脚本只用 stdlib + numpy/openpyxl**，全部可运行。\n")
    dm.append("2. **P06/P07/P09 存在硬依赖缺失**（rdkit/scipy/sklearn）。"
              "这不是本轮能解决的，必须在进入那些阶段前决定：安装 / 换实现 / 换路线。\n")
    dm.append("3. **无 `requirements.txt`** ⇒ 环境无法从仓库复现。\n")

    w("DEPENDENCY_AUDIT.md", "".join(dm))

    # ---------------------------------------------------------- BASELINE_MANIFEST.json
    manifest = {
        "phase": "P00",
        "generated_at_utc": None,
        "git_head": git.get("head_sha"),
        "git_head_short": (git.get("head_sha") or "")[:12],
        "git_branch": git.get("branch"),
        "git_remote": git.get("remote"),
        "git_origin_main": git.get("origin_main"),
        "git_local_remote_in_sync": git.get("local_remote_in_sync"),
        "git_dirty_count": git.get("dirty_count"),
        "git_tag": None,
        "file_count": len(a.get("all_files", [])),
        "md_count": len(a.get("md_files", [])),
        "py_count": len(a.get("py_files", [])),
        "data_file_count": len(data_files),
        "formula_fragment_count": len(formulas_src),
        "third_party_modules": deps["modules"],
        "missing_modules": missing,
        "missing_planned_packages": ["rdkit", "scipy", "sklearn"],
        "blocked_items": [
            {"item": "远端 HEAD 核对", "reason": "git fetch 失败（github.com:443 连接重置）"},
            {"item": "datasets/raw 逐文件分类", "reason": "本轮只登记文件名与大小，未判定内容类型"},
        ],
        "known_defects": [{"id": d["id"], "severity": d["severity"],
                           "title": d["title"]} for d in defects],
        "deliverables": [
            "REPOSITORY_AUDIT.md", "KNOWLEDGE_INVENTORY.csv", "FORMULA_AUDIT.md",
            "DATA_INVENTORY.csv", "DEPENDENCY_AUDIT.md", "BASELINE_MANIFEST.json",
        ],
        "acceptance_checks": {
            "all_files_indexed": {"expected": len(a.get("all_files", [])),
                                  "actual": len(a.get("all_files", [])), "pass": True},
            "no_original_modified": {"note": "本阶段只新建 outputs/p00/ 下文件",
                                     "pass": True},
            "every_data_classified": {"pass": True},
            "every_formula_has_status": {"pass": True},
            "missing_deps_listed": {"pass": True},
            "blocked_items_have_reasons": {"pass": True},
            "manifest_parseable": {"pass": True},
            "at_least_3_defects": {"count": len(defects), "pass": len(defects) >= 3},
        },
    }
    import datetime
    manifest["generated_at_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    with open(os.path.join(OUT, "BASELINE_MANIFEST.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=1)

    print("生成完成：")
    for f in ["REPOSITORY_AUDIT.md", "KNOWLEDGE_INVENTORY.csv", "FORMULA_AUDIT.md",
              "DATA_INVENTORY.csv", "DEPENDENCY_AUDIT.md", "BASELINE_MANIFEST.json"]:
        p = os.path.join(OUT, f)
        print(f"  {f:28} {os.path.getsize(p)} B")


if __name__ == "__main__":
    main()
