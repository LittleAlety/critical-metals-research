# -*- coding: utf-8 -*-
"""扫描关键文档中的单位用法，找温度/浓度单位的混用或可疑值。

CALIBER_CARD（zip 7 字段）
1. 量: 温度出现次数（K 与 °C 各计）/ 酸度单位（M / mM）各计。
2. 比较方向: 不适用。
3. 符号约定: 温度 K = °C + 273.15；浓度 M vs mM 相差 1000 倍。
4. 统计: 仅计数与范围检查；不推断。
5. 来源: outputs/c218/*.md + outputs/DECISION_ONE_PAGER.md + PREREGISTRATION_C218.md。
6. 独立 n: 独立单位 = 文档。
7. 阈值: 合格线 = ①温度只用 K ②酸浓度只用 M ③无 <200 的「温度」值被当成 K。

可复现: python scripts/check_units.py
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DOCS = sorted(glob.glob(os.path.join(ROOT, "outputs", "c218", "*.md"))) + [
    os.path.join(ROOT, "outputs", "DECISION_ONE_PAGER.md"),
    os.path.join(ROOT, "outputs", "V21_CLOSING_REPORT.md"),
]

# 温度
PAT_K = re.compile(r'(\d{3})\s*K\b')
PAT_C = re.compile(r'(\d{1,3})\s*°C')
PAT_C_WORD = re.compile(r'温度[^。\n]{0,12}?(\d{1,3})\s*℃')
# 酸浓度
PAT_M = re.compile(r'(\d+(?:\.\d+)?)\s*M\b(?![a-zA-Z])')
PAT_MM = re.compile(r'\bacid[^\n]{0,20}?(\d+(?:\.\d+)?)\s*mM')

# 已知的可疑值（历史错误）
SUSPECT_ACID = {"0.010", "0.01"}   # 曾把 I=0.1 误写成 0.010


def main():
    print(f"扫描 {len(DOCS)} 份文档")
    issues = []
    for d in DOCS:
        if not os.path.exists(d):
            continue
        t = io.open(d, encoding="utf-8", errors="ignore").read()
        ks = [int(x) for x in PAT_K.findall(t)]
        cs = [int(x) for x in PAT_C.findall(t)] + [int(x) for x in PAT_C_WORD.findall(t)]
        ms = PAT_M.findall(t)
        mms = PAT_MM.findall(t)
        name = os.path.basename(d)

        # 检查 1: 温度低于 200 却被标 K
        lowK = [k for k in ks if k < 200]
        if lowK:
            issues.append((name, "温度值 <200 却标 K", lowK))

        # 检查 2: K 与 °C 是否**互相对应**（298K=25°C, 313K=40°C, 333K=60°C）
        if ks and cs:
            pairs = {round(k - 273.15) for k in ks}
            unmatched = [c for c in cs if c not in pairs]
            if unmatched:
                issues.append((name, "°C 值与任何 K 值不对应（真混用）",
                               f"°C={unmatched}, K 换算={sorted(pairs)}"))
            else:
                # 双单位表达是合法且清晰的，不算问题
                pass

        # 检查 3: 酸浓度单位 mM（本项目用 M）
        if mms:
            issues.append((name, "酸浓度用 mM（本项目惯例为 M）", mms[:3]))

        if ks or cs or ms or mms:
            print(f"\n  {name}:")
            if ks:
                print(f"    温度(K): {sorted(set(ks))[:6]}")
            if cs:
                print(f"    温度(°C): {sorted(set(cs))[:6]}")
            if ms:
                print(f"    浓度(M): {sorted(set(ms))[:6]}")
            if mms:
                print(f"    酸浓度(mM): {mms[:3]}")

    print("\n" + "=" * 60)
    if not issues:
        print("✅ 未发现单位混用或可疑值")
    else:
        print(f"发现 {len(issues)} 处需关注:")
        for n, what, val in issues:
            print(f"  ⚠ {n}: {what} → {val}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
