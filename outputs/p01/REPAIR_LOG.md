# P01 CSV 修复日志

- 脚本: `scripts/p01_repair_csv.py`
- 日期: 2026-11-30

## 修复前后

| 文件 | 修复前 | 修复后 |
|---|---|---|
| `LITERATURE_DATABASE.csv` | 45 行，**8/45 列数正确（17.8%）** | 42 行，**42/42 列数正确** |
| `DEEP_REVIEW.csv` | 27 行，25/27 列数正确 | 25 行，**25/25 列数正确** |

## 做了什么

- LITERATURE_DATABASE.csv: 备份已存在，保留不覆盖（审计痕迹）
- DEEP_REVIEW.csv: 备份已存在，保留不覆盖（审计痕迹）
    DEEP_REVIEW 表头合法（15 列）
- DEEP_REVIEW.csv 重建: 25 行, 修复 0 行标题溢出
- LITERATURE_DATABASE.csv 重建: 42 行（CLASSIFIED 36 + 额外保留 6）
    额外保留的 paper_id: ['P036', 'P040', 'P041', 'P042', 'P043', 'P044']
- 
- 一致性校验:
    DATABASE 列数: 42
    DEEP_REVIEW 列数: 25
    DATABASE 重复 paper_id: 0
    DATABASE 重复 DOI: 0
    DEEP_REVIEW 孤儿记录(不在 DATABASE): 0
    字段填充率(全部 30 字段): 428/1260 = 34.0%
    字段填充率(书目 8 字段): 287/336 = 85.4%
    字段填充率(深审 4 字段): 108/168 = 64.3%
    字段填充率(合计 12 字段): 395/504 = 78.4%
    **说明**: 30 字段中的 pH_range/temperature/phase_ratio/extractant_concentration 等条件字段在文献级索引里本就不存在（需逐篇读全文），故全字段填充率必然偏低；核心 12 字段才是 P01「文献索引」该达到的口径。

## 没做什么（重要）

- **没有猜任何缺失值**。CLASSIFIED 里没有的字段一律记 `UNKNOWN`。
- **没有补位**。少列的行无法确定缺哪个字段，故只取其 `paper_id`/`doi`。
- **没有编造数据**。30 列里 pH_range/temperature/phase_ratio 等约一半字段
  在原始数据源里本就不存在，因此填充率低于 100% 是**数据可得性**问题。

## 自主裁决（按用户授权「少量自主裁决」）

| 裁决 | 依据 |
|---|---|
| 保留 P041、P043、P044 | Crossref 实测 `10.3390/ma19194242` 与 `10.1155/tswj/8446347` 均返回真实标题；P044 即 P04 深读过的论文 |
| 删除 P038、P039、P045 | 三者分别与 P016、P032、P031 **DOI 完全相同**，是重复条目而非假 DOI |
| 损坏文件移入 `_deprecated_broken/` | 保留审计痕迹，不删除证据 |
