# T01 Literature Gap Reconnaissance — Findings
**Date**: 2026-12-03  
**Agent**: literature-scout  
**Shared task**: t21 (recovery_queue_v6)

## Executive Summary
Recovery_queue_v6.csv 列出的 4 个核心缺口均已逐项核实。**R6-01（An 2024 SI）是本轮价值最高且最明确的阻塞项**：RSC 以 HTTP 403/404 拦截，标准 SI 路径 `d4gc01146e1.pdf` 不存在，包内无本地副本。其余三项中，R6-02 部分解决（源 PDF 已有），R6-03 和 R6-04 仍阻塞或已存在本地副本。R6-05/06/07 未在本轮展开。

## Item-by-Item Findings

### R6-01 An 2024 SI (DOI 10.1039/D4GC01146E) — **BLOCKED**
- **标题确认**：*Agile synthesis and automated, high-throughput evaluation of diglycolamides for liquid–liquid extraction of rare-earth elements*, Green Chemistry, 2024, 26(12).
- **RSC 文章页**：`https://pubs.rsc.org/en/content/articlehtml/2024/gc/d4gc01146e` → **HTTP 403**（反爬拦截）。
- **RSC SI PDF 标准路径**：
  - `https://www.rsc.org/suppdata/d4/gc/d4gc01146e/d4gc01146e1.pdf` → **HTTP 404**
  - 备选路径 `.../2024/d4gc01146e1.pdf` 和 `...d4gc01146e2.pdf` → **HTTP 404**
- **OSTI 元数据页**：`https://www.osti.gov/biblio/2352801` → HTTP 200，可确认 DOI/作者/期刊，但不托管 SI。
- **本地缓存**：`sources/`、`web_extension_v5/local_primary_sources/` 中均无 `d4gc01146e1.pdf`。
- **结论**：公开获取路径均失败。不能凭摘要或检索片段提取 Tables S14–S20 的数值。

### R6-02 Chen 2020 原始重复数据 (DOI 10.1016/j.ica.2020.119928) — **PARTIALLY_RESOLVED**
- **源 PDF 本地已有**：`sources/original_pdfs/Chen2020_ICA_119928.pdf`（3,504,279 bytes；SHA256: `6cca80f2de26f5603b83638a8fc976b572844b881fbbdf20bfb0c65bfbd726ce`）。
- **ScienceDirect 文章页**：HTTP 403。
- **Elsevier SI 直接路径**：`https://ars.els-cdn.com/content/image/1-s2.0-S0020169320311928-mmc1.pdf` → HTTP 404。
- **现有审计状态**：`audit/chen2020_replicate_scope.csv` 已记录 triplicate 范围（提取实验 + 荧光滴定各 3 次），但 ± 的 SD/SE 语义未明，三次原始值未公开。
- **结论**：主文章已核实；**原始三次重复值仍不可获取**。

### R6-03 Liu 2020 原始来源 (JRNC 325:409–416) — **BLOCKED**
- **标题确认**：*Extraction and stripping behaviors of 14 lanthanides from nitric acid medium by N,N′-dimethyl-N,N′-dioctyl diglycolamide*, J. Radioanal. Nucl. Chem., 2020, 325(2), 409–416。
- **Springer 落地页**：`https://doi.org/10.1007/s10967-020-07187-5` → HTTP 200（元数据可达），**PDF 需登录**。
- **开放获取镜像**：搜索 core.ac.uk、ResearchGate、OUCI、arXiv、HAL 均未找到该文全文。
- **本地缓存**：包内无对应 PDF。
- **结论**：公开获取失败。LI 的原始条件（酸度、溶剂、O:A、温度、配体浓度）**无法从原文中提取**，不能继承 LII 的条件。

### R6-04 Liu LI/LII 结构表示 (DOI 10.1039/d1ra07020g) — **RESOLVED**
- **本地副本**：`sources/original_pdfs/Liu2022_d1ra07020g.pdf`（773,148 bytes；SHA256 与 web_extension_v5 副本一致）。
- **视觉核对**：Figure 1 已由 Lead 核对（`sources/figures/Liu2022_Fig1_LI_LII_structure_crop.png` + PDF p.2 渲染）。
- **canonical SMILES**：已由 identity-curator 与 Lead 双方确认：
  - LI: `CCCCCCCCN(C)C(=O)COCC(=O)N(C)CCCCCCCC`
  - LII: `CCCCCCCCN(CCCCCCCC)C(=O)COCC(=O)N(C)C`
- **结论**：结构身份已核实；命名差异（T2EHGGA vs T2EHDGA）已记录。

## Out of Scope This Round
- **R6-05 / R6-06 / R6-07**（TODGA/THDGA 溶解度、跨文献匹配条件排名、聚集-萃取配对）：未在本轮展开，留给后续 phase-behavior-scout / statistician。

## Compliance Notes
- 未使用摘要/检索片段作为表格数值（L0 证据未进严格面板）。
- 未虚构 DOI、页码或表号。
- 所有受限访问均记录 HTTP 状态码，未绕过。
- 未重复下载已核实文件（Chen2020、Liu2022 PDF 均未重新获取）。
- 所有记录均包含 URL、访问时间、许可和 SHA256（或 N/A）。

## Next Steps Recommended
1. **R6-01**：尝试通过机构订阅或直接联系作者（Lun An / Long Qi, Ames NL / Purdue）获取 SI PDF。
2. **R6-02**：联系 Chen 2020 通讯作者索取三次原始读数。
3. **R6-03**：同上，通过机构访问或作者索取 Liu 2020 JRNC 全文。

## Round 2 Update (2026-12-03 15:22 CST)
- **本轮动作**：确认 An 2024 SI 的 RSC 端点仍为 403/404；本地缓存仍无 `d4gc01146e1.pdf`。未发起新的外部检索。
- **R6-05 / R6-06**：本轮未展开，状态仍为 OPEN。
- **R6-04**：状态已从 PARTIALLY_RESOLVED 更新为 RESOLVED（Figure 1 视觉核对完成；canonical SMILES 双方确认）。
- **结论**：An 2024 SI 仍为 BLOCKED；本包无新增公开数据。
