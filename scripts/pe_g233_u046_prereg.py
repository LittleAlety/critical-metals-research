#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g233_u046_prereg.py — U046：冻结模型与预注册（含污染声明与密封机制）
=====================================================================================
CALIBER_CARD
  C  Context      : **U046 要求「必须在模型团队看到 14 个目标 D 值之前完成」。**
                    **★★★ 但本轮存在一个【必须首先声明的严重问题】**：
                    **Lead（我）在 U043 中【已经看到并输出了全部 14 个 D 值】**
                    （`u040_figure4_14points_VERIFIED.csv`，且数值已打印在会话记录里）
                    ⇒ **【Lead 已被污染，无资格作为预测方】。**
                    **★★ 因此本脚本做三件事**：
                    **① **明确声明 Lead 污染**，并把预测权【交给一个全新上下文的 teammate】；**
                    **② **建立程序性密封**（teammate 被指令禁止读取答案文件）；
                        ★ 并如实声明：**这是【程序性屏蔽】，不是【密码学保证】** ——
                        因为答案已存在于 Lead 的会话中；**
                    **③ **预注册预测协议**：模型、参数来源、输入、基线、指标、门槛。**
  A  Assumption   : ①**预测目标的诚实形式**：**U040 的配体是 Et-Me-TDDGA (5A)，
                      我们【没有任何关于 5A 的 D 数据】⇒ 合法的问题是：
                      「用其他 DGA 配体参数化的模型，能否预测 5A 的 14 点镧系序列？」**
                    ②**这【不是】拟合 5A** —— 若拟合 5A 的 K，就退化为「拟合实验」而非盲预测。
                    ③**基线**：常数、逆半径趋势、直接迁移、CPFE。
  L  Limitation   : ①程序性屏蔽弱于密码学屏蔽；②训练集只有 Liu2022 + Flores2022 两个独立来源。
  I  Input        : u040_figure4_14points_VERIFIED.csv（仅用于生成密封哈希，不进入预测）
  B  Bounds       : 只读；输出预注册与密封记录
  R  Reproduce    : python scripts/pe_g233_u046_prereg.py
"""
import csv
import hashlib
import io
import json
import os
import time

OUT = 'PLAN_U_2_0/week6/u046'
ANSWER = 'PLAN_U_2_0/week6/u040_figure4_14points_VERIFIED.csv'

# ---------- 预注册内容 ----------
TRAIN_SOURCES = [
    dict(id='Liu2022', file='PLAN_D/normalized/li_lii_table1.csv',
         ligand='LI, LII (isomeric DGA)', metals=14,
         note='HCl 系；每金属 1 个 logD（LI）与 1 个（LII）'),
    dict(id='Flores2022', file='PLAN_E/g99_osti_dga/fig2_logD.csv',
         ligand='TODGA, DEHPDGA, DMDODGA', metals=14,
         note='3 M HCl/HNO3；萃取色谱树脂'),
]

TARGET = dict(
    source='DiazGomez2023 (10.1039/d2nj05663a)',
    ligand='syn-Et-Me-TDDGA (5A)',
    n_points=14,
    conditions='0.1 M DGA / n-dodecane / 7.4 M HNO3 / O:A=1:1 / 30 min / 22 C / ICP-MS',
    note='与训练集【不同配体、不同酸度、不同稀释剂】⇒ 真正的跨体系预测',
)

MODELS = [
    dict(id='B0', name='常数基线',
         spec='预测 = 训练集 log10 D 的全局均值（14 个 Ln 预测同一个数）'),
    dict(id='B1', name='逆半径线性趋势',
         spec='log10 D = a + b·(1/r)，a,b 用训练集拟合（**不使用目标来源**）'),
    dict(id='B2', name='直接迁移',
         spec='取训练集中最接近的 DGA（TODGA/Flores）的 logD 序列，原样作为预测'),
    dict(id='B3', name='形状迁移 + 单一水平标定',
         spec='形状取训练集 TODGA 的 logD 形状；水平用训练集均值对齐（**不使用目标**）'),
    dict(id='M1', name='CPFE v2.1（多金属）',
         spec='用训练集拟合每金属 K 与 ν（状态数 1–3），'
              '在 U040 条件下求解；**5A 的 K 通过配体族关系外推，不得用目标数据拟合**'),
]

METRICS = [
    ('MAE', 'log10 D 的平均绝对误差'),
    ('RMSE', 'log10 D 的均方根误差'),
    ('Bias', '平均偏差（系统性高估/低估）'),
    ('Spearman', '排序相关性（形状预测）'),
    ('Kendall', '排序一致性'),
    ('Pearson', '线性相关'),
    ('逐金属残差', '14 个残差分别报告，不只看总体'),
    ('形状误差', '去均值后的 RMSE（形状 vs 水平分离）'),
]

GATES = [
    ('G1', '预测方未读取答案文件（自我申报 + 文件访问记录）'),
    ('G2', '模型参数在预测前已冻结并哈希'),
    ('G3', '基线 B0–B2 与 CPFE 使用【同一评价集】'),
    ('G4', '报告逐金属残差，不是只有总体均值'),
    ('G5', '**形状与水平分别评价** —— 不得用「排序对」掩盖「水平全错」'),
    ('G6', '**不得把「预测成功」表述为「CPFE 得到验证」** —— '
           'U045 已证明 U040 条件下共享配体耗竭仅占 4.9e-6'),
]

# ---------- 污染声明 ----------
CONTAMINATION = """
## ★★★ Lead 污染声明（必须置于文档最前）

