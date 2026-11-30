# -*- coding: utf-8 -*-
"""同步 zip 点名要求的 .py 交付副本到 outputs/。

CALIBER_CARD
1. 目的: v2.1 zip 的 C210 / C211 交付清单点名要求 `CONDITION_KEY_TESTS.py` 与
         `PAIR_VALIDATION.py`，而本仓库把脚本放在 `scripts/` 下、在 `outputs/` 里
         只放了同名 `.md` 报告。本脚本把权威脚本复制为交付副本。
2. 输入: scripts/c210_key_tests.py, scripts/c211_validate.py
3. 输出: outputs/c210/CONDITION_KEY_TESTS.py, outputs/c211/PAIR_VALIDATION.py
4. 单位: 不涉及。
5. 口径:
   - **复制而非移动** —— `scripts/` 始终是权威版本
   - 副本头部加注「交付副本 / 权威版本在 scripts/」，避免两者漂移时误判
   - 复制后用 `py_compile` 校验语法
6. 局限: 若 `scripts/` 里的脚本改动，需重跑本脚本同步。
7. 可复现: python scripts/sync_py_deliverables.py
"""
import io
import os
import py_compile
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAIRS = [
    ("scripts/c210_key_tests.py", "outputs/c210/CONDITION_KEY_TESTS.py"),
    ("scripts/c211_validate.py", "outputs/c211/PAIR_VALIDATION.py"),
]
HDR = (
    "# -*- coding: utf-8 -*-\n"
    "# 【交付副本】本文件是 `{src}` 的副本，放在此处以满足 v2.1 zip 的交付要求。\n"
    "# 权威版本在 `scripts/` 下；若两者不一致，以 scripts/ 为准。\n"
    "# 同步方式: python scripts/sync_py_deliverables.py\n\n"
)


def main():
    n_ok = 0
    for src, dst in PAIRS:
        sp, dp = os.path.join(ROOT, src), os.path.join(ROOT, dst)
        if not os.path.exists(sp):
            print(f"  [SKIP] 源不存在: {src}")
            continue
        body = io.open(sp, encoding="utf-8").read().split("\n")
        if body and body[0].startswith("# -*- coding"):
            body = body[1:]
        io.open(dp, "w", encoding="utf-8").write(HDR.format(src=src) + "\n".join(body))
        try:
            py_compile.compile(dp, doraise=True)
            ok = "OK"
            n_ok += 1
        except Exception as e:
            ok = f"FAIL {type(e).__name__}"
        print(f"  [{ok:4s}] {dst}  ({os.path.getsize(dp)} B)")
    print(f"\n同步 {n_ok}/{len(PAIRS)} 个 .py 交付副本")
    return 0 if n_ok == len(PAIRS) else 1


if __name__ == "__main__":
    sys.exit(main())
