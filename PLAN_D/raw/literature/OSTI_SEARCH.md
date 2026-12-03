# OSTI.gov 检索：ORNL 作者接受版本

**目的**：查两条 2025 年高相关候选（受出版商付费墙限制）是否在 OSTI.gov 有作者接受版本（公开可下载）。

**入口**：OSTI 公开 API（`/api/v1/records`），失败时回退 HTML 搜索页。

## 执行的查询

| 标签 | 查询串 | API HTTP | 结果 | URL |
|---|---|---|---|---|
| nobley_osti | `Nobley Jensen diluents phase modifiers lanthanide` | 200 | 0 | `https://www.osti.gov/api/v1/records?q=Nobley+Jensen+diluents+phase+modifiers+lanthanide&rows=20&sort=released_date+desc` |
| doi_1 | `10.1080/07366299.2025.2511130` | 200 | 1 | `https://www.osti.gov/api/v1/records?q=10.1080%2F07366299.2025.2511130&rows=20&sort=released_date+desc` |
| doi_2 | `10.1016/j.molliq.2025.128619` | 200 | 0 | `https://www.osti.gov/api/v1/records?q=10.1016%2Fj.molliq.2025.128619&rows=20&sort=released_date+desc` |
| howarter_dga | `Howarter diglycolamide aggregation diluent` | 200 | 0 | `https://www.osti.gov/api/v1/records?q=Howarter+diglycolamide+aggregation+diluent&rows=20&sort=released_date+desc` |
| phase_modifier_ln | `phase modifiers lanthanide extraction diglycolamide` | 200 | 0 | `https://www.osti.gov/api/v1/records?q=phase+modifiers+lanthanide+extraction+diglycolamide&rows=20&sort=released_date+desc` |
| inl_lanthanide_diluent | `lanthanide extraction diluent effect Oak Ridge` | 200 | 20 | `https://www.osti.gov/api/v1/records?q=lanthanide+extraction+diluent+effect+Oak+Ridge&rows=20&sort=released_date+desc` |

## 目标文献

| DOI | 标题要点 | 机构 |
|---|---|---|
| `10.1080/07366299.2025.2511130` | diluents phase modifiers lanthanide actinide extraction | ORNL |
| `10.1016/j.molliq.2025.128619` | diluents Hofmeister diglycolamide aggregation | Purdue |

## 结果

- 去重 **21** 条；目标 DOI 命中 **0** 条；带全文链接 **20** 条

**未命中目标 DOI。**

## 局限

- OSTI 只覆盖美国政府资助实验室的报告文献，**非 ORNL 的作者可能不在**（Howarter 在 Purdue）
- 未命中**不等于原文不存在**，只等于「该库中没有」
- 仍可能有：作者的机构仓储预印本、arXiv/ChemRxiv、会议报告

---
*检索时间：2026-12-03*
*脚本：`scripts/pd_osti_search.py`（可重跑）*
*CSV：`PLAN_D/raw/literature\osti_search_results.csv`（21 行）*