**本轮存在一个不可回避的方法论问题：**

**Lead（本次会话的执行者）在 U043 中【已经看到并数字化了全部 14 个目标 D 值】**
（`u040_figure4_14points_VERIFIED.csv`，且这些数值已打印在会话记录中）。

**⇒ 因此：**
1. **Lead 【无资格】作为盲预测的执行方** —— 任何由 Lead 生成的「预测」都是事后拟合；
2. **预测权必须交给一个【全新上下文】的执行方**，且该方不得读取答案文件；
3. **该屏蔽是【程序性】的，不是【密码学】的** —— 因为答案已存在于 Lead 的会话中。
   我们无法证明执行方没有通过其他途径获知答案，只能通过【指令 + 自我申报 + 文件访问记录】约束。

**★ 这不是可以省略的免责声明，而是本预注册的核心约束**：
**若忽略它，U047 的「盲预测」就是自欺。**
"""


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 16), b''):
            h.update(c)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U046：冻结模型与预注册")
    print("=" * 100)
    print(CONTAMINATION)

    # ---------- 答案密封 ----------
    print("\n【1】答案密封记录")
    print("=" * 100)
    if not os.path.exists(ANSWER):
        print("  **答案文件不存在**")
        return 1
    h = sha256_file(ANSWER)
    rows = list(csv.DictReader(io.open(ANSWER, encoding='utf-8-sig')))
    sealed = dict(
        answer_file=ANSWER,
        answer_sha256=h,
        n_rows=len(rows),
        sealed_at=time.strftime('%Y-%m-%dT%H:%M:%S%z'),
        lead_contaminated=True,
        sealing_type='procedural（非密码学）',
        note='Lead 已在 U043 中看到全部 14 个值；'
             '预测方必须为全新上下文且被指令禁止读取本文件',
    )
    with io.open(os.path.join(OUT, 'ANSWER_SEAL.json'), 'w',
                 encoding='utf-8', newline='\n') as f:
        json.dump(sealed, f, ensure_ascii=False, indent=2)
    print("  答案文件：%s" % ANSWER)
    print("  SHA256：`%s`" % h)
    print("  行数：%d" % len(rows))
    print("  **Lead 污染：True**")
    print("  密封类型：**程序性（非密码学）**")
    print("\n-> %s" % os.path.join(OUT, 'ANSWER_SEAL.json'))

    # ---------- 训练集 ----------
    print("\n【2】训练集（预测方可读）")
    print("=" * 100)
    for t in TRAIN_SOURCES:
        exists = os.path.exists(t['file'])
        hs = sha256_file(t['file'])[:16] if exists else 'MISSING'
        print("  %-14s %-26s %2d 金属  `%s…`  %s"
              % (t['id'], t['ligand'], t['metals'], hs,
                 '✅' if exists else '**缺失**'))

    # ---------- 目标 ----------
    print("\n【3】预测目标")
    print("=" * 100)
    print("  来源：%s" % TARGET['source'])
    print("  配体：**%s**" % TARGET['ligand'])
    print("  点数：%d" % TARGET['n_points'])
    print("  条件：%s" % TARGET['conditions'])
    print("  ★ %s" % TARGET['note'])

    # ---------- 模型 ----------
    print("\n【4】预注册的模型与基线（全部要在见到答案前冻结）")
    print("=" * 100)
    for m in MODELS:
        print("\n  **%s：%s**" % (m['id'], m['name']))
        print("     %s" % m['spec'])

    # ---------- 指标 ----------
    print("\n【5】评价指标")
    print("=" * 100)
    for (k, v) in METRICS:
        print("  %-14s %s" % (k, v))

    # ---------- 门禁 ----------
    print("\n【6】解盲门禁（全部满足才允许评分）")
    print("=" * 100)
    for (g, v) in GATES:
        print("  **%s** %s" % (g, v))

    # ---------- 写预注册文档 ----------
    md = os.path.join(OUT, 'U046_PREREGISTRATION.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U046：冻结模型与预注册\n\n")
        W("**生成**：`scripts/pe_g233_u046_prereg.py`\n")
        W("**冻结时间**：%s\n\n---\n\n" % sealed['sealed_at'])
        W(CONTAMINATION)
        W("\n---\n\n")
        W("## 二、答案密封\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        W("| 答案文件 | `%s` |\n" % sealed['answer_file'])
        W("| **SHA256** | `%s` |\n" % sealed['answer_sha256'])
        W("| 行数 | %d |\n" % sealed['n_rows'])
        W("| **Lead 污染** | **True** |\n")
        W("| 密封类型 | **%s** |\n\n" % sealed['sealing_type'])
        W("## 三、训练集（预测方可读）\n\n")
        W("| 来源 | 配体 | 金属数 | SHA256（前 16）|\n|---|---|---|---|\n")
        for t in TRAIN_SOURCES:
            exists = os.path.exists(t['file'])
            hs = sha256_file(t['file'])[:16] if exists else 'MISSING'
            W("| %s | %s | %d | `%s…` |\n"
              % (t['id'], t['ligand'], t['metals'], hs))
        W("\n## 四、预测目标\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        for k, v in TARGET.items():
            W("| %s | %s |\n" % (k, v))
        W("\n**★ 关键**：**U040 的配体是 Et-Me-TDDGA (5A)，训练集里【没有任何 5A 的 D 数据】** ⇒ "
          "**合法的问题是「用其他 DGA 参数化的模型能否预测 5A 的序列」**，"
          "**而不是「拟合 5A 再宣称预测成功」**。\n\n")
        W("## 五、模型与基线\n\n")
        W("| ID | 名称 | 规格 |\n|---|---|---|\n")
        for m in MODELS:
            W("| **%s** | %s | %s |\n" % (m['id'], m['name'], m['spec']))
        W("\n## 六、评价指标\n\n")
        W("| 指标 | 目的 |\n|---|---|\n")
        for (k, v) in METRICS:
            W("| %s | %s |\n" % (k, v))
        W("\n## 七、解盲门禁\n\n")
        W("| ID | 门禁 |\n|---|---|\n")
        for (g, v) in GATES:
            W("| **%s** | %s |\n" % (g, v))
        W("\n## 八、预测方须输出的文件\n\n")
        W("```\n")
        W("U047_prediction.csv   # metal, pred_log10_D, model_id, notes\n")
        W("U047_run_log.txt      # 随机种子、软件版本、运行时间、参数来源\n")
        W("U047_params.json      # 全部拟合参数及其训练来源\n")
        W("```\n\n")
        W("**★ 预测方【不得】读取 `u040_figure4_14points_VERIFIED.csv` 或其任何派生文件。**\n")
    print("\n-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())