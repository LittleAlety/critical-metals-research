# -*- coding: utf-8 -*-
"""u32_update_board.py — 按磁盘实际状态更新 TASK_BOARD.csv（不虚报）"""
import csv
import io
import json
import os
from datetime import datetime, timezone, timedelta

TZ = timezone(timedelta(hours=8))
NOW = datetime.now(TZ).strftime('%Y-%m-%dT%H:%M:%S+08:00')

BOARD = os.path.join('outputs', 'u32', 'TASK_BOARD.csv')

# 期望的交付物（用于判定完成度，不靠 Agent 自述）
EXPECTED = {
    'T-U059': ['outputs/u059/U059_CORRECTIONS.md',
               'outputs/u059/CORRECTION_MATRIX.csv',
               'outputs/u059/MODEL_REGISTRY.json',
               'outputs/u059/REGRESSION_RESULTS.csv',
               'outputs/u059/IMPACT_REGISTER.csv',
               'outputs/u059/U059_VERDICT.json'],
    'T-U060': ['outputs/u060/RAW_OBSERVATIONS.csv',
               'outputs/u060/RECONSTRUCTION.csv',
               'outputs/u060/DESIGN_SUPPORT.csv',
               'outputs/u060/RESPONSE_MATRIX.csv',
               'outputs/u060/RANK_TEST_PREREGISTRATION.md',
               'outputs/u060/UNCERTAINTY_REPORT.md',
               'outputs/u060/U060_VERDICT.json'],
    'T-U061': ['outputs/u061/ERROR_SOURCE_AUDIT.csv',
               'outputs/u061/BENCHMARK_PAIRS.csv',
               'outputs/u061/ERROR_COVARIANCE.csv',
               'outputs/u061/ERROR_BUDGET.md',
               'outputs/u061/REACTION_CYCLES.csv',
               'outputs/u061/COMPUTE_PREFLIGHT.md',
               'outputs/u061/JOB_REGISTRY.csv',
               'outputs/u061/U061_VERDICT.json'],
    'T-U062': ['outputs/u062/SCAN_INVENTORY.csv',
               'outputs/u062/SCAN_NORMALIZED.csv',
               'outputs/u062/PARAMETER_ESTIMATES.csv',
               'outputs/u062/FIM_SPECTRUM.csv',
               'outputs/u062/PROFILE_LIKELIHOOD.csv',
               'outputs/u062/DESIGN_COMPARISON.csv',
               'outputs/u062/U062_VERDICT.json'],
    'T-U063': ['outputs/u063/SPECIES_REGISTRY.csv',
               'outputs/u063/REACTION_REGISTRY.csv',
               'outputs/u063/THERMO_SPEC.md',
               'outputs/u063/FREE_ENERGY_ACCOUNTING.md',
               'outputs/u063/MODEL_LIMITS.md',
               'outputs/u063/CONSISTENCY_TESTS.csv',
               'outputs/u063/U063_VERDICT.json'],
    'T-U064': ['outputs/u064/PREREGISTRATION_R.md',
               'outputs/u064/PREREGISTRATION_E.md',
               'outputs/u064/PREREGISTRATION_I.md',
               'outputs/u064/GATE_DECISION.json',
               'outputs/u064/U064_VERDICT.json'],
    'T-REV': ['outputs/u32/REVIEW_INDEX.json'],
}

# Lead 自己的产出（不属于任何 Agent）
LEAD_OUTPUTS = {
    'T-U059': ['outputs/u059/LEAD_CORE_COUNTEREXAMPLES.csv'],
    'T-U061': ['outputs/u061/LEAD_RHO_THRESHOLD.md',
               'outputs/u061/LEAD_RELATIVE_VS_ABSOLUTE.md'],
    'T-U062': ['outputs/u062/LEAD_FAIR_COMPARISON.csv',
               'outputs/u062/LEAD_LIGAND_VS_FEED_GRADIENT.csv'],
}


def main():
    rows = list(csv.DictReader(io.open(BOARD, encoding='utf-8')))
    for r in rows:
        tid = r['task_id']
        exp = EXPECTED.get(tid, [])
        got = [p for p in exp if os.path.exists(p)]
        lead = LEAD_OUTPUTS.get(tid, [])
        lead_got = [p for p in lead if os.path.exists(p)]

        if tid == 'T-REV':
            status = 'READY' if not os.path.exists('outputs/u32/REVIEW_INDEX.json') else 'COMPLETE'
        elif len(got) == 0:
            status = 'RUNNING' if lead_got or any(
                os.path.isdir(os.path.join('outputs', tid.split('-')[1].lower()))
                for _ in [0]) else 'READY'
        elif len(got) < len(exp):
            status = 'PARTIAL'
        else:
            status = 'REVIEW'

        r['status'] = status
        r['evidence_grade'] = (
            'LEAD_ONLY' if (not got and lead_got) else
            ('AGENT_DELIVERED' if got else 'NONE'))
        r['notes'] = ('expected %d/%d ; lead_side %d'
                      % (len(got), len(exp), len(lead_got)))
        if got or lead_got:
            r['started_at'] = r['started_at'] or NOW

    with io.open(BOARD, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    print("TASK_BOARD.csv updated:")
    for r in rows:
        print("  %-8s %-10s %s" % (r['task_id'], r['status'], r['notes']))


if __name__ == '__main__':
    main()
