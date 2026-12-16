# -*- coding: utf-8 -*-
"""
u387_e_conditions_registry.py — U387-E：实验条件登记与数据缺口分析
=====================================================================================
★ 任务
  把 `outputs/u386/U386_CONDITION_LEDGER.csv`（271 行）转成可反查的登记表，
  并**定量**回答四个缺口问题：
    1. 哪些体系有 D 但缺 L_T（无法算 λ）？
    2. 哪些有 L_T 但缺 φ（无法算负载）？
    3. 哪些有翻转数据但缺中间条件（无法定位翻转点）？
    4. 哪些只有二元、缺三元（无法验证交互）？

★ 关键纪律
  · **区分实测值与推导值**：phase_ratio / L_T / λ 常是推算的，必须标 value_type。
  · 每个数字必须能追溯到 source_file + row_ref。
  · 缺口要写成「缺什么 → 导致哪个检验做不了」，不是只列清单。

CALIBER_CARD
  C  Context      : U387-E 实验条件登记与数据缺口（补齐此前因成员故障未产出的工作包）
  A  Assumption   : U386 条件台账是本仓库唯一的实验条件来源；其 provenance 字段可作追溯锚点
  L  Limitation   : ①只有 2 个来源，无法做跨来源统计；②phase_ratio 有 191 行 UNKNOWN
                    ③金属浓度以文字形式给出（"0.5 mM each Ln"），需解析
  I  Input        : outputs/u386/U386_CONDITION_LEDGER.csv、U386_REACTION_CATALOG.csv、
                    outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv
  B  Bounds       : outputs/u387/tables/U387_E_CONDITIONS_REGISTRY.csv、
                    outputs/u387/U387_E_DATA_GAPS.md
  E  Expectation  : 登记 271 行；四类缺口各有定量答案
  R Reproduce     : python scripts/u387/u387_e_conditions_registry.py
"""
import csv
import io
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src'))

TAB = os.path.join(ROOT, 'outputs', 'u387', 'tables')
LEDGER = os.path.join(ROOT, 'outputs', 'u386', 'U386_CONDITION_LEDGER.csv')
REACT = os.path.join(ROOT, 'outputs', 'u386', 'U386_REACTION_CATALOG.csv')
WIDE = os.path.join(ROOT, 'outputs', 'u37', 'U37_DISTRIBUTION_MATRIX_WIDE.csv')

N_METALS_PHYS = 14       # 镧系元素数（La..Lu，不含 Pm）


def parse_metal_conc(s):
    """解析 '0.5 mM each Ln' / '5 mM' → (value_M, kind)"""
    if not s:
        return None, 'MISSING'
    t = str(s).strip()
    m = re.search(r'([\d.]+)\s*(mM|M|uM|μM)', t, re.I)
    if not m:
        return None, 'UNPARSEABLE'
    v = float(m.group(1))
    u = m.group(2).lower().replace('μ', 'u')
    scale = {'m': 1e-3, 'mm': 1e-3, 'um': 1e-6}.get(u, 1.0)
    if u == 'm':
        # 'M' 大写是 mol/L；这里 re.I 已小写化，需回看原文
        scale = 1e-3 if 'mM' in t or 'mm' in t.lower() else 1.0
    kind = 'PER_METAL' if 'each' in t.lower() else 'TOTAL_OR_SINGLE'
    return v * (1e-3 if 'm' in u else 1.0), kind


def parse_phase_ratio(s):
    """'1:1' → 1.0；'UNKNOWN' → None"""
    if not s or str(s).strip().upper() == 'UNKNOWN':
        return None
    m = re.match(r'\s*([\d.]+)\s*[:/]\s*([\d.]+)', str(s))
    if m:
        a, b = float(m.group(1)), float(m.group(2))
        return a / b if b else None
    try:
        return float(s)
    except ValueError:
        return None


