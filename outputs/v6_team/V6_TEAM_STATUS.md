# v6 团队启动记录（Lead）

- 时间：2026-12-03 07:00 (+08:00)
- 触发：用户要求「清空任务和成员，重新启动 member，注意还用 aiclub」

## 已执行的清理
- 旧成员全部删除（reviewer / auditor / litscout / doe / newdata）—— Team 关联归档，会话本身保留
- 任务板上唯一滞留的 `t19`（in_progress 2 天）已 cancel
- 现有板上仅旧任务（done），新任务为 t21/t22/t23

## 新建成员（全部 aiclub/deepseek-v4.1-flash）
| 成员 | 别名 | 模型 | 负责 |
|---|---|---|---|
| literature-scout | lit | aiclub/deepseek-v4.1-flash | T01 文献缺口侦察 |
| independent-auditor | aud | aiclub/deepseek-v4.1-flash | T12 四项核心声明盲审 |
| table-extractor | tab | aiclub/deepseek-v4.1-flash | T13 Mowafy 转录+条件 |
| identity-curator | ident | aiclub/deepseek-v4.1-flash | T11 LI/LII 结构验证 |

**注意**：首次 `team_member_add` 时 literature-scout 继承了 Lead 的 workbuddy，
已用 `team_member_edit(action=model)` 切到 aiclub，并触发 sync（Lead 也切了）。
后续 3 名成员创建时直接指定 `model=aiclub/deepseek-v4.1-flash`，未再继承。

## zip 已读内容（165 文件，SHA256SUMS 9/9 通过）
- `README.md` / `CHANGELOG_v6.md` / `DATA_DICTIONARY.md` / `SUMMARY*.json`
- `agent_team/`: LEAD_PROMPT、CURRENT_MODE、TEAM_ROLES（10 角色）、TASK_BOARD（T01–T16）
- `audit/EVIDENCE_QUALITY_L0_L4.md`（L0–L4 分级）
- `audit/C235_C236_SECOND_LAYER_AUDIT.md`（与我上一轮结论一致，且已独立核对 Figure 1）
- `audit/liu2022_structure_verification.csv`（**canonical SMILES 已给，描述符与我 C234 完全一致**）
- `audit/TODGA_THDGA_cross_source_conflict.csv`（Mowafy 8/8 THDGA>TODGA）
- `hypothesis_registry_v6.csv`（**H01–H17，全部 PROPOSED/PROPOSED_NOT_CONFIRMED**）
- `hypotheses/H16`、`H17`

## 本轮关键认知
1. **v6 包独立复核了我上一轮的 C234**：LI/LII 的 SMILES 与 20 个描述符逐项相同（BertzCT 340.569/356.569、
   BalabanJ 3.680/4.183、asymmetry flag 0/1），且标注「Figure 1(b),(c) connectivity visually checked」。
   ⇒ **我上一轮「SMILES 是重建的」这个顾虑，包方已独立解决。**
2. **包里明确指出我可能漏掉的条件适用性问题**：
   - Liu 2022 的 LI 数据来自 ref.16，**不能继承 LII 的 40/60 n-octanol/kerosene、O:A=1:1、[Ln]=3 mM、30 min**
   - `[L]=0.024 M` 来自 **Table 2 caption**，不是 Table 1 D 数据的已确认浓度
   - Chen 2020 的 triplicate **只适用萃取实验与荧光滴定**，不适用 NMR / 微量热
   - Chen/Mowafy 的 TODGA/THDGA 排序差异**同时伴随酸度、稀释剂、接触时间变化**
   ⇒ **这 4 条我在 C233/C236 里没有全部写清，需要在后续报告中补。**
