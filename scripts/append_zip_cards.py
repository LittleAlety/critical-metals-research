# -*- coding: utf-8 -*-
"""给已有旧版 CALIBER_CARD 的脚本追加 zip 标准 7 字段块（不替换原有内容）。

CALIBER_CARD（zip 7 字段）
1. 量: 修补脚本数（整数）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 仅计数；每文件独立验证，失败即回滚。
5. 来源: 本仓库 scripts/c210/c211/c212/c215 核心脚本。
6. 独立 n: 独立单位 = 脚本。
7. 阈值: 合格线 = py_compile + ast.parse 双通过。

可复现: python scripts/append_zip_cards.py
"""
import ast
import io
import os
import py_compile
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = '"' * 3

SPECS = [
    ("scripts/c210_key_tests.py",
     '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 通过/失败的测试用例数（整数）；不涉及测量量。
2. 比较方向: 不适用（测试断言，无 A/B 比较）。
3. 符号约定: 不适用（无 log）。
4. 统计: 无推断统计；每个用例为确定性断言。
5. 来源: 用例依据 C210 SCHEMA_SEMANTICS_AUDIT 的 §9 判定；T7/T8 锚定 D16 真实表头（SHA e0e5df5a89f72496...）。
6. 独立 n: 独立单位 = 测试用例（8 个），不是断言个数。
7. 阈值: 预定义合格线 = 全部用例 PASS；任一 FAIL 即整体不通过，不设容忍。'''),

    ("scripts/c211_rebuild_pairs.py",
     '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 配对数（整数）；每条配对的 logα = logD_A − logD_B（log10，无量纲）。
2. 比较方向: A = 原子序数较小者，B = 较大者；logα > 0 表示偏好较轻的 A。不取绝对值、不反转。
3. 符号约定: log10；logD = log10(D)；alpha = D_A / D_B。
4. 统计: 无推断统计（这是数据重建）；五层分级计数；与原 5,923 对逐条 diff。
5. 来源: datasets/raw/D16/au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）；旧版 PAIRS 仅用于 diff。
6. 独立 n: 独立单位 = source reference（31 个）；6,170 对 / 4,761 STRICT 对是派生量，不是独立实验数。
7. 阈值: 五层定义预先固定（STRICT_MIXTURE / STRICT_SINGLE_PROXY / METADATA_MATCHED / APPROX_MATCHED / INVALID）；不事后调整分级标准。'''),

    ("scripts/c212_integrate.py",
     '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 记录数（146 / 346 / 492）；文件级 SHA256；SF 计数（direct 141 / derived 71）。
2. 比较方向: 不适用（去重与整合，无 A/B 方向）。
3. 符号约定: 不适用（无 log；SF 为比值 D_A/D_B）。
4. 统计: 集合运算（missing/extra/交集）；哈希比对；无推断统计。
5. 来源: 两个原始 ZIP（包 A critical_metals_data_pilot.zip、包 B CRST_data_v1.zip）及解压副本；原始归档不改动。
6. 独立 n: 独立单位 = 数据包 + DOI（4 个）；文件数（146/346）不是独立来源数。
7. 阈值: 预定义规则 = 「记录级完全相同才算重复」；direct SF 与 derived SF 永不叠加。'''),

    ("scripts/c215_preregister.py",
     '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 冻结的假设条款数（12 项）；不产生测量量。
2. 比较方向: 主终点方向在冻结时即固定（含醚 → 偏好重稀土，logα 更负）；不因结果调整。
3. 符号约定: log10；logα = logD_A − logD_B，A = 原子序数较小者。
4. 统计: 冻结统计单位（来源）、切分（L3 leave-reference-out）、多重检验策略；不做随机 5-fold 主结论。
5. 来源: D16 xlsx（SHA e0e5df5a89f72496...）+ C211 配对 + C214 身份；冻结产出哈希。
6. 独立 n: 独立单位 = source reference（31）；各层 n 分别标注。
7. 阈值: 显著性水平、效应量阈值、排除规则**全部在看结果前冻结**；任何修改须记录理由与时间。'''),
]

MARK = "CALIBER_CARD（zip 7 字段，2026-12-01 追加）"


def patch(path, card):
    src = io.open(path, encoding="utf-8").read()
    if MARK in src:
        return None, "已追加过"
    lines = src.split("\n")
    starts = [i for i, l in enumerate(lines) if l.strip().startswith(T)]
    if len(starts) < 2:
        return None, "找不到 docstring 边界"
    a, b = starts[0], starts[1]
    new_lines = lines[:b] + ["", card] + lines[b:]
    return "\n".join(new_lines), None


def main():
    ok = 0
    for rel, card in SPECS:
        p = os.path.join(ROOT, rel)
        bak = p + ".bak"
        shutil.copy2(p, bak)
        try:
            out, err = patch(p, card)
            if out is None:
                print(f"  [SKIP] {rel}: {err}")
                os.remove(bak)
                continue
            io.open(p, "w", encoding="utf-8").write(out)
            py_compile.compile(p, doraise=True)
            ast.parse(io.open(p, encoding="utf-8").read())
            print(f"  [OK  ] {rel}")
            ok += 1
            os.remove(bak)
        except Exception as e:
            shutil.move(bak, p)
            print(f"  [FAIL→回滚] {rel}: {str(e)[:90]}")
    print(f"\n追加 {ok}/{len(SPECS)}")
    return 0 if ok == len(SPECS) else 1


if __name__ == "__main__":
    sys.exit(main())