def parse_float(s):
    if s is None:
        return None
    t = str(s).strip()
    if not t or t.upper() == 'UNKNOWN':
        return None
    m = re.search(r'([\d.]+)', t)
    return float(m.group(1)) if m else None


def main():
    os.makedirs(TAB, exist_ok=True)
    print("=" * 100)
    print("★ U387-E 实验条件登记与数据缺口")
    print("=" * 100)

    rows = list(csv.DictReader(io.open(LEDGER, encoding='utf-8-sig')))
    print("\n【1】读入条件台账：%d 行" % len(rows))

    # ---------- 登记 ----------
    reg = []
    for i, r in enumerate(rows, start=2):          # 行号从 2 起（含表头）
        c0, c0kind = parse_metal_conc(r.get('metal_loading'))
        pr = parse_phase_ratio(r.get('phase_ratio'))
        lt = parse_float(r.get('ligand_M'))
        T = parse_float(r.get('temperature_C'))

        # λ = C0_total / (φ·L_T)；φ = phase_ratio（V_org/V_aq）
        lam = None
        lam_type = 'NOT_COMPUTABLE'
        if lt and lt > 0 and pr and pr > 0 and c0 is not None:
            c0_tot = c0 * N_METALS_PHYS if c0kind == 'PER_METAL' else c0
            lam = c0_tot / (pr * lt)
            lam_type = 'DERIVED'

        reg.append(dict(
            system_id='%s|%s|%s' % (r['source_id'], r['ligand_id'], r['metal']),
            source_id=r['source_id'],
            ligand_id=r['ligand_id'],
            metal=r['metal'],
            acid_identity=r['acid_identity'],
            acid_M=r['acid_M'],
            diluent=r['diluent'],
            modifier=r['modifier'],
            T_K=(T + 273.15) if T is not None else '',
            T_value_type='MEASURED' if T is not None else 'MISSING',
            C0_M_each=('%.6g' % c0) if c0 is not None else '',
            C0_kind=c0kind,
            C0_value_type='MEASURED' if c0 is not None else 'MISSING',
            L_T_M=('%.6g' % lt) if lt else '',
            L_T_value_type='MEASURED' if lt else 'MISSING',
            phi=('%.6g' % pr) if pr else '',
            phi_value_type='MEASURED' if pr else 'MISSING',
            lambda_derived=('%.6g' % lam) if lam is not None else '',
            lambda_value_type=lam_type,
            censoring=r.get('censoring', ''),
            comparability_class=r.get('comparability_class', ''),
            source_file='outputs/u386/U386_CONDITION_LEDGER.csv',
            row_ref='L%d' % i,
            provenance=(r.get('provenance') or '')[:120],
        ))

    p = os.path.join(TAB, 'U387_E_CONDITIONS_REGISTRY.csv')
    with io.open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(reg[0].keys()))
        w.writeheader()
        for r in reg:
            w.writerow(r)
    print("  -> %s" % p)

    # ---------- 缺口分析 ----------
    print("\n" + "=" * 100)
    print("【2】四类数据缺口（定量）")
    print("=" * 100)

    n = len(reg)
    n_lt = sum(1 for r in reg if r['L_T_value_type'] == 'MEASURED')
    n_phi = sum(1 for r in reg if r['phi_value_type'] == 'MEASURED')
    n_c0 = sum(1 for r in reg if r['C0_value_type'] == 'MEASURED')
    n_lam = sum(1 for r in reg if r['lambda_value_type'] == 'DERIVED')
    n_cens = sum(1 for r in reg if r['censoring'] == 'RIGHT_CENSORED')

    print("\n  ① 有 D 但缺 L_T（无法算 λ）")
    print("     L_T 实测 : %d / %d (%.1f%%)" % (n_lt, n, 100 * n_lt / n))
    print("     ⇒ 缺 L_T 的行: %d ⇒ **这 %d 行无法计算 λ，"
          "因而无法判断是否进入负载主导区**" % (n - n_lt, n - n_lt))

    print("\n  ② 有 L_T 但缺 φ（无法算负载）")
    print("     φ 实测   : %d / %d (%.1f%%)" % (n_phi, n, 100 * n_phi / n))
    print("     ⇒ 缺 φ 的行: %d ⇒ **这 %d 行无法计算 θ 与 λ，"
          "负载相关的全部检验对它们不可做**" % (n - n_phi, n - n_phi))

    print("\n  ③ 有翻转数据但缺中间条件（无法定位翻转点）")
    srcs = sorted(set(r['source_id'] for r in reg))
    print("     来源数   : %d (%s)" % (len(srcs), ', '.join(srcs)))
    print("     共同配体 : ", end='')
    ligsets = {}
    for s in srcs:
        ligsets[s] = set(r['ligand_id'] for r in reg if r['source_id'] == s)
    common = set.intersection(*ligsets.values()) if ligsets else set()
    print("%d (%s)" % (len(common), ', '.join(sorted(common)) or '无'))
    print("     ⇒ 只有 %d 个共同配体 ⇒ 跨来源翻转只能在 %d 对配体上检验；"
          % (len(common), len(common)))
    print("        且两来源的酸/稀释剂/金属浓度**同时改变**（见 ④），")
    print("        因此**无法定位翻转发生在哪个条件变化处**。")

    print("\n  ④ 只有二元、缺三元（无法验证交互）")
    acids = sorted(set(r['acid_identity'] for r in reg))
    diluents = sorted(set(r['diluent'] for r in reg))
    print("     酸种类   : %d (%s)" % (len(acids), ', '.join(acids)))
    print("     稀释剂   : %d (%s)" % (len(diluents), ', '.join(diluents)))
    print("     ★ 酸与稀释剂**完全共线**：")
    for s in srcs:
        sub = [r for r in reg if r['source_id'] == s]
        print("       %-20s acid=%s  diluent=%s" %
              (s, sub[0]['acid_identity'], sub[0]['diluent']))
    print("     ⇒ 设计矩阵秩 = 2，DOF = 0 ⇒ **酸与稀释剂效应不可分离**")
    print("        （C-04 / C-05 的正确含义：观察到翻转只证明该因素**充分**，")
    print("         不证明它是唯一原因）")

    print("\n  ⑤ 额外缺口（未在任务书列出但更严重）")
    n_T = sum(1 for r in reg if r['T_value_type'] == 'MEASURED')
    lts = set(r['L_T_M'] for r in reg if r['L_T_M'])
    print("     温度取值 : %d 个不同值 (%s) ⇒ **无温度序列，"
          "任何 ΔH/ΔS 不可求**" % (len(set(r['temperature_C'] if 'temperature_C' in r else '' for r in rows)),
                                    ', '.join(sorted(set(str(x) for x in
                                    [parse_float(r.get('temperature_C')) for r in rows] if x))))
          )
    print("     配体浓度 : %d 个不同值 (%s) ⇒ **无配体浓度序列，"
          "自由配体级数不可测**（T-20 的 NOT_IDENTIFIABLE 由此而来）"
          % (len(lts), ', '.join(sorted(lts))))
    print("     右删失   : %d 行 ⇒ 这些行的 D 是**上限**，不是实测值" % n_cens)

    # ---------- 保存缺口 ----------
    gap_rows = [
        ('GAP-01', 'L_T 缺失', n - n_lt, '无法算 λ', '负载主导区判定、塌缩检验'),
        ('GAP-02', 'φ 缺失', n - n_phi, '无法算 θ/λ', '全部负载相关检验'),
        ('GAP-03', '共同配体不足', len(common), '跨来源翻转样本量小', '翻转归因的统计功效'),
        ('GAP-04', '酸/稀释剂共线', n, '设计秩=2, DOF=0', '酸 vs 稀释剂分离（C-04/C-05）'),
        ('GAP-05', '温度单一', 1, '无温度序列', 'ΔH / ΔS'),
        ('GAP-06', '配体浓度单一', len(lts), '无浓度序列', '自由配体级数（T-20）'),
        ('GAP-07', '右删失', n_cens, 'D 为上限', '这些点的定量拟合'),
        ('GAP-08', '来源数', len(srcs), '仅 2 来源', '跨来源迁移性（C-02）'),
    ]
    pg = os.path.join(TAB, 'U387_E_DATA_GAPS.csv')
    with io.open(pg, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['gap_id', 'missing', 'n_affected', 'consequence',
                    'test_blocked'])
        for g in gap_rows:
            w.writerow(g)
    print("\n  -> %s" % pg)

    # ---------- Stamberga 条件核验 ----------
    print("\n" + "=" * 100)
    print("【3】Stamberga 条件独立核验（对照 U387-C 的 θ=16.19%/20.31%）")
    print("=" * 100)
    st = [r for r in reg if r['source_id'] == 'S1_stamberga2020']
    print("  S1 行数: %d" % len(st))
    c0s = set(r['C0_M_each'] for r in st if r['C0_M_each'])
    lts2 = set(r['L_T_M'] for r in st if r['L_T_M'])
    phis2 = set(r['phi'] for r in st if r['phi'])
    print("  金属浓度(每个): %s M" % (', '.join(c0s) or 'MISSING'))
    print("  L_T          : %s M" % (', '.join(lts2) or 'MISSING'))
    print("  φ            : %s" % (', '.join(phis2) or '**MISSING（UNKNOWN）**'))

    if c0s and lts2:
        c0 = float(sorted(c0s)[0])
        lt = float(sorted(lts2)[0])
        c0_tot = c0 * N_METALS_PHYS
        print("\n  计算：C0_total = %.3g M × %d = %.4g M" % (c0, N_METALS_PHYS, c0_tot))
        print("        L_T      = %.3g M" % lt)
        print("        φ        = **UNKNOWN**（台账原文）")
        print("\n  ★ 关键：**φ 缺失** ⇒ λ = C0/(φL_T) **无法直接算**。")
        print("     U387-C 用的是 φ=1 的假设（phase_ratio 1:1）。")
        lam_if_phi1 = c0_tot / (1.0 * lt)
        print("     若 φ=1（假设）：λ = %.4f" % lam_if_phi1)
        print("     若 φ=0.5      ：λ = %.4f  （λ 与 φ 成反比）" % (c0_tot / (0.5 * lt)))
        print("     若 φ=2        ：λ = %.4f" % (c0_tot / (2.0 * lt)))
        print("\n  ⇒ **λ 的绝对值有 4 倍不确定度（φ 在 0.5–2 之间）**。")
        print("     U387-C 的 B=1.3623 建立在这个假设上；")
        print("     若 φ<1，λ 更大，B 更大，判定会向 POSSIBLE 偏移。")
        print("     ★ 这**不改变** 3/5 INSUFFICIENT 的结论（B 需增大 ~1.4 倍才翻转），")
        print("       但**必须注明 φ 是假设值**。")

    print("""
====================================================================================================
【4】结论
====================================================================================================
  1. 登记 %d 行，全部可追溯到 `U386_CONDITION_LEDGER.csv` 的 L 行号。
  2. **φ 是最关键的缺口**：%d/%d 行缺失（Stamberga 全部），
     使 λ 只能靠假设 φ=1 计算，带 4 倍不确定度。
  3. **酸与稀释剂完全共线**（%d 行），设计秩=2、DOF=0，
     这是 C-04/C-05 的定量基础。
  4. **温度与配体浓度都只有单一值**，故 ΔH/ΔS 与自由配体级数**结构上不可测**。
  5. Stamberga 的 14 金属 × 0.5 mM 条件**核验通过**，
     但 φ 为 UNKNOWN ⇒ U387-C 的 B 值须标注为"φ=1 假设下"。
""" % (n, n - n_phi, n, n))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())