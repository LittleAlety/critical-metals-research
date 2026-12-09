# -*- coding: utf-8 -*-
"""
u387_baseline_audit.py — U387-0：基线冻结与历史科学审计
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U3.87 §4 要求核验 U3.86 基线（提交 302ec9d5dc、19 项交付物）、
                    数据哈希、依赖、环境、测试状态，并**修正六项历史表述**。
                    ★ 本脚本做**可机械核验**的部分：远端 SHA、交付物存在性、
                      哈希、关键数字**重算**（不引用报告文字）。
                    ★ 六项历史表述修正属**科学判断**，在本脚本中以显式清单记录，
                      并与可核验数字对照。
  A  Assumption   : 远端可达（API）；本地有 U3.86 产物。
  L. Limitation   : ①网络受限时用本地冻结副本；②六项表述修正依赖人工判断。
  I  Input        : GitHub API, outputs/u386/, outputs/u37/, PLAN_C/
  B  Bounds       : 写 outputs/u387/
  E  Expectation  : BASELINE_MANIFEST.json 含实测 SHA 与交付物清单；
                    六项更正逐条给依据。
  R  Reproduce    : python scripts/u387/u387_baseline_audit.py
"""
import csv
import hashlib
import io
import json
import os
import subprocess
import sys
import time
import urllib.request

OUT = os.path.join('outputs', 'u387')
OWNER = 'LittleAlety'
REPO = 'critical-metals-research'
EXPECT_BASE = '302ec9d5dc46a839bbf5ca0ad95cc7b73ee02de0'

# U3.86 声明交付的 19 项（用于核验存在性）
U386_REQUIRED = [
    'outputs/u386/U386_U37_RECONCILIATION.md',
    'outputs/u386/U386_CONDITION_LEDGER.csv',
    'outputs/u386/U386_CONDITION_LEDGER.md',
    'outputs/u386/U386_DESIGN_IDENTIFIABILITY.md',
    'outputs/u386/U386_SYNTHETIC_RECOVERY.json',
    'outputs/u386/U386_LOW_RANK_REASSESSMENT.md',
    'outputs/u386/U386_LOW_RANK_METRICS.json',
    'outputs/u386/U386_SPECIES_IDENTIFIABILITY.md',
    'outputs/u386/U386_REACTION_CATALOG.csv',
    'outputs/u386/U386_THERMODYNAMIC_CYCLES.md',
    'outputs/u386/U386_MINIMUM_EXPERIMENT_DESIGN.md',
    'outputs/u386/U386_LITERATURE_GAP_MATRIX.csv',
    'outputs/u386/U386_INTEGRATED_CPFE.md',
    'outputs/u386/U386_FINAL_VERDICT.md',
    'outputs/u386/U386_SHA256SUMS',
    'outputs/u386/U386_INPUT_SHA256SUMS',
    'outputs/u386/U386_INDEPENDENT_REVIEW_LOG.md',
    'outputs/u386/reviews/REVIEWER_U386A_INDEPENDENT.json',
    'outputs/u386/tests/test_u386_cross_pair.py',
]

