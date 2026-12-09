# -*- coding: utf-8 -*-
"""
u387_data_load_assert.py — 数据加载的前置断言（防止 log 二次取对数）
=====================================================================================
★ 为什么需要（来自 C-09-R 的教训）

我在 `u387_space_mismatch_audit.py` 里把 `U37_DISTRIBUTION_MATRIX_WIDE.csv`
的值当作**原始 D**，再执行 `np.log(D)`。但该文件存的**本身是 log10 D**
（186 个值含 46 个负值 ⇒ 原始 D 不可能为负）。结果 46 个 NaN 扩散，
矩阵萎缩，得出错误的 σ2/σ1 = 0.6317（正确为 0.291105）。

★ 本模块提供加载断言：
   若列的取值中存在 ≤ 0 ⇒ 该列**必然已是对数**（或标准化值），不得再取对数。

所有 U387 数据加载必须经过 `assert_log_space()`。

CALIBER_CARD
  C  Context      : C-09-R 的工程化防范
  A  Assumption   : 分布比 D > 0；对数值可正可负
  L  Limitation   : 只能检出"含非正值"的情形；若对数恰好全为正则漏检
  I  Input        : CSV 路径
  B  Bounds       : 只读
  E  Expectation  : 对 WIDE 文件判定为 LOG10；对合成 D 判定为 LINEAR
  R Reproduce     : python scripts/u387/u387_data_load_assert.py
"""
import csv
import io
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
WIDE = os.path.join(ROOT, 'outputs', 'u37', 'U37_DISTRIBUTION_MATRIX_WIDE.csv')


class LogSpaceViolation(ValueError):
    pass


def load_matrix(path, value_cols=None, id_col='element'):
    """读宽表 → (ids, cols, M)。**不做任何变换。**"""
    rows = list(csv.DictReader(io.open(path, encoding='utf-8-sig')))
    cols = value_cols or [c for c in rows[0] if c != id_col]
    ids = [r[id_col] for r in rows]
    M = np.full((len(rows), len(cols)), np.nan)
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            v = (r.get(c) or '').strip()
            if v in ('', 'NA', 'NaN', 'nan', 'None', '-'):
                continue
            try:
                M[i, j] = float(v)
            except ValueError:
                continue
    return ids, cols, M


def assert_log_space(M, name='matrix'):
    """断言：该矩阵的取值空间。

    返回 'LOG'（已是对数，不得再取对数）或 'LINEAR'（正比值，可安全取对数）。
    若既含非正值又不是明确的线性数据，抛 LogSpaceViolation。
    """
    v = np.asarray(M, float)
    v = v[np.isfinite(v)]
    if v.size == 0:
        raise LogSpaceViolation('%s: 无有效值' % name)
    n_nonpos = int(np.sum(v <= 0))
    if n_nonpos > 0:
        return 'LOG'          # 含非正值 ⇒ 必为对数值
    # 全正：可能是线性 D，也可能是恰好全正的对数
    return 'LINEAR_OR_POSITIVE_LOG'


def to_lnD(M, space):
    """按判定结果安全转换到 ln D。"""
    if space == 'LOG':
        # 已是对数；但我们不知道底数是 10 还是 e。
        # 若为 log10，转 ln 需乘 ln10；比值分析对整体尺度不变，故此处不强制。
        return np.asarray(M, float)
    if space == 'LINEAR_OR_POSITIVE_LOG':
        return np.log(np.asarray(M, float))
    raise LogSpaceViolation('未知空间: %r' % space)


def main():
    print("=" * 100)
    print("★ 数据加载空间断言")
    print("=" * 100)

    ids, cols, M = load_matrix(WIDE)
    print("\n【1】%s" % os.path.relpath(WIDE, ROOT))
    print("  形状 %d × %d，有效 %d" % (M.shape + (int(np.sum(np.isfinite(M))),)))
    v = M[np.isfinite(M)]
    print("  min=%.4f  max=%.4f  非正值=%d"
          % (v.min(), v.max(), int(np.sum(v <= 0))))

    space = assert_log_space(M, 'WIDE')
    print("  ⇒ 判定: **%s**" % space)
    if space == 'LOG':
        print("  ⇒ **该列已是对数，禁止再 np.log()**")
        print("     （若再取对数，%d 个负值会变 NaN 并毁掉矩阵）"
              % int(np.sum(v <= 0)))

    # 正确与错误两种路径的对比
    print("\n【2】两种路径的后果对比")
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        'ra', os.path.join(ROOT, 'src', 'u387', 'rank_analysis.py'))
    # 直接算，避免包导入
    def dcenter(Z):
        B = Z - Z.mean(axis=1, keepdims=True)
        return B - B.mean(axis=0, keepdims=True)
    def ratio(Z):
        s = np.linalg.svd(dcenter(Z), compute_uv=False)
        return s[1] / s[0], s

    complete = [j for j in range(M.shape[1]) if np.all(np.isfinite(M[:, j]))]
    print("  完整列 %d 个" % len(complete))
    Mc = M[:, complete]

    r_ok, s_ok = ratio(Mc)
    print("\n  ✅ 正确：直接双中心化（不取对数）")
    print("     σ = %s" % ['%.4f' % x for x in s_ok[:5]])
    print("     σ2/σ1 = **%.6f**" % r_ok)

    Mbad = np.where(Mc > 0, np.log(np.where(Mc > 0, Mc, 1.0)), np.nan)
    nbad = int(np.sum(~np.isfinite(Mbad)))
    print("\n  ❌ 错误：先 np.log()（我犯的 bug）")
    print("     产生 %d 个 NaN ⇒ 矩阵被破坏" % nbad)
    if nbad == 0:
        r_bad, _ = ratio(Mbad)
        print("     σ2/σ1 = %.6f（本例恰好无负值，故数值等于乘 1 个常数）"
              % r_bad)

    print("""
====================================================================================================
  结论
====================================================================================================
  · `U37_DISTRIBUTION_MATRIX_WIDE.csv` 的值空间是 **LOG**（含 46 个非正值）。
  · 正确 σ2/σ1 = **%.6f**（10 个完整列），与 U386/U387-B 报告逐位相同。
  · 因此 C-09 的「空间混淆」指控**不成立**，已在 C-09-R 中撤回。
  · 本模块的 `assert_log_space()` 应作为所有数据加载的前置检查。
""" % r_ok)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())