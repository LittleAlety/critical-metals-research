# R10 配体误述更正审计

任务：CHEM-02。编制：Lead（ roster 失效后单方执行）。日期：2026-11-28。

## 1 错误陈述

Co/Ni 首层水置换研究（R10，PCCP 2026, 28(25):15215–15221, DOI `10.1039/d6cp00202a`）的配体被写为 **BTP/BEP**。

核验后实为：**Cyanex 272 与 D2EHPA** 两种酸性有机磷萃取剂。

## 2 传播链（已定位）

| 环节 | 文件:行 | 性质 |
|---|---|---|
| 种子 | `knowledge/06-coordination-hydration.md:11` | **首次错误写入**：`R10（PCCP 2026, 10.1039/d6cp00202a）讨论 Co/Ni 第一水置换` 之后被续上错误配体名 |
| 复制 | `chemistry/notes/speciation_map.md:46`（原 §2.2/§2.3 段落） | CHEM-01 交付物；从 seed 抄录配体名后写入 Co/Ni 与 Ni/Cu 两个物种配对小节 |
| 复制 | `chemistry/notes/speciation_map.md:50`（同上节内第二次出现） | 同上 |

## 3 根因

1. **种子知识早于文献核验**：`knowledge/06` 的 R10 条目在 `references/REFERENCES.md` 建立之前写成，未与 REFERENCES.md:16 的 R10 行交叉核对。
2. **无「转抄前核验」关卡**：`knowledge/` → `chemistry/notes/` 的转抄链路没有任何强制核对步骤。
3. **grep 复核的盲区**（流程缺陷，已修复）：第一次全库清理用 `*.md` 顶层 glob，`knowledge/` 子目录与 `chemistry/notes/` 的子文件未被覆盖，导致 `06-coordination-hydration.md:11` 与 `speciation_map.md:46,50` 漏网。改用 `**/*.md` 递归 glob 后才定位并修正。**教训：本仓库所有 grep/glob 复核必须用 `**/*.md`，不得用 `*.md`（后者只匹配根目录）。**

## 4 更正动作（2026-11-27 Lead，2026-11-28 复核）

- `knowledge/06-coordination-hydration.md:11` → 改为 Cyanex 272 + D2EHPA，并标注误述已更正、不得外推至其他体系。
- `chemistry/notes/speciation_map.md:46`（原 46/50 两处）→ 同上，并追加指向 `references/REFERENCES.md:16` 的引用指引。
- `references/REFERENCES.md:16` → R10 行加「原"BTP/BEP"为误述，已更正」。
- `EVIDENCE_LEDGER.md` C006 → 状态 `REFUTED`，记明 BTP/BEP 无任何核验文本。

## 5 全库残留核验（2026-11-28，`**/*.md`）

对 `BTP|BEP` 做递归 grep，命中 7 处 / 5 个文件，**全部是「已撤回」的说明性上下文，无一处作为事实陈述残留**：

| 文件 | 行 | 残留性质 |
|---|---|---|
| `literature/citation_matrix.md` | 41 | 明写 `BTP/BEP` 仍为已驳错误，配体 = Cyanex 272 + D2EHPA |
| `references/REFERENCES.md` | 16 | 「原"BTP/BEP"为误述，已更正」 |
| `CHANGELOG.md` | 6 | 撤回记录 |
| `CHANGELOG.md` | 12 | 传播链撤回记录 |
| `chemistry/notes/speciation_map.md` | 46 | 「系本项目早期误述，已由 Lead 于 2026-11-27 更正并撤回」 |
| `knowledge/06-coordination-hydration.md` | 11 | 「"BTP/BEP"系误述已更正」 |
| `EVIDENCE_LEDGER.md` | 10 | C006 = REFUTED |

**结论：BTP/BEP 作为事实陈述的残留 = 0。已清空。**

## 6 建议新增的关卡规则

已同步写入 `chemistry/README.md`：从 `knowledge/` 或任何早期笔记向 `chemistry/`（或任何交付目录）转抄**配体名、论文结论、数据集规模数字**之前，必须先在 `references/REFERENCES.md` 中定位对应条目并逐字核对，记录核对人与日期；未能核对的，标注 `ABSTRACT_ONLY` / `待复核`，不得写成事实。

## 7 未解决

- R10 出版方全文（pubs.rsc.org）403，止于摘要/元数据级；SI 中是否出现其他配体**未核**。
- R10 结论为计算主导（WT-MetaD 首层水置换自由能）+ 光谱测量 + MD，**不是实验 logD 论文**；`chemistry/notes/` 中若把它当实验数据源使用，即为越界。见 `literature/citation_matrix.md`。
- 本轮 R10 复核为单方完成，**未独立双核**。