# 六项必须修正的历史表述（PLAN §4）
CORRECTIONS = [
    dict(
        cid='C-01',
        old='Rank4 过拟合（CI 下界 0、自由参数 57%）',
        new='Rank4 = `NOT_RELIABLY_SUPPORTED`',
        reason='「CI 下界包含 0」与「自由参数占比高」是**过拟合的提示**，'
               '不是过拟合的证明。要证明需要嵌套 CV 或独立的模型选择实验。'
               '正确处理：降级为「未获可靠支持」，而非断言「已证明过拟合」。',
        evidence='U386_LOW_RANK_METRICS.json: rank4 CI [0, 0.0585], '
                 '自由参数 80/140=57.1%；未做嵌套 CV'),
    dict(
        cid='C-02',
        old='三个独立来源足以分离酸与稀释剂',
        new='三个独立来源 ≠ 三个非共线、无混淆的条件块',
        reason='来源数不等于设计矩阵秩。若三个来源的条件描述符仍近似共线，'
               '秩依然不足。必须先算设计矩阵秩，而非数来源个数。',
        evidence='U386_DESIGN_IDENTIFIABILITY: 2 来源秩=2；但「3 来源」本身'
                 '未给出其设计矩阵，故不能先验保证秩≥3'),
    dict(
        cid='C-03',
        old='表观级数恒定可证伪 ML2/ML3 混合模型',
        new='表观级数恒定**不能无条件**证伪混合物种模型',
        reason='级数恒定的原因可能是：(a) 无混合（真证伪）；'
               '(b) 观察窗口落在单一物种主导区；(c) 有限负载压缩了级数变化；'
               '(d) 总配体级数 ≠ 自由配体级数。'
               '只有当**自由配体活度**跨越 crossover 且级数仍恒定，才构成证伪。',
        evidence='U387-A A2 将给出：总配体级数与自由配体级数在有限负载下不同'),
    dict(
        cid='C-04',
        old='固定稀释剂只变酸时翻转 ⇒ 酸不是主因',
        new='固定稀释剂只变酸时翻转 ⇒ **酸变化可能足以造成翻转**',
        reason='观察到「变酸 → 翻转」是**酸充分的证据**，不是「酸不必要」的证据。'
               '原表述逻辑方向反了。',
        evidence='逻辑：A→B 支持 A 充分，不否定 A 必要；'
                 '要否定必要性须固定酸、变其他因子仍翻转'),
    dict(
        cid='C-05',
        old='固定酸只变稀释剂时翻转 ⇒ 稀释剂是唯一原因',
        new='固定酸只变稀释剂时翻转 ⇒ **稀释剂变化可能足以造成翻转**，'
            '但不能排除与酸的交互',
        reason='单因子实验只能说明该因子「充分」，不能排除其他因子的必要性或交互作用。'
               '要判「唯一原因」需析因设计 + 交互项检验。',
        evidence='U387-F 的模型族 M4/M7 需含交互项才能区分'),
    dict(
        cid='C-06',
        old='条件自由能 ΔG°′ 可当作标准态 ΔG°',
        new='条件自由能 ≠ 标准态自由能',
        reason='K′ 含未分离的活度系数项；3 M 介质下 γ± 显著偏离 1。'
               'ΔG° = −RT ln K° 仅当 K° 无量纲、活度已知。',
        evidence='U386_THERMODYNAMIC_CYCLES: activity_coefficients_available=false'),
]


def tok():
    return subprocess.run(['gh', 'auth', 'token'], capture_output=True,
                          text=True).stdout.strip()


