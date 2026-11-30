# C213 访问受阻日志（BLOCKED_ACCESS_LOG）

> 按 v2.1 红线：付费墙/登录墙如实记录，**不绕过**。

## 1. 已知受阻资源（来自 CRST target_sources.csv）

CRST 列出 30 个目标资源，其中本地状态非 DOWNLOADED 的 30 个：

| source_id | 优先级 | DOI/ID | 角色 | 本地状态 | 关键限制 |
|---|---|---|---|---|---|
| S01 | P0 | `10.17632/v2ntys72b6.1` | pH curve discovery | **NOT_DOWNLOADED** | Group IDs alone do not establish same-vessel pairs; pH type review; CC BY 4.0 |
| S02 | P0 | `10.1080/07366299.2025.2564381` | broad extraction and independent series  | **LOGIN_REQUIRED** | Includes computational and chromatography; verify licenses and source overlap |
| S03 | P0 | `10.1021/jacsau.2c00122` | structure/condition ML baseline | **NOT_DOWNLOADED** | Published split optimistic; ECFP-only recovery is proxy for ligand identity |
| S04 | P0 | `10.1021/acsomega.6c07482` | validation protocol and prospective comp | **NOT_DOWNLOADED** | Not independent of S03; 4 new ligands only |
| S05 | P0 | `10.1021/jacs.6c04301` | multiaxis holdback-agent series | **SI_NOT_DOWNLOADED** | BO sampled conditions nonuniform; preserve batch groups; do not call pH optimization novel |
| S06 | P0 | `10.3390/compounds4010008` | mixed feed loading response | **TRANSCRIBED** | Missing cells not zeros; exact pH and feed composition missing; source Table 5–8 verify in |
| S07 | P0 | `10.1016/j.crci.2018.09.005` | pH reversal and evidence audit | **QUARANTINE** | Cross-section discrepancy; near saturation magnifies E error; do not train |
| S08 | P0 | `10.3390/molecules27020557` | composition response and single/mixed tr | **TRANSCRIBED** | Single-metal and mixed recipes differ; no strict matches yet |
| S09 | P0 | `PMC8704705` | single/mixed TODGA and stripping | **FIGURES_NOT_EXTRACTED** | Match per-metal and total load separately; stripping stages not extraction labels |
| S10 | P0 | `10.1021/jacsau.2c00671` | holdback-agent response | **PRIOR_SEED_ONLY** | No duplicate pairs from direct SF and computed D; compare condition identity |
| S11 | P0 | `10.1016/j.seppur.2024.126701` | real NdFeB feed and loading | **PARTIAL_TRANSCRIPTION** | Table 3 capacity not logD; modifier and diluent co-vary |
| S12 | P1 | `10.1039/D5RA06417A` | phase modification equilibrium and kinet | **FIGURES_NOT_EXTRACTED** | Time-dependent and equilibrium labels separate |
| S13 | P1 | `10.1007/s12598-024-03019-7` | extractant comparisons and response curv | **NOT_DOWNLOADED** | Optimal points alone cannot establish windows |
| S14 | P1 | `10.1016/j.seppur.2025.134382` | adjacent-REE pH slope and intercept prio | **NOT_DOWNLOADED** | Potential overlap with MARIS; compare mechanistic baseline |
| S15 | P1 | `10.1016/j.jre.2025.09.016` | organophosphorus ML | **ACCESS_UNCONFIRMED** | No additive record counts across datasets |
| S16 | P1 | `PII-S1383586626013559` | CatBoost comparator | **ACCESS_UNCONFIRMED** | DOI verify against publisher metadata before ingest |
| S17 | P1 | `10.1021/jacs.5c19738` | agentic design prior art | **NOT_DOWNLOADED** | Exclude actinides from project core; do not treat predicted ligands as experiment |
| S18 | P1 | `10.1021/acs.est.9b01718` | Gibbs minimization comparator | **REFERENCE_ONLY** | Robust operating region not wholly novel |
| S19 | P1 | `10.1021/acs.langmuir.8b01759` | multicomponent competing equilibrium | **REFERENCE_ONLY** | Prior art for multicomponent extraction |
| S20 | P1 | `10.1021/acs.langmuir.8b03846` | HDEHP colloidal model | **REFERENCE_ONLY** | Do not claim aggregation model as novel |
| S21 | P1 | `10.1021/jacsau.4c00770` | configuration search benchmark | **NOT_DOWNLOADED** | Config ensemble prior art; compare differences not absolute energies |
| S22 | P1 | `10.6084/m9.figshare.29430059` | computed structure auxiliary | **NOT_DOWNLOADED** | DOI 10.1039/D5DD00286A; computed labels not experimental |
| S23 | P1 | `NIST-SRD46` | aqueous thermodynamics | **ACCESS_UNCONFIRMED** | Check access and license; conditional constants not standard K |
| S24 | P1 | `PHREEQC` | aqueous speciation | **NOT_DOWNLOADED** | Not complete organic extraction model |
| S25 | P2 | `PubChem` | ligand identifiers | **NOT_DOWNLOADED** | Commercial mixtures must remain formulation-level |
| S26 | P1 | `10.1039/D1RA07020G` | DGA isomer baseline | **PRIOR_SEED_ONLY** | Reused L-I column; not same-vessel pairs |
| S27 | P1 | `10.3390/min11040388` | real phosphorite feed | **PRIOR_SEED_ONLY** | Check pH stage and rounded D |
| S28 | P1 | `10.3390/min13060714` | process equilibrium validation | **REFERENCE_ONLY** | Separate process output and equilibrium labels |
| S29 | P1 | `MDPI-2673-6489-3-3-31` | phase ratio and pH series | **FIGURES_NOT_EXTRACTED** | Table 3 defines SF as E_A/E_B not D_A/D_B; DOI verify |
| S30 | P1 | `10.1016/j.jtice.2012.04.009` | Dy PC88A phosphate response | **NOT_DOWNLOADED** | Phosphate medium distinct; no pooled mechanism assumption |

## 2. 本次检索中的技术受阻

| 缺口 | 检索式 | 受阻类型 | 详情 |
|---|---|---|---|
| G2 | `monoamide lanthanide extraction separation` | SEARCH_ERROR | HTTPError: HTTP Error 429: Too Many Requests |
| G6 | `competitive solvent extraction rare earth mixture separation` | SEARCH_ERROR | HTTPError: HTTP Error 429: Too Many Requests |

## 3. 已知的环境级受阻（跨阶段）

| 资源 | 现象 | 实测证据 | 处理 |
|---|---|---|---|
| `api.crossref.org` | HTTP 429 持续限速 | 0.7–1.1 s 即拒；45 条查询 25 分钟零进度 | 改用 OpenAlex |
| Europe PMC `fullTextXML` | 单篇 8–64 s | 实测 120,691 B 耗时 56.1 s | timeout 设 90 s + 磁盘缓存 |
| LBNL SAFE (S02) | LOGIN_REQUIRED | CRST target_sources 记录 | **不绕过**，标 BLOCKED |
