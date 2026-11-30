#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""更新 SYSTEM_FREEZE.json：反映阳性对照的部分进展 + 依赖已安装。

## 口径卡
1. 量      ：P02 的验收检查项
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：布尔
5. 来源    ：POSITIVE_CONTROL_SEARCH.md + 依赖实测
6. 独立 n  ：1 检查项 = 1 条
7. 阈值    ：见 acceptance_checks
"""
import json
import os
import subprocess
import sys

ROOT = r"F:/偷偷做点东西/Critical-Metals-Research-v0.2"
P02 = os.path.join(ROOT, "outputs", "p02")
PY = sys.executable


def dep_ok(m):
    try:
        r = subprocess.run([PY, "-c", f"import {m}"], capture_output=True, timeout=30)
        return r.returncode == 0
    except Exception:
        return False


def main():
    p = os.path.join(P02, "SYSTEM_FREEZE.json")
    f = json.load(open(p, encoding="utf-8"))

    # 1) 阳性对照：改为部分通过
    f["acceptance_checks"]["positive_control"] = {
        "required": 1,
        "actual": 2,
        "pass": False,
        "status": "PARTIAL",
        "detail": (
            "找到 2 个候选（10.1021/acsomega.6c06153 α≈27 D2EHPA/稀土；"
            "10.1039/d4ra08474h α≈18 Cyanex272类/Dy vs Pr,Nd），"
            "但各只有单条 SF 记录，缺系统条件系列 ⇒ 不构成「可用的阳性对照体系」"
        ),
        "candidates": [
            {"doi": "10.1021/acsomega.6c06153", "alpha": 27,
             "system": "D2EHPA / 稀土", "rank": "首选",
             "caveat": "仅单条 SF，未说明金属对与条件"},
            {"doi": "10.1039/d4ra08474h", "alpha": 18,
             "system": "Cyanex272类 IL / Dy vs Pr,Nd", "rank": "次选",
             "caveat": "离子液体体系，非常规有机相"},
        ],
        "rejected_candidates": [
            {"doi": "10.1039/d4gc01089b", "alpha": "785/312",
             "reason": "Dy/Co 与 Nd/Co —— 跨金属族，非稀土之间"},
            {"doi": "10.1038/s42004-025-01688-y", "alpha": "120/87/11",
             "reason": "Am/Nd、Am/Eu —— 锕系/镧系，非稀土之间"},
            {"doi": "10.1039/d6sc03531k", "alpha": 57,
             "reason": "α 由 DFT ΔΔG 推算，非实测"},
        ],
    }

    # 2) 依赖：已安装
    deps = {m: dep_ok(m) for m in ["rdkit", "scipy", "sklearn", "sympy"]}
    f["dependencies"] = {
        "checked_at": "2026-11-30",
        "installed": {m: ok for m, ok in deps.items()},
        "note": "rdkit/scipy/sklearn 已由用户批准安装并通过 import 验证；sympy 未装",
    }
    f["blockers"] = [b for b in f["blockers"]
                     if b["item"] not in ("温度、相比", "稀释剂", "阳性对照",
                                          "商业萃取剂结构")] + [
        {"item": "温度、相比", "reason": "D01/MARIS 数据源不提供这两列；非遗漏"},
        {"item": "稀释剂", "reason": "两源均只有密度/logP 等溶剂描述符代理"},
        {"item": "阳性对照（部分解决）",
         "reason": "找到 2 个候选但各仅单条 SF，缺系统条件系列"},
        {"item": "商业萃取剂结构", "reason": "Cyanex 系列为专有混合物，无法给 SMILES"},
    ]

    f["updated_2026_11_30"] = {
        "changes": [
            "positive_control: NOT_AVAILABLE → PARTIAL（2 个候选）",
            "dependencies: rdkit/scipy/sklearn 已安装",
        ],
        "still_frozen_false_because": [
            "关键条件覆盖率仍 <80%（D01 无温度/相比）",
            "阳性对照只有单点记录，不构成可用体系",
        ],
    }

    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(f, fh, ensure_ascii=False, indent=1)

    print("SYSTEM_FREEZE.json 已更新")
    print(f"  frozen = {f['frozen']}")
    for k, v in f["acceptance_checks"].items():
        print(f"  {k:22} pass={v['pass']}  {v.get('status','')}")
    print(f"  依赖: {deps}")


if __name__ == "__main__":
    main()
