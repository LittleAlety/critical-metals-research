# dsh-team-conductor 协作规范

依据 [插件 README](https://github.com/LittleAlety/dsh-team-conductor/blob/main/README.md)、[v1.8.2 Release](https://github.com/LittleAlety/dsh-team-conductor/releases/tag/v1.8.2)、[v1.8.0 兼容修复](https://github.com/LittleAlety/dsh-team-conductor/releases/tag/v1.8.0)。2026-11-26 发布 v1.8.2，仓库报告 90/90；本包未本机运行测试。README 内含旧 0.7.0/0.2.0-rc.2 段，优先核对当前 release、源码与本机状态。

| 角色 | 职责 | 写入所有权 |
|---|---|---|
| Lead | 总目标、分配、审核、整合、预算、恢复 | 根目录与正式汇总 |
| literature | 原始文献、引用矩阵 | literature/ 与分配的 references 文件草稿 |
| data | 数据获取、许可、去重、覆盖 | datasets/ |
| chemistry | 物种、机制、计算试点设计 | chemistry/ 与指定 knowledge 文件 |
| reviewer | 独立反证、引用、统计审查 | reviews/ |

先 team_overview、team_task_list；只在需要时 team_member_add，使用自包含 brief。team_task_add 写 title/details/acceptance/deps/files/priority；必须按实际工具 schema 调用。每次修改任务从最新列表取得 expected_revision（CAS），冲突重新读取，不盲重试。成员 complete 提交 report 进入 review，Lead approve 或 reject（含 review_note）。Lead 自己任务需另外进行 Reviewer 审查。文件重叠警告并非锁，分配唯一写入者。避免成员与 Lead 同时修改汇总表。

优先复用空闲健康成员；上下文接近饱和时先写交接、检查 compact 服务或更换成员。暂停用 retire 而非删除，避免丢失编排历史。注意下线成员 lastTurn 可能未知，结合日志判断。

## 自动运行分层
- Goal：Lead 的持续研究目标、预算及停止条件。
- Conductor：共享任务板、依赖、审议；只选一种团队控制面。
- Schedule：每日/每周只读审计或写独立报告，不与 Lead 同时更新状态。
- Workspace：Markdown 为持久研究事实；任务板负责运行态。根 TASK_QUEUE 是导出的任务计划与映射，不另建竞争调度器。

## 初始配置建议（不自动应用）
Desktop 优先 auto，确认实际 engine=session；本机版本与工具注册必须验证。DSH 0.2.2 起 Team API 变动，插件文档要求 session/conductor 接管时禁用 agent-team/tool-agent-team/ui-agent-team（若当前 profile 存在这些 ID）；先备份，依据当前版本检查，不能盲覆盖 patch。初始 autoAssign.enabled=false；因为自动派活未必理解专业分工，先 Lead 显式指派。通过依赖、CAS、文件范围、完成/退回和失败测试后才考虑开启；启用也要限制任务数、预算和同时间运行数。syncMemberModels 默认 true，切换可能更新全局默认模型；不擅自改模型或 profile。

示意 patch（需在实际 profile 核对并保留其余已有配置，不是完整配置）：
```yaml
- id: team-conductor
  config:
    delegationEngine: auto
    autoAssign:
      enabled: false
    syncMemberModels: true
```

插件侧车位于 $DSH_HOME/dsh-team-conductor/teams/<rootSessionId>.json。备份时考虑该目录与 Workspace。不得手改运行中的侧车；损坏应暂停并备份。Host 关闭不持续执行；重启后检查 Goal 是否需用户 resume。Schedule 不保证 exactly-once，任务应幂等。普通独立成员会话不保证独立权限沙箱；用实际权限配置限制项目目录和外部操作。