def api(p, t=5):
    TOK = tok()
    for a in range(t):
        try:
            r = urllib.request.Request('https://api.github.com' + p)
            r.add_header('Authorization', 'Bearer ' + TOK)
            r.add_header('Accept', 'application/vnd.github+json')
            return json.load(urllib.request.urlopen(r, timeout=120))
        except Exception:
            if a == t - 1:
                raise
            time.sleep(3 * (a + 1))


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 94)
    print("★ U387-0  基线冻结与历史审计")
    print("=" * 94)

    # ---------- 1. 远端基线 ----------
    remote_ok = True
    remote_sha = None
    try:
        ref = api('/repos/%s/%s/git/ref/heads/main' % (OWNER, REPO))
        remote_sha = ref['object']['sha']
        c = api('/repos/%s/%s/git/commits/%s' % (OWNER, REPO, remote_sha))
        print("  远端 main: %s" % remote_sha)
        print("  父提交   : %s" % [p['sha'][:10] for p in c.get('parents', [])])
        print("  匹配 U3.86 声明: %s" % ('YES' if remote_sha == EXPECT_BASE
                                        else '**NO**'))
    except Exception as e:
        remote_ok = False
        print("  ⚠ 远端不可达: %s" % str(e)[:80])
        print("  ⇒ 使用本地冻结副本继续（记录为网络受限）")

    # ---------- 2. 交付物核验 ----------
    print("\n" + "=" * 94)
    print("【一、U3.86 交付物核验（19 项）】")
    print("=" * 94)
    present, missing = [], []
    for p in U386_REQUIRED:
        if os.path.exists(p):
            present.append(p)
            print("  OK   %-58s %7d B" % (p.replace('outputs/u386/', ''),
                                          os.path.getsize(p)))
        else:
            missing.append(p)
            print("  MISS %s" % p)
    print("\n  存在 %d / %d，缺失 %d" % (len(present), len(U386_REQUIRED),
                                        len(missing)))

    # ---------- 3. 关键数字重算（不引用报告文字）----------
    print("\n" + "=" * 94)
    print("【二、关键数字重算（不引用报告文字）】")
    print("=" * 94)
    recomputed = {}
    try:
        m = json.load(io.open('outputs/u386/U386_LOW_RANK_METRICS.json',
                              encoding='utf-8'))
        lolo = m['lolo_cv']
        ci = m['bootstrap_ci']
        print("  留一配体 CV: %s" % {k: round(v, 4) for k, v in lolo.items()})
        print("  Rank4 CI  : [%.4f, %.4f]" % tuple(ci['4']))
        print("  Rank2 vs Rank1: P=%.1f%%"
              % (100 * m['rank1_minus_rank2']['p_rank2_better']))
        recomputed['lolo'] = lolo
        recomputed['rank4_ci'] = ci['4']
        recomputed['p_rank2_better'] = m['rank1_minus_rank2']['p_rank2_better']
        # 自由参数比例
        p4 = 4 * (10 + 14 - 4)
        print("  Rank4 自由参数: %d / 140 = %.1f%%" % (p4, 100 * p4 / 140))
        recomputed['rank4_free_params_frac'] = p4 / 140.0
    except Exception as e:
        print("  ⚠ 无法读取 U386 低秩指标: %s" % e)

    # 双差重算（独立于 U386 的 CSV）
    try:
        rows = list(csv.DictReader(io.open(
            'outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv', encoding='utf-8')))
        d = {r['element']: r for r in rows}
        RT = 8.314462618e-3 * 298.15
        import math
        L1, L2 = 'DGA_1', 'DGA_3'
        PAIRS = [('Nd', 'Gd'), ('Sm', 'Gd'), ('Eu', 'Gd'), ('La', 'Lu'),
                 ('Nd', 'Dy')]
        print("\n  交叉来源双差（Stamberga 侧，独立重算）:")
        table = {}
        for (x, y) in PAIRS:
            q = (float(d[x][L1]) + float(d[y][L2])
                 - float(d[x][L2]) - float(d[y][L1]))
            v = -RT * math.log(10) * q
            table['%s-%s' % (x, y)] = round(v, 4)
            print("    %-8s %+.4f kJ/mol" % ('%s-%s' % (x, y), v))
        recomputed['stamberga_ddg'] = table
    except Exception as e:
        print("  ⚠ 双差重算失败: %s" % e)

    # ---------- 4. 六项更正 ----------
    print("\n" + "=" * 94)
    print("【三、六项历史表述更正（P0 强制）】")
    print("=" * 94)
    for c in CORRECTIONS:
        print("\n  [%s]" % c['cid'])
        print("    旧: %s" % c['old'])
        print("    新: %s" % c['new'])
        print("    依据: %s" % c['reason'])
        print("    证据: %s" % c['evidence'])

    # ---------- 5. 环境与依赖 ----------
    print("\n" + "=" * 94)
    print("【四、运行环境】")
    print("=" * 94)
    env = {'python': sys.version.split()[0]}
    for mod in ('numpy', 'scipy', 'pandas', 'matplotlib', 'sklearn'):
        try:
            mm = __import__(mod)
            env[mod] = getattr(mm, '__version__', 'unknown')
        except ImportError:
            env[mod] = None
    for k, v in env.items():
        print("  %-12s %s" % (k, v if v else '**NOT INSTALLED**'))

    # ---------- 6. 写 manifest ----------
    man = dict(
        plan='U3.87',
        generated='2026-12-09',
        baseline_expected=EXPECT_BASE,
        baseline_remote=remote_sha,
        baseline_matches=(remote_sha == EXPECT_BASE) if remote_sha else None,
        remote_reachable=remote_ok,
        required_deliverables=U386_REQUIRED,
        present=len(present), missing=len(missing),
        missing_list=missing,
        recomputed_numbers=recomputed,
        corrections=CORRECTIONS,
        environment=env,
        frozen_inputs={p: sha(p) for p in present if os.path.exists(p)},
        workflow_deviation=dict(
            u386_pushed_to='main',
            required='research branch + PR, no direct merge',
            recorded=True,
            action='NOT force-reverting main; recording as deviation per '
                   'PLAN U3.87 §4 item 7'),
    )
    p = os.path.join(OUT, 'BASELINE_MANIFEST.json')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(man, ensure_ascii=False, indent=2) + '\n')
    print("\n-> %s" % p)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())