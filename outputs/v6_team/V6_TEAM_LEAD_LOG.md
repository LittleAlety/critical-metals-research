# Lead 执行日志（v6 重启后）

## 2026-12-03 15:00 — 组队完成

### 用户诉求
「这里面可不止一个假设，都要解决哦，而且团队人员也不少」
⇒ 我此前只覆盖了 H01/H16（2个假说）和 4 个角色，**明显不足**。

### 实际规模核查
- **假说 17 个**（H01–H17），全部 `PROPOSED` / `PROPOSED_NOT_CONFIRMED`
- **TEAM_ROLES 定义 10 个角色**
- 包内 `TASK_BOARD.csv` 有 T01–T16

### 已组队（8 名，全部 aiclub/deepseek-v4.1-flash）
| 成员 | 假说覆盖 | 状态 |
|---|---|---|
| literature-scout | 数据前提（全假说） | 第1轮空交付，已追问 |
| independent-auditor | H14 + 全部盲审 | running |
| table-extractor | H08/H10 + Mowafy 转录 | running |
| identity-curator | H01/H02/H15 结构侧 | running |
| **statistician** | **H01/H02/H03/H04/H07/H15/H16** | running |
| **figure-extractor** | H07/H16 曲线 | running |
| **phase-behavior-scout** | **H11/H12/H17** | running |
| **qm-conformer** | **H05/H06/H09** | running |

### 覆盖核对：17/17 有主责
见 `ASSIGNMENT_MATRIX.md`。H12 依赖 md-mechanism（未建，需先有预检结果）。

### 未建的 2 个角色及理由
- **github-api-scout**：需 SAFE_API_KEY，无 key 时只能公开检索，价值有限
- **md-mechanism**：H12 需力场验证+轨迹，成本高，等 qm 预检

### 已定纪律
1. 每个假说必须给四态之一（SUPPORTED/COUNTEREVIDENCED/NOT_IDENTIFIABLE/PENDING）
2. 报 n（DOI 数 vs 金属对数）
3. 无显著性 ≠ 相同
4. 派生量存 parent_ids
5. L0/L1 只作背景
6. **找不到数据 = NOT_IDENTIFIABLE，是合格结论**

### 已知问题
- literature-scout 第 1 轮「完成」但 staging/lit/ 为空 —— 已发消息要求三行直接回答 + 写文件
- 上下文曾触发 CONTEXT_WINDOW_EXCEEDED（读整张任务板时），后续改用精简查询
