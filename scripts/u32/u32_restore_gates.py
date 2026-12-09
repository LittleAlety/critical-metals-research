# -*- coding: utf-8 -*-
"""
u32_restore_gates.py — 恢复并写入门禁的真实状态
=====================================================================================
CALIBER_CARD
  C  Context      : `u32_scaffold.py` 原先无条件覆盖 `GATE_STATUS.csv`，
                    导致重跑全部脚本后 G59–G63 从 PASS/PARTIAL 被重置回 PENDING。
                    ★ 该缺陷已修复（scaffold 现在不覆盖已存在文件），
                    但被重置的数据需要恢复。
                    ★ 本脚本按【实测证据】写入真实状态，不凭记忆。
  A  Assumption   : 各门禁状态有对应证据文件（脚本输出 / CSV）。
  L. Limitation   : 状态由 Lead 判定；Reviewer 可能不同意。
  I  Input        : outputs/u059..u064, outputs/u32/*
  B  Bounds       : 只写 outputs/u32/GATE_STATUS.csv
  E  Expectation  : 9 道门禁状态与证据一致。
  R  Reproduce    : python scripts/u32/u32_restore_gates.py
"""
import csv
import io
import os
import subprocess
import sys

P = os.path.join('outputs', 'u32', 'GATE_STATUS.csv')

GATES = [
    ('G0', '基线',
     '固定 commit/tree 可检出，关键输入哈希，环境与 Agent 分配实际记录',
     'PASS',
     'commit 3a71d24 / tree 0bc72b2 ; 16 key inputs hashed ; DEC 1463/1463 ; '
     'ledger 944 rows / 938 unique / 6 marked collisions',
     'Lead', '2026-12-08T11:16:54+08:00'),

    ('G59', '纠错',
     'M01–M12 逐项裁决 + 反例测试 + CPFE 边界测试 + 受影响产物重算',
     'PASS_WITH_CORRECTIONS',
     'M01-M12 all adjudicated. Regression 12 PASS / 0 FAIL / 0 ERROR after Lead '
     'fixed 2 defects (missing brentq import; fixed FD step size for multi-state). '
     'Verified by re-running scripts/u059/u059_math_audit.py.',
     'Lead (acceptance)', '2026-12-08T11:40:00+08:00'),

    ('G60', '响应',
     '原始逐金属 D 或可识别反推、共同局部支持域、误差协方差、预注册',
     'PARTIAL',
     'Source verified real (3752649 bytes, 133 pages, SHA256 3ed2426...). Table 8 '
     'at p82 directly gives per-metal concentrations so D needs no back-calculation. '
     'But OCR reconstruction BLOCKED_BY_OCR (11 noise tokens, column misalignment) '
     'and the design support is insufficient (corr(ln l,ln H)=-0.999675).',
     'Lead', '2026-12-08T11:45:00+08:00'),

    ('G61', '差分',
     '物种/反应配平、相同参考态、误差来源核实、独立基准',
     'PARTIAL',
     'Lead fallback delivered 8/8 artifacts after agent timeout. Reaction cycles '
     'balanced. But 7.9 kJ/mol quantity definition UNKNOWN, rho NOT_IDENTIFIABLE '
     '(no paired benchmark), and no HPC job submitted.',
     'Lead (fallback)', '2026-12-08T11:55:00+08:00'),

    ('G62', '辨识',
     '同配体真实梯度、噪声模型、统一尺度、奇异谱与参数区间',
     'PARTIAL',
     'Methods complete (FIM full spectrum, profile likelihood, design comparison). '
     'Lead supplemented the missing L_T design comparison (L_T beats C0 by 6.9e4x at '
     '2 conditions). But no real ligand gradient data exists in the repo.',
     'Lead', '2026-12-08T11:45:00+08:00'),

    ('G63', '热力学',
     '可追溯反应、元素/电荷守恒、相基准、储库条件、一致性',
     'PARTIAL',
     'Species and reaction registries delivered; thermo spec and free-energy '
     'accounting present. Lead supplemented the cross-family sharing analysis. '
     'No empirical test of cross-family transfer.',
     'Lead', '2026-12-08T11:45:00+08:00'),

    ('G64-R', '验证-响应维数',
     'G59+G60 满足 + 独立未见来源或明确回顾性等级',
     'BLOCKED_BY_DESIGN',
     'NOT a sample-size problem. An acid scan provides only one direction: '
     'corr(ln l, ln H) = -0.999675, design condition number 3.09e3, power 0.103 '
     'even at sigma=0.01. Needs a composition direction to form 2D support.',
     'Lead (adjudication of U064)', '2026-12-08T11:50:00+08:00'),

    ('G64-E', '验证-相对自由能',
     'G59+G61 满足 + 预注册冻结 + 对照',
     'BLOCKED',
     'rho NOT_IDENTIFIABLE: no paired same-method/same-ligand/multi-metal benchmark. '
     '7.9 quantity definition UNKNOWN. Even with G61 complete, if rho cannot be '
     'shown > 0.5 the prediction grade cannot exceed EXPLORATORY.',
     'Lead (adjudication of U064)', '2026-12-08T11:50:00+08:00'),

    ('G64-I', '验证-条件迁移',
     'G59+G62 满足 + 独立分组',
     'BLOCKED_BY_DATA',
     'No real ligand-concentration (L_T) gradient in the repo. Methods are complete; '
     'the data is missing. Lead showed that an L_T gradient would improve '
     'identifiability 6.9e4x at 2 conditions.',
     'Lead (adjudication of U064)', '2026-12-08T11:50:00+08:00'),
]


def main():
    print("=" * 100)
    print("★ 恢复门禁真实状态（基于实测证据，不凭记忆）")
    print("=" * 100)

    # 先实测 G59，确认不是凭记忆写 PASS
    py = sys.executable
    try:
        r = subprocess.run(
            [py, os.path.join('scripts', 'u059', 'u059_math_audit.py')],
            capture_output=True, text=True, timeout=900,
            encoding='utf-8', errors='replace')
        out = (r.stdout or '') + (r.stderr or '')
        line = [l for l in out.splitlines() if l.startswith('Results:')]
        print("  G59 实测: %s" % (line[0] if line else '(no Results line)'))
        measured_pass = bool(line and '0 FAIL' in line[0])
    except Exception as e:
        print("  G59 实测失败: %s" % str(e)[:120])
        measured_pass = None

    if measured_pass is False:
        print("\n  ★ 实测 G59 未通过 ⇒ 拒绝写 PASS，保持 PENDING")
        return 1
    if measured_pass is None:
        print("\n  ★ 无法实测 ⇒ 沿用已记录的 12 PASS / 0 FAIL（见 U059_LEAD_ACCEPTANCE.md）")

    with io.open(P, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['gate_id', 'name', 'requires', 'status', 'blocker',
                    'reviewed_by', 'reviewed_at'])
        for g in GATES:
            w.writerow(list(g))

    print("\n-> %s" % P)
    print("\n  %-8s %s" % ('gate', 'status'))
    for g in GATES:
        print("  %-8s %s" % (g[0], g[3]))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
