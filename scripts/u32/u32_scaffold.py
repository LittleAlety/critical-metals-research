# -*- coding: utf-8 -*-
"""
u32_scaffold.py — PLAN U 3.2 目录与任务板脚手架
=====================================================================================
CALIBER_CARD
  C  Context      : MASTER_PROMPT §3 要求输出根目录 outputs/u32/ 与工作包
                    outputs/u059/ 至 outputs/u064/，并保存 TASK_BOARD.csv。
                    协议 ACCEPTANCE.md 要求任务状态与证据标签分离。
  A  Assumption   : 无（纯文件创建）。
  L. Limitation   : 不创建 agents 的独立 worktree（本仓库为单工作区）。
  I  Input        : outputs/u32/baseline/BASELINE.json
  B  Bounds       : 只创建目录与空模板
  E  Expectation  : 目录就绪；TASK_BOARD.csv 含 7 行任务；GATE_STATUS.csv 含 7 道门禁。
  R  Reproduce    : python scripts/u32/u32_scaffold.py
"""
import csv
import io
import json
import os

ROOT = 'outputs'
DIRS = ['u32', 'u32/baseline', 'u32/reviews', 'u32/evidence',
        'u059', 'u060', 'u061', 'u062', 'u063', 'u064']

TASKS = [
    # task_id, workpackage, agent, owner_role, status, priority, gate, output_dir
    ('T-U059', 'U059 数学纠错与封存', 'agent1-cpfe-audit', 'Agent A',
     'READY', 100, 'G59', 'outputs/u059'),
    ('T-U060', 'U060 集体响应与1970资料', 'agent5-data', 'Agent B',
     'READY', 80, 'G60', 'outputs/u060'),
    ('T-U061', 'U061 差分自由能与误差结构', 'agent3-gibbs', 'Agent C',
     'READY', 95, 'G61', 'outputs/u061'),
    ('T-U062', 'U062 多条件辨识与计算设计', 'agent4-identifiability', 'Agent D',
     'READY', 95, 'G62', 'outputs/u062'),
    ('T-U063', 'U063 跨家族热力学统一', 'agent2-multistate', 'Agent E',
     'READY', 85, 'G63', 'outputs/u063'),
    ('T-U064', 'U064 第一轮实证检验（条件启动）', 'agent6-molecular', 'Agent F',
     'READY', 60, 'G64-R/E/I', 'outputs/u064'),
    ('T-REV', '独立复核（冻结 commit 复核）', 'agent7-reviewer', 'Agent G',
     'READY', 90, 'G59..G64', 'outputs/u32/reviews'),
]

GATES = [
    # gate_id, name, requires, status, blocker
    ('G0', '基线', '固定 commit/tree 可检出，关键输入哈希，环境与 Agent 分配实际记录',
     'PASS', ''),
    ('G59', '纠错', 'M01–M12 逐项裁决 + 反例测试 + CPFE 边界测试 + 受影响产物重算',
     'PENDING', '待 U059 交付'),
    ('G60', '响应', '逐金属 D 或可识别反推、共同局部支持域、误差协方差、预注册',
     'PENDING', '待 U060 交付'),
    ('G61', '差分', '物种/反应配平、相同参考态、误差来源核实、独立基准',
     'PENDING', '待 U061 交付'),
    ('G62', '辨识', '同配体真实梯度、噪声模型、统一尺度、奇异谱与参数区间',
     'PENDING', '待 U062 交付'),
    ('G63', '热力学', '可追溯反应、元素/电荷守恒、相基准、储库条件、一致性',
     'PENDING', '待 U063 交付'),
    ('G64-R', '验证-响应维数', 'G59+G60 满足 + 独立未见来源或明确回顾性等级',
     'PENDING', '依赖 G59/G60'),
    ('G64-E', '验证-相对自由能', 'G59+G61 满足 + 预注册冻结 + 对照',
     'PENDING', '依赖 G59/G61'),
    ('G64-I', '验证-条件迁移', 'G59+G62 满足 + 独立分组',
     'PENDING', '依赖 G59/G62'),
]


