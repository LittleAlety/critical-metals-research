# -*- coding: utf-8 -*-
"""给剩余 9 个关键脚本追加 zip 标准 7 字段 CALIBER_CARD（追加式，带备份回滚）。

CALIBER_CARD（zip 7 字段）
1. 量: 修补脚本数（整数）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 仅计数；每文件独立双验证（py_compile + ast.parse），失败即回滚。
5. 来源: 本仓库 scripts/ 下的核心/中间脚本。
6. 独立 n: 独立单位 = 脚本。
7. 阈值: 合格线 = 双验证通过且 7 字段齐全。

可复现: python scripts/append_zip_cards_round2.py
"""
import ast
import io
import os
import py_compile
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = '"' * 3
MARK = "CALIBER_CARD（zip 7 字段，2026-12-01 追加）"

SPECS = [
    ("scripts/c210_phase0_freeze.py", '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 哈希条目数 / 文件数 / 环境版本字符串；不产生测量量。
2. 比较方向: 不适用（状态快照）。
3. 符号约定: SHA256 十六进制；无 log。
4. 统计: 无推断统计；哈希比对为确定性。
5. 来源: Git HEAD/远端、两份原始 ZIP、D16 xlsx、环境版本。
6. 独立 n: 独立单位 = 被冻结的对象（数据包 2 / 原始文件 17 / 脚本 N）。
7. 阈值: 无显著性阈值；合格线 = 所有记录项均可复查且哈希一致。'''),

    ("scripts/c211_validate.py", '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 通过/失败的验证项数（12 项）。
2. 比较方向: A = 原子序数较小者；logα > 0 表示偏好较轻的 A。不取绝对值。
3. 符号约定: log10；logα = logD_A − logD_B。
4. 统计: 无推断统计；**从原始 SI 独立重算**，不复用重建脚本的中间结果。
5. 来源: datasets/raw/D16/au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）+ outputs/c211/PAIRS_REBUILT.csv。
6. 独立 n: 独立单位 = source reference（31）。
7. 阈值: 预定义合格线 = 12/12 全 PASS；任一 FAIL 即整体不通过。'''),

    ("scripts/c213_targeted.py", '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 候选记录数（54）/ 尝试次数 / 获取状态计数；新数据条数。
2. 比较方向: 不适用（检索与可获取性判定）。
3. 符号约定: 不适用。
4. 统计: 仅计数；**不把搜到的论文数当已获得数据量**。
5. 来源: Europe PMC / OpenAlex / J-STAGE / SciELO；每条记 DOI + 页/表/图 + 许可 + 访问状态。
6. 独立 n: 独立单位 = 来源（DOI），不是 PDF 文件数。
7. 阈值: 付费墙/登录墙记 BLOCKED 且**不绕过**；无「搜到即算获得」的宽松判定。'''),

    ("scripts/c214_ligand_identity.py", '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 登记条数（124 = 93 ECFP + 31 命名）；有 SMILES 的条数（5）。
2. 比较方向: 不适用（身份恢复）。
3. 符号约定: 不适用。
4. 统计: 仅计数；交叉验证（如 TBP 的 RDKit MW 与 SI 描述符是否一致）。
5. 来源: D16 xlsx 的 RDKit 描述符 + 文献结构图/SI；不引入外部不可验证结构。
6. 独立 n: 独立单位 = ECFP 子结构类别（93），**不是 93 个配体**（9/93 类跨分子量）。
7. 阈值: **C4 违规必须 = 0**（无一条结构由 ECFP 反推）；不确定结构留 UNKNOWN；商业混合物不赋唯一 SMILES。'''),

    ("scripts/c215b_identifiability.py", '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 各金属对的「同时含两组配体的来源数」与「组内配对数」（整数）。
2. 比较方向: 不适用（**只数 n，不估效应**）。
3. 符号约定: 不适用。
4. 统计: **只做计数与分组重叠统计，不估计任何效应量** ⇒ 因此不构成「看结果后改设计」。
5. 来源: outputs/c211/PAIRS_REBUILT.csv + c214 身份登记。
6. 独立 n: 独立单位 = source reference；5 个金属对各自统计。
7. 阈值: 预定义判定 = 「至少 1 个来源同时含两组」为可识别前提；实测 5 个金属对全部只有 1 个来源（内 2 对）⇒ 判 `H1_NOT_IDENTIFIABLE_WITHIN_SOURCE`。'''),

    ("scripts/c217_la_single_source.py", '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 含醚 vs 无醚的 logD / logα 差值（log10）；配对偏移量。
2. 比较方向: A = 原子序数较小者；logα > 0 表示偏好较轻的 A。不取绝对值。
3. 符号约定: log10；logα = logD_A − logD_B；方向预测（含醚更负）在预注册中已冻结。
4. 统计: 单来源内配对符号检验；独立单位 = **2 个配体**（不是 91 个金属对）。
5. 来源: datasets/raw/D16/au2c00122_si_002.xlsx（只读）+ outputs/c211/PAIRS_REBUILT.csv + c215 冻结件。
6. 独立 n: **2 个配体**（唯一可做来源内对照的来源 ref=5）。
7. 阈值: 预注册 v3 §19 已冻结算法与判定；**不事后调整**。'''),

    ("scripts/c210_aicd_dipole_test.py", '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 候选公式命中率（0–1）；|候选值 − aicd| 的绝对值。
2. 比较方向: 不适用（公式检验）。
3. 符号约定: 偶极矩按 SI 原始单位（未标注）；比值为体积比。
4. 统计: 仅命中计数；无推断统计。
5. 来源: datasets/raw/D16/au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 独立单位 = 公式（10 种），不是行数（1,202 行）。
7. 阈值: 命中容差预定义 |差| < 0.02；实测 10 种公式全部 0/1202 ⇒ 维持 BLOCKED。'''),

    ("scripts/c218_sample_size_recalc.py", '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 所需重复数 n（整数）；样品数；相对成本倍数。
2. 比较方向: 各方案相对现状的倍数；不反转。
3. 符号约定: log10；SE(logα) = sqrt(2/n)·RSD/ln10。
4. 统计: 80% power、α=0.05 双侧；z 值 1.96 + 0.8416 = 2.8016。
5. 来源: 效应量来自 D16 实测跨来源中位 logα（Nd/Dy 0.048 等）；RSD 假设 2/3/5/10%。
6. 独立 n: 独立单位 = 金属对（3 个）；RSD 档 4 档。
7. 阈值: 预定义判定 SE ≤ 效应/2.8016；**成本为相对量，绝对预算 UNKNOWN_NEEDS_QUOTE（未询价）**。'''),

    ("scripts/c218_build_powered_matrix.py", '''CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 矩阵行数（30）/ 测量数（60）/ 每单元 pH 点数（3）/ 斜率自由度（4）。
2. 比较方向: 主对比 E1(TODGA) vs E3(TDGA)；E2(MIDOA) 仅探索，不参与判读。
3. 符号约定: log10；logα = logD_Nd − logD_Dy（同一 pH、同一批次内配对）。
4. 统计: 每 pH 点 n=4（2 批次 × 2 重复）；RSD ≤2% 时 SE(logα)=0.0061。
5. 来源: 效应量与样本量依据 c218_sample_size_recalc 与 D16 实测。
6. 独立 n: 独立单位 = **批次**（主对比 2 批 / E2 1 批）。
7. 阈值: 预定义可检出下限 |Δlogα| ≥ 0.05（RSD 2%、n=4、80% power）；`pH_eq` 全空 + `blind_id` 不含配体 ID（脚本断言）。'''),
]


def patch(path, card):
    src = io.open(path, encoding="utf-8").read()
    if MARK in src:
        return None, "已追加"
    lines = src.split("\n")
    starts = [i for i, l in enumerate(lines) if l.strip().startswith(T)]
    if len(starts) < 2:
        return None, "无 docstring 边界"
    b = starts[1]
    return "\n".join(lines[:b] + ["", card] + lines[b:]), None


def main():
    ok = 0
    for rel, card in SPECS:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print(f"  [MISS] {rel}")
            continue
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
            print(f"  [FAIL→回滚] {rel}: {str(e)[:80]}")
    print(f"\n追加 {ok}/{len(SPECS)}")
    return 0 if ok == len(SPECS) else 1


if __name__ == "__main__":
    sys.exit(main())
