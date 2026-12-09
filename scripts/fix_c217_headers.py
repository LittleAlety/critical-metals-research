# -*- coding: utf-8 -*-
"""修复：把误插到 docstring 之外的 CALIBER_CARD 移回 docstring 内。

CALIBER_CARD（zip 7 字段）
1. 量: 修复的文件数（整数）；不涉及测量量。
2. 比较方向: 不适用。
3. 符号约定: 不适用（无 log）。
4. 统计: 仅计数；每个修复后用 py_compile 验证。
5. 来源: 本仓库 scripts/c217_*.py 的头部（被上一轮误改）。
6. 独立 n: 独立单位 = 脚本（3 个）。
7. 阈值: 预定义合格线 = 「3 个脚本全部 py_compile 通过」；未达则脚本报错退出。

可复现: python scripts/fix_c217_headers.py
"""
import io
import os
import py_compile
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (文件, 原始 docstring 内容) —— 用于重建合法头部
SPECS = [
    ("scripts/c217_model_ladder.py",
     "C217 模型阶梯：B0–B7（leave-one-source-group-out + leave-one-series-out + leave-one-ligand-family-out）",
     '''CALIBER_CARD（zip 7 字段）
1. 量: 目标 = signed logα = logD_A − logD_B（无量纲，log10 底）；评价量 = MAE / RMSE / Bias / 方向准确率 / PI 覆盖率 / 拒绝率 / AD 覆盖率。
2. 比较方向: A = 原子序数较小的金属，B = 较大的；logα > 0 表示偏好较轻的 A。方向只按此约定，不取绝对值、不反转。
3. 符号约定: 全部为 log10；logD = log10(D)；alpha = D_A / D_B。
4. 统计: 三重切分（source / series / ligand-family）各自 leave-one-out；不做随机 5-fold 主结论；来源聚类重采样。
5. 来源: outputs/c211/PAIRS_REBUILT.csv 的 STRICT_SINGLE_PROXY 层（4,761 对 / 31 来源），源自 D16 au2c00122_si_002.xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference（4,761 对是派生量，不是独立实验数）。
7. 阈值: 无预定义显著性阈值；B5/B6 因缺 6/6 必需参数判 NOT_TESTABLE，B7 因有效独立单位仅 31 判 NOT_TESTABLE。

局限: 条件特征多为来源级常量（见 COLUMN_CONDITION_VS_SOURCE.md）；ln_conc_mM 在 95.7% 来源内恒定。'''),
    ("scripts/c217_decision_metrics.py",
     """C217 决策指标与条件响应曲线（补 zip 缺口）
- 任务 2.2: 误选成本
- 任务 2.1: 候选排序稳定性
- 任务 2.3: 窗口误差
- 任务 1: 条件响应曲线留出区间预测误差
- 任务 3: B4 交互项效应区间""",
     '''CALIBER_CARD（zip 7 字段）
1. 量: 误选成本 = 真实最优 logα − 选中配体真实 logα（log10）；秩稳定性 = Kendall tau / top-3 重合率；窗口误差 = |logα|<=1 窗内外 MAE；曲线 MAE；交互项系数。
2. 比较方向: 配体「最优」定义为 logα 均值最低（最偏重稀土）；方向固定，不随结果调整。
3. 符号约定: log10；误选成本 <0 表示选中的比真实最优差（regret）。
4. 统计: leave-one-source-group-out（31 折）；bootstrap 按来源重抽；12 个有效折属小簇，不声称精确 CI。
5. 来源: outputs/c211/PAIRS_REBUILT.csv（STRICT_SINGLE_PROXY，4,761 对），源自 D16 xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference（误选成本仅 12 折有 >=2 候选配体）。
7. 阈值: 窗口定义为 |logα| <= 1.0（工程可比区间）；一致性 >=90% 视为方向一致；均无事后调整。

局限: 秩稳定性 NOT_COMPUTABLE（候选配体跨折不重叠）；响应曲线 PI NOT_COMPUTABLE（未持久化逐点残差）。'''),
    ("scripts/c217_condition_extrapolation.py",
     """C217 §四 诊断：条件外推 vs MAE 恶化
分析 leave-one-source-group-out 切分下，条件值外推比例与 B3 性能恶化的相关性""",
     '''CALIBER_CARD（zip 7 字段）
1. 量: 外推比例 = 测试来源中条件值超出训练范围的行占比（0-1）；关联对象 = B3 相对 B2 的 MAE 恶化量（logα 单位）。
2. 比较方向: 外推 vs 非外推来源的 MAE 定向比较；不反转、不取绝对值。
3. 符号约定: log10；logα = logD_A − logD_B，A = 原子序数较小者。
4. 统计: 按来源计算外推比例；Pearson 相关 r；未做多重检验（仅一对变量）。
5. 来源: outputs/c211/PAIRS_REBUILT.csv（STRICT_SINGLE_PROXY）+ outputs/c217/folds_*.json；源自 D16 xlsx（SHA e0e5df5a89f72496...）。
6. 独立 n: 31 个 source reference。
7. 阈值: 无预定义显著性阈值；外推定义 = 超出训练集该条件的 min-max 范围。

局限: 仅 5/31 来源存在外推（外推比例中位 0%）；结论只适用「条件值超出训练范围时」，不可推广为「条件无用」。'''),
]


def build(src, orig, card):
    lines = src.split("\n")
    # 找到第一个 docstring 的起止（连续 """ 行）
    starts = [i for i, l in enumerate(lines) if '"""' in l]
    if len(starts) < 2:
        return None
    a, b = starts[0], starts[1]
    header = lines[:a]
    body = lines[b + 1:]
    newdoc = '"""' + "\n" + orig + "\n\n" + card + "\n" + '"""'
    return "\n".join(header + [newdoc] + body)


def main():
    ok = 0
    for path, orig, card in SPECS:
        p = os.path.join(ROOT, path)
        src = io.open(p, encoding="utf-8").read()
        out = build(src, orig, card)
        if out is None:
            print(f"  [MISS] {path}: 找不到 docstring 边界")
            continue
        io.open(p, "w", encoding="utf-8").write(out)
        try:
            py_compile.compile(p, doraise=True)
            print(f"  [OK  ] {path}")
            ok += 1
        except Exception as e:
            print(f"  [FAIL] {path}: {e}")
    print(f"\n修复 {ok}/{len(SPECS)}")
    return 0 if ok == len(SPECS) else 1


if __name__ == "__main__":
    sys.exit(main())
