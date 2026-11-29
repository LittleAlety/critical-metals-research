# 环境与工具核验报告（SYS-01）

生成时间：2026-11-27T20:23+08:00（Asia/Shanghai）｜执行者：Lead（root agent，session engine）｜状态：已完成，供成员复用的实测事实

> 本文件记录**本机实测**状态，不替代种子文档。与种子文档冲突时，以本文件为准并回写 CHANGELOG。

## 1. 环境

| 项 | 实测值 |
|---|---|
| 工作目录 | `F:\偷偷做点东西`（DSH session cwd） |
| 项目根目录 | `F:\偷偷做点东西\Critical-Metals-Research-v0.2\`（60 文件，v0.2） |
| 来源包 | `F:\偷偷做点东西\Critical-Metals-Research-v0.2.zip`（97767 B） |
| 完整性 | `MANIFEST.sha256` 全部校验通过 ⇒ 可信基线，工作不越出该目录 |
| DSH 安装 | `D:\个人\deepseek\resources\app.asar`（199.4 MB），版本 **0.2.2-rc.5**（从包内 package.json 解析；无 DSH 核心源码落盘） |
| 更新通道 | `app-update.yml` = nightly |
| DSH 家目录 | `%USERPROFILE%\.dsh`（`.credentials.yaml*` 禁止读取） |
| Web GUI | http://127.0.0.1:62026 |
| 时区 | Asia/Shanghai（会话与浏览器时钟） |

## 2. 工具清单（实测可调用的）

- 团队：`team_overview`、`team_member_add/edit/delete`、`team_capacity_set`、`team_message`、`team_task_add/list/update`。
- 目标/调度：`create_goal/get_goal/update_goal`、`schedule_create/edit/view/list`。
- 子代理：`subagent`、`subagent_fork`、`send_message`、`list_agents`、`interrupt_agent`、`wait_agent`。
- 文件/检索：`read`、`ops_inspect_local_file`、`ops_glob`、`ops_grep`、`ops_replace`。
- Shell：`bash`（本运行时**不可派发 `ops_bash`**；长脚本写文件后传 `script_path`）。PowerShell 工具存在但本项目一律用 bash。
- 技能：`diagnose-windows-sandbox-acl`、`dsh-doc`、`office`、`office-docx`、`office-pptx`、`office-xlsx`。
- 文件策略：danger-full-access（不请求沙箱升级）。

## 3. 插件契约（实测）

| 项 | 实测 |
|---|---|
| 插件 | `dsh-team-conductor` v1.8.2（`default-workspace/work/dsh-team-conductor/`，MIT，ESM） |
| Profile 挂载 | `profiles/desktop/cordis.patch.yml` 第 42–49 行：`team-conductor`，config = `dedupeSettlementNotices: true`、`blockDeletedTargets: true`、`maxOverviewNotices: 12`、`delegationEngine: auto` |
| 内核 Team 层 | 第 55–60 行 `agent-team`/`tool-agent-team`/`ui-agent-team` 已 `disabled: true`（0.2.2 重新启用会与插件工具撞名） |
| Patch 备份 | 0.2.2-rc.5 升级曾以极简默认覆盖本文件；已恢复，旧层留存 `cordis.patch.yml.bak-1795711154780` |
| 引擎解析 | `delegationEngine: auto` 惰性解析：`sessionController.create` 存在 ⇒ **session 引擎**（成员为普通独立会话，名册在插件侧车） |
| 侧车位置 | `$DSH_HOME/dsh-team-conductor/teams/<rootSessionId>.json`；本 Team 根 = `session-0a520c9c-b934-4a6c-8b15-d647844eebc0` |
| 陈旧侧车 | 同目录另有 13 个旧 `session-*.json` + `root-lead.json`（成员 `alpha`，conductor 引擎，2026-10-25）。旧 conductor 子代理会话**不自动迁移**，不属本 Team，不手工修改 |
| 成员上限 | session 引擎无 Team 成员名额上限，`team_capacity_set` 仅返回说明 |
| 上下文压缩 | **未挂载**：`team_member_edit(action=compact)` 不可用 ⇒ 饱和时写交接 + 新建成员，不反复唤醒 |
| 全局配置 | 依 `standards/SAFETY_AND_BUDGET.md` 与 START_PROMPT，Lead 不改全局 profile/插件配置 |

## 4. 自动派活（重要更正）

`cordis.patch.yml` 的 `team-conductor.config` **未写** `autoAssign.enabled: false`，而插件 `lib/index.js:3829` 为 `enabled: raw.autoAssign?.enabled !== false` ⇒ 默认 **ON**（15 秒一拍，每拍 1 个），见 `lib/index.js:3997-4005` 安装定时器。

- 更正记录：`agents/toolProbe.2026-11-27.json` 曾据 DEC-003 推断为 OFF；实测为 ON，已在该文件追加 `revision_notes`，不做静默修改。
- 处置：关闭它需要改全局 profile，属禁止操作 ⇒ **不改**。改为结构性防范：任务建板后**立即由 Lead 显式 assign 到指定成员**（自动派活只派发无 owner 的 ready 任务），并每轮用 `team_task_list` 复核归属；若发生误派，`release` 后重新 assign。
- 助手事实：调度只把「无 owner + 依赖已 done + 不与在制任务撞文件」的任务发给空闲成员。

## 5. 初始状态（实测）

- `team_task_list`：0 条（本 Team 板为空）。
- `get_goal`：null。
- `schedule_list`：0 条。
- `team_overview`：session 引擎、0 成员、Lead 诊断曾有 1 次上游失败（2026-11-27 03:01:38Z HTTP 502 EAC_UPSTREAM_FAILED，属上游 LLM 抖动，非工具/插件故障）。
- 成员会话目录 `~/.dsh/agent-team-members/` 为空。

## 6. 启动动作与验收路径

1. 建 3 个长期成员：`literature`→`literature/`、`data`→`datasets/`、`chemistry`→`chemistry/`（≤3 并行，brief 自包含）；`reviewer` 首次审议需要时再建。
2. 建板：SYS-01（Lead 自有跟踪）+ LIT-01 / DATA-01 / CHEM-01（相互无依赖，仅 SYS-01 前置），随后立即显式 assign。
3. 建唯一 Goal：G0→G1 验收驱动，首轮 ≤24 轮预算。
4. 建三个只读定时任务：每日 09:00、每周日 20:00、每月一次；幂等、不唤醒成员、不建第二个 Goal。
5. 验收路径自检：`team_task_add`→`team_task_list`（读取 expected_revision）→`team_task_update(assign)`→成员 `complete`（进入 review）→Lead `approve`/`reject`（CAS 冲突时重读，不盲重试）。

## 7. 未解决 / 风险

- 宿主重启后 Goal 是否需用户 resume、Schedule 是否准一次执行：需真机验证（协议已要求幂等）。
- 自动派活 ON：误派风险由显式 assign + 每轮 list 复核控制（见 §4）。
- DSH 核心无源码，插件问题只能用侧车 CLI（`bin/dsh-team.js`）与 `tests/smoke.mjs` 定位。