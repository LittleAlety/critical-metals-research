# -*- coding: utf-8 -*-
"""逐个给剩余 c217 脚本补 zip 标准 7 字段 CALIBER_CARD，每次改完立即 py_compile 验证。

CALIBER_CARD（zip 7 字段）
1. 量: 修补的脚本数（整数）；不涉及测量量。
2. 比较方向: 不适用。
3. 符号约定: 不适用（无 log）。
4. 统计: 仅计数；**每个文件独立验证**，任一失败即停止并回滚该文件。
5. 来源: 本仓库 scripts/c217_*.py 头部；卡片内容依据各脚本实际产出（见各卡「量」）。
6. 独立 n: 独立单位 = 脚本。
7. 阈值: 合格线 = 该文件 py_compile 通过；未达则该文件回滚到原文。

可复现: python scripts/fix_c217_cards_round2.py
"""
import io
import os
import py_compile
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRIPLE = '"' * 3

SPECS = [
    ("scripts/c217_b1_no_lnc.py",
     '''CALIBER_CARD（zip 7 字段）
1. 量: 目标 = signed logα = logD_A − logD_B（log10）；评价量 = MAE / RMSE / Bias / 方向准确率。
2. 比较方向: A = 原子序数较小者；logα > 0 表示偏好较轻的 A。不取绝对值、不反转。
3. 符号约定: log10；logD = log10(D)；alpha = D_A / D_B。
4. 统计: leave-one-source-group-out（31 折）；与原 B1 同一切分、仅去掉 ln_conc_mM 一个特征。
5. 来源: outputs/c211/PAIRS_REBUILT.csv（STRICT_SINGLE_PROXY，4,761 对）；源自 D16 au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference。
7. 阈值: 无预定义显著性阈值；用于量化 ln_conc_mM 的边际贡献（实测仅 +1.6%，因与其他来源常量共线）。

局限: 只回答「去掉 lnc 改善多少」，不能单独推断 lnc 的因果作用（见 B1_DECOMPOSITION_CORRECTION.md）。'''),

    ("scripts/c217_extrapolation_vs_mae.py",
     '''CALIBER_CARD（zip 7 字段）
1. 量: 外推比例（0–1）与 B3−B2 的 MAE 恶化量（logα 单位）；相关系数 r 与其 p 值。
2. 比较方向: 外推 vs 非外推来源的 MAE 定向比较；不反转。
3. 符号约定: log10；logα = logD_A − logD_B，A = 原子序数较小者。
4. 统计: Pearson 相关（scipy.stats）；按来源计算外推比例；未做多重检验（仅一对变量）。
5. 来源: outputs/c217/folds_*.json + outputs/c211/PAIRS_REBUILT.csv；源自 D16 xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference。
7. 阈值: 无预定义显著性阈值；外推定义 = 超出训练集该条件的 min-max 范围。

局限: 仅 5/31 来源存在外推（比例中位 0%）；结论限于「条件值超出训练范围时」，不可推广为「条件无用」。'''),
]


SPECS += [
    ("scripts/c217_decision_metrics_full.py",
     '''CALIBER_CARD（zip 7 字段）
1. 量: 误选成本（log10）；秩稳定性（Kendall tau / top-3 重合率）；窗口误差（|logα|<=1 窗内外 MAE）；曲线 MAE；交互项系数。
2. 比较方向: 配体「最优」= logα 均值最低（最偏重稀土）；方向固定，不随结果调整。
3. 符号约定: log10；误选成本 <0 表示选中的比真实最优差（regret）。
4. 统计: leave-one-source-group-out（31 折）；bootstrap 按来源重抽；12 个有效折属小簇，不声称精确 CI。
5. 来源: outputs/c211/PAIRS_REBUILT.csv（STRICT_SINGLE_PROXY，4,761 对）；源自 D16 au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference。
7. 阈值: 窗口 = |logα| <= 1.0；一致性 >=90% 视为方向一致；均无事后调整。

局限: 秩稳定性 NOT_COMPUTABLE；响应曲线 PI NOT_COMPUTABLE（未持久化逐点残差）。'''),

    ("scripts/c217_lb_lc.py",
     '''CALIBER_CARD（zip 7 字段）
1. 量: ICC = (MS_between − MS_within)/n0 再除以总方差（无量纲）；L-C 为配体类别层面的 logα 均值差（log10）。
2. 比较方向: A = 原子序数较小者；logα > 0 表示偏好较轻的 A。不取绝对值、不反转。
3. 符号约定: log10；alpha = D_A / D_B；ICC 用一元随机效应 ANOVA 的方差分量（**不是** MS_b/(MS_b+MS_w)）。
4. 统计: 按 reference 聚类；WLS + bootstrap（v2 已修 bug）；小簇不声称精确 CI。
5. 来源: 只做 Nd/Dy 子集；数据为 outputs/c211/PAIRS_REBUILT.csv（STRICT_SINGLE_PROXY）；源自 D16 xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: Nd/Dy 全配体 23 来源 / 65 对；Nd/Dy+酰胺子集 18 来源 / 55 对（**两个口径不可混用**）。
7. 阈值: 无预定义显著性阈值；ICC 双口径并列报告（0.7450 / 0.7832），不择优。

局限: 来源内醚/无醚对照仅 1 处（ref=5, 2 对）⇒ H1 在群体层面不可识别。'''),
]


def patch(path, card):
    # 把 card 插到首个 docstring 内部（在闭合三引号之前）
    src = io.open(path, encoding="utf-8").read()
    lines = src.split("\n")
    starts = [i for i, l in enumerate(lines) if l.strip().startswith(TRIPLE)]
    if len(starts) < 2:
        return None, "找不到 docstring 边界"
    a, b = starts[0], starts[1]
    # 若已有 CALIBER_CARD 在 docstring 内，跳过
    body_in = "\n".join(lines[a:b])
    if "CALIBER_CARD" in body_in:
        return None, "已有卡片"
    new_lines = lines[:b] + ["", card] + lines[b:]
    return "\n".join(new_lines), None


def main():
    ok = 0
    for rel, card in SPECS:
        p = os.path.join(ROOT, rel)
        backup = p + ".bak"
        shutil.copy2(p, backup)
        try:
            out, err = patch(p, card)
            if out is None:
                print(f"  [SKIP] {rel}: {err}")
                os.remove(backup)
                continue
            io.open(p, "w", encoding="utf-8").write(out)
            py_compile.compile(p, doraise=True)
            print(f"  [OK  ] {rel}")
            ok += 1
            os.remove(backup)
        except Exception as e:
            shutil.move(backup, p)
            print(f"  [FAIL→已回滚] {rel}: {str(e)[:90]}")
    print(f"\n补 {ok}/{len(SPECS)}")
    return 0 if ok == len(SPECS) else 1


if __name__ == "__main__":
    sys.exit(main())
