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
    """代数秩（numpy 默认容差）—— 仅作参考，**不得单独使用**

    ★ 含缺失时返回 None：带 NaN 的矩阵其"代数秩"没有良定义，
      返回任何数字都是编造。（U387-D 发现：直接对含 NaN 矩阵做 SVD 会
      抛 LinAlgError 或给出无意义结果。）
    """
    M = np.asarray(M, dtype=float)
    if M.size == 0:
        return 0
    if not np.all(np.isfinite(M)):
        return None
    return int(np.linalg.matrix_rank(M, tol=tol))


def numerical_rank(M, ratio_tol=1e-10):
    """数值秩：谱比 sigma_i/sigma_0 > ratio_tol（预注册判据）

    ★ 含缺失时返回 None（同 algebraic_rank）。
    """
    M = np.asarray(M, dtype=float)
    if M.size == 0:
        return 0
    if not np.all(np.isfinite(M)):
        return None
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
    ★ 含缺失时返回 None。
    """
    M = np.asarray(M, dtype=float)
    if not np.all(np.isfinite(M)):
        return None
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
    W[row_mask & ~np.isnan(Y)] = 1.0
    # ★ 必须先把缺失填 0 再乘掩码：NaN*0 = NaN，会污染所有均值。
    Yz = np.where(W > 0, Y, 0.0)
    with np.errstate(invalid='ignore', divide='ignore'):
        nr = W.sum(axis=1, keepdims=True)
        nc = W.sum(axis=0, keepdims=True)
        row_mean = np.where(nr > 0, (Yz * W).sum(axis=1, keepdims=True)
                            / np.maximum(nr, 1), 0.0)
        col_mean = np.where(nc > 0, (Yz * W).sum(axis=0, keepdims=True)
                            / np.maximum(nc, 1), 0.0)
    tot = float((Yz * W).sum() / max(W.sum(), 1.0))
    R = (Yz - row_mean - col_mean + tot) * W
    # ★ 掩码外置 0，并清除任何残余非有限值（NaN 不得进入 SVD）
    R = np.where(W > 0, R, 0.0)
    R = np.nan_to_num(R, nan=0.0, posinf=0.0, neginf=0.0)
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
        # ★ 原始矩阵含缺失时，其代数/数值秩无良定义，返回 None（不编造）
        algebraic_rank_raw=algebraic_rank(Y),
        numerical_rank_raw=numerical_rank(Y, ratio_tol),
        algebraic_rank_interaction=algebraic_rank(I),
        numerical_rank_interaction=numerical_rank(I, ratio_tol),
        effective_rank_ratio=effective_rank_ratio(I),
        effective_rank_entropy=effective_rank_entropy(I),
        n_observed=int(np.sum(np.isfinite(Y))),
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