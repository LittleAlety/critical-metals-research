# H01–H17 分工矩阵（Lead，2026-12-03）

## 8 名成员 × 17 个假说

| 成员 | 负责假说 | 任务板 | 状态 |
|---|---|---|---|
| **literature-scout** (lit) | 数据获取（全假说的前提） | t21 | running |
| **table-extractor** (tab) | H08/H10 数据；Mowafy 转录 | t23 | running |
| **identity-curator** (ident) | H01/H02/H15 结构侧；LI/LII 验证 | T11 | running |
| **independent-auditor** (aud) | H14 + 全部结论的盲审 | t22 | running |
| **statistician** (stat) | **H01/H02/H03/H04/H07/H15/H16（7个）** | 待建 | running |
| **figure-extractor** (fig) | H07/H16 曲线；C 组图数据 | 待建 | running |
| **phase-behavior-scout** (phase) | **H11/H12/H17（3个）** | 待建 | running |
| **qm-conformer** (qm) | **H05/H06/H09（3个）** | 待建 | running |

## 覆盖核对

| 假说 | 主责 | 副责 | 覆盖 |
|---|---|---|---|
| H01 | stat | ident | ✅ |
| H02 | stat | ident, tab | ✅ |
| H03 | stat | qm | ✅ |
| H04 | stat | tab | ✅ |
| H05 | qm | — | ✅ |
| H06 | qm | — | ✅ |
| H07 | stat | fig | ✅ |
| H08 | tab | stat | ✅ |
| H09 | qm | ident | ✅ |
| H10 | tab | fig | ✅ |
| H11 | phase | qm | ✅ |
| H12 | phase | md-mechanism(未建) | ⚠️ |
| H13 | aud | lit | ✅ |
| H14 | aud | tab | ✅ |
| H15 | stat | ident | ✅ |
| H16 | stat | fig | ✅ |
| H17 | phase | lit | ✅ |

**17/17 有主责。H12 依赖 md-mechanism，暂未建（需先有 QM/MD 预检结果）。**

## 未建成员及原因
- **github-api-scout**：需 SAFE_API_KEY；无 key 则只能做公开 GitHub 检索，价值有限。
  除非 lit 报告发现关键数据在 GitHub/Zenodo，否则暂不建。
- **md-mechanism**：H12 需要力场验证 + 轨迹，成本高。等 qm 的可行性预检结果再决定。
- **figure-extractor 已建**、**phase-behavior-scout 已建**、**qm-conformer 已建**、**statistician 已建**。

## 判定纪律（全部成员）
1. 四态之一：SUPPORTED / COUNTEREVIDENCED / NOT_IDENTIFIABLE / PENDING
2. 报 n（是 DOI 数还是金属对数）
3. 无显著性 ≠ 相同
4. 派生量存 parent_ids
5. L0/L1 只能作背景，L2+ 才能检验
6. **找不到数据 = NOT_IDENTIFIABLE，这是合格结论，不是失败**
