# 验收和解锁协议

工作包状态与科学证据分开。任务状态：READY/RUNNING/REVIEW/COMPLETE/PARTIAL/BLOCKED/FAILED/DEFERRED。证据标签：PROVEN（严格数学命题且写明假设）、DERIVED、SYNTHETIC、COMPUTATIONALLY_SUPPORTED、EXPERIMENTALLY_SUPPORTED、DESCRIPTIVE、EXPLORATORY、NOT_TESTED、NOT_IDENTIFIABLE、BLOCKED_BY_DESIGN、BLOCKED_BY_DATA、UNCERTAIN、REFUTED（指定被否证命题）。禁止跨维度自动升级。

| 门禁 | 必须提供 | 失败处理 |
|---|---|---|
| G0 基线 | 固定 commit/tree 可检出，关键输入哈希，环境和 Agent 分配实际记录，历史文件不覆盖 | 停止共享文件修改，允许隔离预检 |
| G59 纠错 | M01–M12 有逐项裁决与证据；反例测试、CPFE 高低负载/多态/酸库存/相比/极限测试；受影响产物重算或标过时；独立复核 | 相关分支禁止进入正式推断 |
| G60 响应 | 原始逐金属 D 或可识别反推、明确变量与单位、共同局部支持域、误差协方差、统计检验预注册；合成覆盖率测试 | 仅允许探索性或描述性结果 |
| G61 差分 | 物种与反应配平、相同参考态、误差来源核实、独立基准与不确定性；试点运行/失败记录；差分基线比较 | 协方差未验证则只报敏感性分析，不升级预测等级 |
| G62 辨识 | 同配体真实梯度、噪声模型、统一参数尺度、奇异谱和参数区间、独立分组；设计目标与成本相同 | 分开报告结构与实际辨识，不宣称参数已估计 |
| G63 热力学 | 可追溯反应、元素/电荷守恒、相基准、储库条件、热力学一致性、极限退化和反例测试 | 限定可用家族与条件，禁止跨家族外推 |
| G64 验证 | 对应 G59+专业门禁满足；真正独立未见测试来源（或明确回顾性等级）、预注册冻结、可执行模型、对照、Reviewer | 独立分支 `BLOCKED`，不降门槛 |

U064 可分为 G64-R（响应维数）、G64-E（相对自由能）、G64-I（条件迁移）；不因其中一项失败阻断其余合格任务。G64-R 若用已知1970数据只能称回顾性检验；统计结论依据数据而非事先指定。跨家族盲预测还须满足 G63；历史 U053 不因新编号自动解锁。

每次审查记录 reviewer_id、actual_model、baseline_commit、baseline_tree、computed_at（UTC或带偏移）、input_hashes、executed_commands、exit_codes、findings、verdict、supersedes。报告追加，旧报告对旧快照仍有效。不可复算的数字标 UNVERIFIED。Lead 与 Reviewer 不共享待检验实现的派生答案，独立推导后再对比。

结题按五轴报告：工程完成度、数学正确性、计算验证、实验支持、跨家族预测。记录已完成/未完成及实际独立来源、样本、模型计算与测试数量；不以文件数充当证据。当前阶段允许 PARTIAL 或 BLOCKED，不自动写 PARTIALLY_SUPPORTED。
