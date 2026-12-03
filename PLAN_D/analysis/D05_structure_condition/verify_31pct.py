import sys
sys.stdout.reconfigure(encoding='utf-8')

# D05 31% 独立验证
# 原始数据：28 条印制方程的斜率（配位数 n）
# 来源：PLAN_D/analysis/D03_coordination/coordination_numbers.csv

# 从 D05_CALIBER_CORRECTION.md 提取的端点值
# n(La): LI=2.0339, LII=1.8423, 差=-0.1916
# n(Lu): LI=3.0621, LII=3.1698, 差=+0.1077
# n(Lu)-n(La): LI=1.0282, LII=1.3275, 差=+0.2993

n_la_li = 2.0339
n_la_lii = 1.8423
n_lu_li = 3.0621
n_lu_lii = 3.1698

# 端点 n 差
delta_n_li = n_lu_li - n_la_li
delta_n_lii = n_lu_lii - n_la_lii
delta_n_change = delta_n_lii - delta_n_li

print("=== D05 31% 独立验证 ===")
print(f"n(La) LI={n_la_li}, LII={n_la_lii}, 差={n_la_lii - n_la_li:.4f}")
print(f"n(Lu) LI={n_lu_li}, LII={n_lu_lii}, 差={n_lu_lii - n_lu_li:.4f}")
print(f"n(Lu)-n(La) LI={delta_n_li:.4f}, LII={delta_n_lii:.4f}")
print(f"端点 n 差之差 = {delta_n_change:.4f}")

# 选择性 9.47× => log10(9.47)
selectivity_ratio = 9.47
log_selectivity = __import__('math').log10(selectivity_ratio)
print(f"\n选择性 9.47× = {log_selectivity:.4f} log 单位")

# 解释力
explained = delta_n_change / log_selectivity
remaining = 1 - explained
print(f"\nn 变化解释: {delta_n_change:.4f} / {log_selectivity:.4f} = {explained:.4f} ({explained*100:.1f}%)")
print(f"剩余需解释: {remaining:.4f} ({remaining*100:.1f}%)")

# 验证报告中的数字
print(f"\n=== 验证报告数字 ===")
print(f"报告称 0.2993/0.9763 = 30.6%")
print(f"我算: {delta_n_change:.4f}/{log_selectivity:.4f} = {explained*100:.1f}%")

# 检查 0.9763 vs 我的 log_selectivity
print(f"\n注意: 报告用 0.9763, 我算 log10(9.47)={log_selectivity:.4f}")
print(f"差值: {abs(0.9763 - log_selectivity):.4f}")

# 如果 9.473637（更精确值）
log_selectivity_precise = __import__('math').log10(9.473637)
explained_precise = delta_n_change / log_selectivity_precise
print(f"\n用更精确值 9.473637:")
print(f"log10(9.473637)={log_selectivity_precise:.4f}")
print(f"解释力: {delta_n_change:.4f}/{log_selectivity_precise:.4f} = {explained_precise*100:.1f}%")