def main():
    for d in DIRS:
        os.makedirs(os.path.join(ROOT, d), exist_ok=True)
    print("dirs: %d" % len(DIRS))

    # ★ 关键：脚手架【不得覆盖已存在的状态文件】。
    #   否则重跑一次 scaffold 就会把已推进的 TASK_BOARD / GATE_STATUS
    #   重置为初始 PENDING，静默丢失进展。
    #   （本缺陷在 2026-12-08 实际发生过一次：重跑全部脚本后
    #     G59–G63 从 PASS/PARTIAL 被重置回 PENDING。）
    p = os.path.join(ROOT, 'u32', 'TASK_BOARD.csv')
    if os.path.exists(p):
        print("-> %s EXISTS, not overwriting (protect progress)" % p)
    else:
        with io.open(p, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f)
            w.writerow(['task_id', 'workpackage', 'agent_name', 'owner_role',
                        'status', 'priority', 'gate', 'output_dir',
                        'started_at', 'finished_at', 'evidence_grade', 'notes'])
            for t in TASKS:
                w.writerow(list(t) + ['', '', '', ''])
        print("-> %s (%d tasks, created)" % (p, len(TASKS)))

    p2 = os.path.join(ROOT, 'u32', 'GATE_STATUS.csv')
    if os.path.exists(p2):
        print("-> %s EXISTS, not overwriting (protect progress)" % p2)
    else:
        with io.open(p2, 'w', encoding='utf-8', newline='') as f:
            w = csv.writer(f)
            w.writerow(['gate_id', 'name', 'requires', 'status', 'blocker',
                        'reviewed_by', 'reviewed_at'])
            for g in GATES:
                w.writerow(list(g) + ['', ''])
        print("-> %s (%d gates, created)" % (p2, len(GATES)))

    # Agent 注册表：如实记录实际 provider/model
    p3 = os.path.join(ROOT, 'u32', 'AGENT_REGISTRY.json')
    reg = {
        'plan': 'PLAN U 3.2',
        'requirement_from_user': 'AICLUB DeepSeek V4.1 Flash for all non-Lead members',
        'actual_provider_available': 'workbuddy-global',
        'actual_model_available': 'workbuddy-global/deepseek-v4.1-flash-sg',
        'aiclub_provider_status': 'NOT ALLOWED in this session (list_subagent_models(aiclub) -> "LLM provider aiclub is not allowed for this Session")',
        'honest_disclosure': (
            'The requested AICLUB provider route is not available in this session. '
            'The only available route is workbuddy-global/deepseek-v4.1-flash-sg, '
            'whose model IS DeepSeek V4.1 Flash. Members therefore run DeepSeek V4.1 Flash '
            'but under the workbuddy-global provider, not AICLUB. This is recorded rather '
            'than silently relabelled. If the user requires the literal AICLUB provider, '
            'this is a hard blocker for independent-agent execution.'),
        'lead_model': 'parent session model (not constrained)',
        'members': [
            {'role': 'Agent A', 'workpackage': 'U059', 'name': 'agent1-cpfe-audit',
             'provider': 'workbuddy-global', 'model': 'deepseek-v4.1-flash-sg'},
            {'role': 'Agent B', 'workpackage': 'U060', 'name': 'agent5-data',
             'provider': 'workbuddy-global', 'model': 'deepseek-v4.1-flash-sg'},
            {'role': 'Agent C', 'workpackage': 'U061', 'name': 'agent3-gibbs',
             'provider': 'workbuddy-global', 'model': 'deepseek-v4.1-flash-sg'},
            {'role': 'Agent D', 'workpackage': 'U062', 'name': 'agent4-identifiability',
             'provider': 'workbuddy-global', 'model': 'deepseek-v4.1-flash-sg'},
            {'role': 'Agent E', 'workpackage': 'U063', 'name': 'agent2-multistate',
             'provider': 'workbuddy-global', 'model': 'deepseek-v4.1-flash-sg'},
            {'role': 'Agent F', 'workpackage': 'U064', 'name': 'agent6-molecular',
             'provider': 'workbuddy-global', 'model': 'deepseek-v4.1-flash-sg'},
            {'role': 'Agent G', 'workpackage': 'Reviewer', 'name': 'agent7-reviewer',
             'provider': 'workbuddy-global', 'model': 'deepseek-v4.1-flash-sg'},
        ],
    }
    io.open(p3, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(reg, ensure_ascii=False, indent=2) + '\n')
    print("-> %s" % p3)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
