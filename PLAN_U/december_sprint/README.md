# PLAN U — December Sprint Execution Package

**周期：2026-12-04 至 2027-01-04**  
**目标：** 通过 AI Agent Team 并行完成 Gergoric 数据审计、自洽多金属热力学模型、UT01–UT07 检验、来源留出预测和 CPFE v1.0 候选理论。

> 本包是执行规范与可复现代码起始架构，不包含伪造的实验数据，也不声称研究已经完成。

## 快速启动
1. 阅读 `docs/00_MASTER_PLAN.md`、`docs/01_EXECUTION_RUNBOOK.md`。
2. 所有成员阅读 `docs/02_PREREQUISITE_KNOWLEDGE.md`。
3. Lead 分发 `docs/15_AGENT_MASTER_PROMPT.md` 并按 `docs/03_AGENT_TEAM.md` 分工。
4. 原始文献只读保存到 `data/raw/`；派生数据另存。
5. 复制 `templates/data/` 的CSV模板，填入可追溯数据。
6. 安装：`python -m pip install -e ".[dev]"`。
7. 测试：`pytest -q`。
8. 验证表：`python scripts/validate_tables.py --data-dir data/processed`。
9. 哈希：`python scripts/hash_manifest.py --root data --output outputs/data_manifest.sha256`。
10. 通过数据准入门禁后才拟合；外部测试集在模型冻结前不得解盲。

## 原则
- `observed / digitized / derived / simulated`严格区分。
- `ICP-OES (ppm scale)`不是正式LOD/LOQ。
- SF不能单独恢复绝对D；必须有对应绝对D或原始浓度。
- 同源图、表、D、SF不能重复计为独立证据。
- 优化器收敛不等于参数可辨识；拟合改善不等于机制成立。
- 不允许用测试集调参后仍称盲预测。
- 允许理论失败；不允许为得到正面结果改变核心定义。

## 既有研究起点（均须在执行中独立复核）
- Gergoric 2017：5种稀释剂×5个TODGA浓度；Table 2有Dy/Nd、Dy/Pr共50个SF；Fig. 3展示绝对D。
- 原文提及ICP-OES的ppm量级，但没有给出萃取水相测量的正式LOD/LOQ。
- 约35 ppb Dy水相浓度是由D和物料衡算反推的估计，不是原始ICP读数。
- 既有15条曲线/5来源跨来源预测是探索性结果，需按本包的锁箱协议重验。

## 目录
`docs/`研究规范；`templates/`数据与操作模板；`src/cpfe/`代码起始模块；`scripts/`命令行工具；`tests/`测试；`config/`配置；`MANIFEST.json`文件哈希。

本月可以交付CPFE v1.0候选理论及清晰适用边界，不保证全部机制被证明，也不保证所有文献数据可恢复。
