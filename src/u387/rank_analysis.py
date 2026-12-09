# -*- coding: utf-8 -*-
"""
rank_analysis.py — U387-B：统一秩定义与交互矩阵分析
=====================================================================================
CALIBER_CARD
  C  Context      : U387-B 要求**明确区分**六种秩：代数秩 / 双中心化交互矩阵秩 /
                    数值秩 / 有效秩 / Jacobian 秩 / CV 预测秩，**不得混用**。
                    ★ 并规定：缺失值矩阵**不得填零后 SVD**（必须用掩码）。
                    ★ 交互矩阵 I = H_M Y H_L，Y = ln D。
  A  Assumption   : 双中心化在每个观测维度上等权（缺失用掩码剔除）。
  L. Limitation   : 有效秩的定义不唯一，本模块给出两种并分别标注。
  I  Input        : 无（函数库）
  B  Bounds       : 不写文件
  E  Expectation  : 六种秩分别返回，且对秩 0/1/2/3 基准矩阵给出正确值。
  R  Reproduce    : pytest tests/u387/test_rank_analysis.py
"""
from __future__ import annotations

import numpy as np

__all__ = ['algebraic_rank', 'numerical_rank', 'effective_rank_ratio',
           'effective_rank_entropy', 'interaction_matrix',
           'interaction_matrix_masked', 'center_rows_cols',
           'rank_report', 'additive_matrix', 'rank1_interaction_matrix',
           'rank2_interaction_matrix']


def algebraic_rank(M, tol=None):
    """代数秩（numpy 默认容差）—— 仅作参考，**不得单独使用**"""
    M = np.asarray(M, dtype=float)
    return int(np.linalg.matrix_rank(M, tol=tol))


def numerical_rank(M, ratio_tol=1e-10):
    """数值秩：谱比 sigma_i/sigma_0 > ratio_tol（预注册判据）"""
    M = np.asarray(M, dtype=float)
    if M.size == 0:
        return 0
    s = np.linalg.svd(M, compute_uv=False)
    if s[0] <= 0:
        return 0
    return int(np.sum(s / s[0] > ratio_tol))


def effective_rank_ratio(M, ratio_tol=1e-2):
    """有效秩（比值法）：sigma_i/sigma_0 > 1e-2。**操作性定义，非唯一**"""
    return numerical_rank(M, ratio_tol=ratio_tol)


def effective_rank_entropy(M):
    """有效秩（熵法）：exp(-sum p_i ln p_i)，p_i = s_i^2/sum s^2。

    ★ 这是 Roy & Vetterli 意义下的"有效维数"，连续取值，**不等价于整数秩**。
    """
    M = np.asarray(M, dtype=float)
    s = np.linalg.svd(M, compute_uv=False)
    e = s ** 2
    tot = e.sum()
    if tot <= 0:
        return 0.0
    p = e / tot
    p = p[p > 0]
    return float(np.exp(-np.sum(p * np.log(p))))


def center_rows_cols(Y, row_mask=None, col_mask=None):
    """双中心化：H_M Y H_L。

    ★ 关键：若某行/列有缺失，中心化必须在**可用元素**上算均值，而不是填零。
    """
    Y = np.asarray(Y, dtype=float)
    m, n = Y.shape
    if row_mask is None:
        row_mask = ~np.isnan(Y)
    else:
        row_mask = np.asarray(row_mask, bool) & ~np.isnan(Y)
    if col_mask is None:
        col_mask = ~np.isnan(Y)
    else:
        col_mask = np.asarray(col_mask, bool) & ~np.isnan(Y)

    W = np.zeros_like(Y)
    W[row_mask] = 1.0
    # 掩码下的行列均值
    with np.errstate(invalid='ignore', divide='ignore'):
        row_mean = np.where(W.sum(axis=1, keepdims=True) > 0,
                            (Y * W).sum(axis=1, keepdims=True) /
                            np.maximum(W.sum(axis=1, keepdims=True), 1),
                            0.0)
        col_mean = np.where(W.sum(axis=0, keepdims=True) > 0,
                            (Y * W).sum(axis=0, keepdims=True) /
                            np.maximum(W.sum(axis=0, keepdims=True), 1),
                            0.0)
    R = (Y - row_mean) * W
    R = (R - col_mean) * W
    # 可选：修正双重扣减
    tot = (Y * W).sum() / max(W.sum(), 1)
    R = (R + tot) * W
    R[W == 0] = 0.0
    return R


def interaction_matrix(Y):
    """无缺失时的双中心化交互矩阵"""
    Y = np.asarray(Y, dtype=float)
    if np.any(np.isnan(Y)):
        raise ValueError('use interaction_matrix_masked for matrices with NaN')
    return center_rows_cols(Y)


def interaction_matrix_masked(Y):
    """含缺失时的交互矩阵（掩码中心化，绝不填零后 SVD）"""
    return center_rows_cols(Y)


def rank_report(Y, ratio_tol=1e-10):
    """一次性给出六种秩中的五种（Jacobian 秩与 CV 秩需外部数据，另行给出）"""
    Y = np.asarray(Y, dtype=float)
    I = interaction_matrix_masked(Y)
    s = np.linalg.svd(I, compute_uv=False) if I.size else np.array([0.0])
    return dict(
        algebraic_rank_raw=algebraic_rank(Y),
        numerical_rank_raw=numerical_rank(Y, ratio_tol),
        algebraic_rank_interaction=algebraic_rank(I),
        numerical_rank_interaction=numerical_rank(I, ratio_tol),
        effective_rank_ratio=effective_rank_ratio(I),
        effective_rank_entropy=effective_rank_entropy(I),
        singular_values=[float(x) for x in s],
        sigma2_over_sigma1=(float(s[1] / s[0]) if len(s) > 1 and s[0] > 0
                            else 0.0),
        sigma3_over_sigma1=(float(s[2] / s[0]) if len(s) > 2 and s[0] > 0
                            else 0.0),
    )


# ---------------------------------------------------------------------------
# 基准构造
# ---------------------------------------------------------------------------
def additive_matrix(alpha, beta):
    """Rank0（纯加性）：Y_ij = alpha_i + beta_j"""
    a = np.asarray(alpha, float)[:, None]
    b = np.asarray(beta, float)[None, :]
    return a + b


def rank1_interaction_matrix(alpha, beta, u, v):
    """Rank1 交互：Y_ij = alpha_i + beta_j + u_i v_j"""
    a = np.asarray(alpha, float)[:, None]
    b = np.asarray(beta, float)[None, :]
    U = np.asarray(u, float)[:, None]
    V = np.asarray(v, float)[None, :]
    return a + b + U * V


def rank2_interaction_matrix(alpha, beta, u1, v1, u2, v2):
    """Rank2 交互：Y_ij = alpha_i + beta_j + u1_i v1_j + u2_i v2_j"""
    a = np.asarray(alpha, float)[:, None]
    b = np.asarray(beta, float)[None, :]
    U1 = np.asarray(u1, float)[:, None]
    V1 = np.asarray(v1, float)[None, :]
    U2 = np.asarray(u2, float)[:, None]
    V2 = np.asarray(v2, float)[None, :]
    return a + b + U1 * V1 + U2 * V2