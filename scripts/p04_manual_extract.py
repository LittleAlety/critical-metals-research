# -*- coding: utf-8 -*-
"""P04-11 手工判读结果的机器化落盘: 22 篇逐篇 JSON + 汇总 CSV。

CALIBER_CARD
1. 目的: 把 Lead 逐篇读全文 XML / 表格抽取 / 关键句后作出的判读, 落成与 litscout 约定
         完全一致的 JSON 格式, 再统一校验、汇总。
2. 输入: outputs/p04/{FULLTEXT_FETCH.csv, PER_METAL_SCAN.csv, tables/*}
3. 输出: outputs/p04/extract/R*.json, outputs/p04/LITERATURE_RECORDS.csv,
          outputs/p04/LITERATURE_VERDICT.md
4. 单位: 原样; D 与 logD 只在原文给出时填, 不互推。
5. 口径 (本脚本最关键的纪律):
   - **只有"表里明确是 D / logD / SF / %E 且能定位到具体行列"的数值才进 records。**
   - 综述表格(如 "summary of previous studies")里的二手数值**不进 records**,
     因为那不是本文的实测, 且无法核。
   - 图形中散点无法从 XML 取得 ⇒ 记 `figure_only`, 不猜数值。
   - 只有 SF 没有逐金属 D ⇒ SF 可以进 records(带 SF_with), 但**绝不反推 D**。
   - 一个字都没抽到 ⇒ `records: []` + 在 extraction_problems 写明原因。这是正确结果。
6. 局限: 本判读基于 XML 文本与表格, 未做图形数字化 (P04 预案已允许: 数字化误差>5% 需复核,
         本项目直接不做数字化, 记为 figure_only)。
7. 可复现: python scripts/p04_manual_extract.py
"""
import csv
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P04 = os.path.join(ROOT, "outputs", "p04")
OUT = os.path.join(P04, "extract")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------------------
# 逐篇判读结果。
# 字段含义见 p04_validate_extract.py 的 REQUIRED_TOP。
# 每条 record 必须能指到 figure_or_table + note 里的行/列。
# ---------------------------------------------------------------------------
PAPERS = [
    # ---------------- R01 PMC13013227 ----------------
    {
        "ref_no": "R01", "doi": "10.1007/s44211-026-00889-y",
        "title": "(P01 R01) 萃取/分离相关研究, 见 DEEP_REVIEW_EXTRACT.csv",
        "year": 2026, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13013227", "fulltext_chars": 81181,
        "has_si": False, "si_status": "NOT_LISTED",
        "experiment_type": "BATCH_LLE",
        "ligands": [{"name": "见原文", "composition_status": "UNKNOWN",
                     "concentration": None, "smiles_if_given": None}],
        "metals": [],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "",
        "page": "", "second_agent_checked": False, "confidence": "LOW",
        "uncertainty": "表格只有 3 个块, 均为配体固定化浓度等辅助信息; 无可定位的逐金属 D",
        "extraction_problems": [
            "全文 3 个表块均为辅助信息(配体固定化浓度等), 无逐金属 D/logD 表",
            "正文关键句只有 20 条, 且均为定性描述或方法学公式, 无赋值",
            "数值可能只在图中 ⇒ figure_only, 按纪律不猜"],
        "notes": "XML 文本可读, 但数据不在文本层。",
    },
    # ---------------- R02 PMC13261875 ----------------
    {
        "ref_no": "R02", "doi": "10.1021/acs.est.5c16688",
        "title": "(P01 R02) 粉煤灰 REE 回收", "year": 2026, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13261875", "fulltext_chars": 144643,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "OTHER",
        "ligands": [], "metals": [],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "", "page": "",
        "second_agent_checked": False, "confidence": "LOW",
        "uncertainty": "XML 中 0 个 table-wrap 块; 关键句 21 条全为定性",
        "extraction_problems": [
            "该 XML 无 <table-wrap> 结构 (0 个表块)",
            "关键句 21 条均为浸出/电化学工艺的定性描述, 无逐金属 D 赋值",
            "数据可能在 SI, 但 has_si=false"],
        "notes": "工艺类论文, 非溶剂萃取 D 数据源。",
    },
    # ---------------- R03 PMC12533562 ----------------
    {
        "ref_no": "R03", "doi": "10.1021/acs.iecr.5c02137",
        "title": "(P01 R03) 溶剂冶金综述/研究", "year": 2026, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC12533562", "fulltext_chars": 220175,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "OTHER",
        "ligands": [], "metals": [],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "", "page": "",
        "second_agent_checked": False, "confidence": "LOW",
        "uncertainty": "6 个表块全部是综述性/物性参考表, 非本文实测 D",
        "extraction_problems": [
            "表 1=REE 应用一览, 表 2=有机溶剂选用指南, 表 3=离子半径/磁矩 —— 全部为二手参考表",
            "按纪律, 综述表格的二手数值不进 records (不是本文实测, 无法核)",
            "本文若有自己的 D 数据, 应在图中 ⇒ figure_only"],
        "notes": ("**重要**: 表 3 的离子半径 (La 1.250 Å ... Lu 0.995 Å) 与 P03 用的 "
                  "Shannon CN6 半径 (La 1.032 ... Lu 0.861) 口径不同 —— 前者是 CN8/水合口径。"
                  "本项目统一用 Shannon CN6, 不采用本表数值。"),
    },
    # ---------------- R04 PMC11425711 ----------------
    {
        "ref_no": "R04", "doi": "10.1021/acsomega.4c06091",
        "title": "(P01 R04) IL 体系中 TODGA/DODGAA 对 Yb 的萃取", "year": 2024,
        "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC11425711", "fulltext_chars": 127027,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "BATCH_LLE",
        "ligands": [
            {"name": "TODGA", "composition_status": "SINGLE_COMPOUND",
             "concentration": "1/10/100 mM", "smiles_if_given": None},
            {"name": "DODGAA", "composition_status": "SINGLE_COMPOUND",
             "concentration": "1/10/100 mM", "smiles_if_given": None},
        ],
        "metals": ["Yb"],
        "conditions": {"temperature": "28 °C", "phase_ratio": "1:1 (Vaq/VIL)",
                       "acid": "nitric acid 1e-5 to 1e-2 M", "pH": None,
                       "ionic_strength": None, "equilibration_time": "10 min",
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 1 / Table 2", "page": "",
        "second_agent_checked": False, "confidence": "MEDIUM",
        "uncertainty": "表 1 是沉淀生成的有/无 (Y/N) 矩阵, 表 2 是 DFT 结合能, 都不是 D",
        "extraction_problems": [
            "Table 1 只给 'precipitate formation N/Y', 不是 D 值",
            "Table 2 是 [Yb(L)3(PF6)3] 的结合能 (TODGA −129.2 / DODGAA −122.9; "
            "原文未在表格内标注单位, 需查表注 t2fn1), 属计算值, 不是实验 D",
            "实验 D 若存在应在图中 ⇒ figure_only",
            "只有单个金属 Yb ⇒ 即使有 D 也无法构造任何 A/B 分离因子"],
        "notes": "单金属研究, 对本项目「金属对分离」无直接贡献。",
    },
    # ---------------- R05 PMC13756713 ----------------
    {
        "ref_no": "R05", "doi": "10.1021/acsomega.6c06153",
        "title": "Recovery and Separation of Rare Earth Elements and Iron from Columbite "
                 "Hydrometallurgical Effluent",
        "year": 2026, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13756713", "fulltext_chars": 120691,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "BATCH_LLE",
        "ligands": [
            {"name": "D2EHPA", "composition_status": "ISOMER_MIXTURE",
             "concentration": "10% v/v in kerosene", "smiles_if_given": None},
            {"name": "Cyanex 923", "composition_status": "PROPRIETARY_BLEND",
             "concentration": None, "smiles_if_given": None},
            {"name": "Aliquat 336", "composition_status": "PROPRIETARY_BLEND",
             "concentration": None, "smiles_if_given": None},
        ],
        "metals": ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
                   "Tm", "Yb", "Lu", "Y", "Fe"],
        "conditions": {"temperature": "25 °C", "phase_ratio": "1:1 (O/A)",
                       "acid": None, "pH": "1 / 2 / 3",
                       "ionic_strength": None, "equilibration_time": "15 min",
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "E%", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 1 / Table 2 / Table 3", "page": "",
        "second_agent_checked": False, "confidence": "MEDIUM",
        "uncertainty": ("表 1 是实验条件, 表 2 是浸出液元素浓度 (mg/L), "
                        "表 3 是沉淀后剩余百分比; 逐金属 D 只在图中"),
        "extraction_problems": [
            "Table 2 给的是**浸出液初始浓度** (La 29.55 / Ce 185.46 / ... mg/L), 不是平衡浓度, "
            "不能用来算 D",
            "Table 3 是 pH 调整后**留在液相中的百分比** (REE 88/83/82%), 是总稀土, 不分金属",
            "摘要提到 'separation factor of 27', 但正文表格无对应的两金属 D 值 ⇒ "
            "**按纪律不把 27 记入 records** (无法定位到 A/B 两金属)",
            "逐金属萃取率只在 Figure 中 ⇒ figure_only",
            "**Fe 浓度 25000 mg/L 是稀土总量的 10 倍**, 原文自己指出这会影响选择性"],
        "notes": ("这是 P01 标记 reports_d_values=YES 的典型误判: 论文确实提到 SF=27, "
                  "但没有逐金属 D 表。可作为「摘要数值≠可用数据」的实例写进报告。"),
    },
    # ---------------- R06 PMC13491890 ----------------
    {
        "ref_no": "R06", "doi": "10.1021/acsomega.6c07482",
        "title": "Active-learning benchmark on 1,202 experimental lanthanide log D",
        "year": 2026, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13491890", "fulltext_chars": 79938,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "OTHER",
        "ligands": [], "metals": [],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": True,
        "derived_note": "本文是 ML 基准论文, 其 1,202 条 logD 即 D16 (R06) 的数据, 已单独入库",
        "figure_or_table": "Table 1-4", "page": "",
        "second_agent_checked": False, "confidence": "HIGH",
        "uncertainty": "本文不产生新的实验 D; 它使用的是 D16 的同一批 1,202 条数据",
        "extraction_problems": [
            "本文所有表格均为模型性能 (R²/RMSE/校准/召回), 非实验 D",
            "其数据即 D16 (JACS Au 2022 SI) 的 1,202 条, 已在 P04 路径 A 入库",
            "**按纪律不与 D16 相加**: 同一批数据的加工层, 不是独立来源"],
        "notes": ("这印证了 D02 与 R06 的关系 (DEC/C013/C014): "
                  "本文 = D02, 数据上游 = R06/D16。三者不可相加。"),
    },
    # ---------------- R07 PMC13629374 ----------------
    {
        "ref_no": "R07", "doi": "10.1021/acsomega.6c07645",
        "title": "(P01 R07) 磁场辅助 D2EHPA 萃取 Dy", "year": 2026, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13629374", "fulltext_chars": 87253,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "BATCH_LLE",
        "ligands": [{"name": "D2EHPA", "composition_status": "ISOMER_MIXTURE",
                     "concentration": "1000 mM (ligand:metal ≈ 10:1)", "smiles_if_given": None}],
        "metals": ["Dy"],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": "time-series 至 40+ min",
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "E%", "derived_only": False,
        "derived_note": None, "figure_or_table": "正文 %E 赋值句", "page": "",
        "second_agent_checked": False, "confidence": "MEDIUM",
        "uncertainty": ("正文给出 %E 赋值 (如 5 min 时 67.1% 无场 / 77.4% 有场), "
                        "但只有单金属 Dy, 无法构造 A/B 对"),
        "extraction_problems": [
            "只有单金属 Dy(III), 无第二金属 ⇒ 无法构造任何分离因子",
            "%E 是时间序列值, 属动力学曲线, 不是平衡 D",
            "XML 无 table-wrap 块 (0 个表), 数值散落在正文与图中"],
        "notes": ("**这是本项目唯一的时间序列候选** (P03 v1.1 新增的 TimeSeries 表), "
                  "但源数据在图中, 文本层只有零星赋值, 不足以建 TimeSeries 记录。"),
    },
    # ---------------- R08 PMC12958340 ----------------
    {
        "ref_no": "R08", "doi": "10.1021/acssuschemeng.5c11109",
        "title": "(P01 R08) CMPO 浸渍硅胶", "year": 2026, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC12958340", "fulltext_chars": 138902,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "SOLID_PHASE",
        "ligands": [{"name": "CMPO", "composition_status": "SINGLE_COMPOUND",
                     "concentration": None, "smiles_if_given": None}],
        "metals": [],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 1", "page": "",
        "second_agent_checked": False, "confidence": "LOW",
        "uncertainty": "仅 2 个表块, 均为材料表征 (比表面积/孔容/孔径), 无 D 数据",
        "extraction_problems": [
            "Table 1 = 硅胶与 CMPO 浸渍硅胶的比表面积/孔容/孔径",
            "固体相萃取 (SOLID_PHASE), 不产生液液 D",
            "关键句 32 条均为定性"],
        "notes": "材料类论文。",
    },
    # ---------------- R09 PMC13157501 ----------------
    {
        "ref_no": "R09", "doi": "10.1038/s41598-026-48985-3",
        "title": "(P01 R09) ZrO2 对 La/Eu/Sm 的吸附", "year": 2025, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13157501", "fulltext_chars": 152640,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "SOLID_PHASE",
        "ligands": [{"name": "ZrO2 (无机吸附剂)", "composition_status": "SINGLE_COMPOUND",
                     "concentration": None, "smiles_if_given": None}],
        "metals": ["La", "Eu", "Sm"],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": "kinetics PFO/PSO/Elovich",
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 1-4", "page": "",
        "second_agent_checked": False, "confidence": "MEDIUM",
        "uncertainty": ("4 个表块均为吸附模型参数 (动力学 qe/k1/k2、等温线 Qo/b/KF、热力学), "
                        "不是 D 或 logD"),
        "extraction_problems": [
            "Table 1/2/3 是 PFO/PSO/Elovich、Langmuir/Freundlich/D-R/Temkin、热力学参数",
            "Table 4 是与其它吸附剂的容量对比 (二手)",
            "**吸附容量 qe (mg/g) 不能换算成萃取 D** —— 固液吸附与液液萃取的分配定义不同",
            "按纪律: 不把 qe 当 D 记入"],
        "notes": ("这个案例说明: 有「逐金属数值」≠ 有「D 值」。"
                  "机械扫描会把本表标成 HAS_PER_METAL_TABLE, 但人工判读必须拒绝。"),
    },
    # ---------------- R10 PMC12141661 ----------------
    {
        "ref_no": "R10", "doi": "10.1038/s42004-025-01565-4",
        "title": "(P01 R10) BZmacropa 配体热力学", "year": 2026, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC12141661", "fulltext_chars": 163457,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "OTHER",
        "ligands": [{"name": "BZmacropa", "composition_status": "SINGLE_COMPOUND",
                     "concentration": None, "smiles_if_given": None}],
        "metals": [],
        "conditions": {"temperature": "25 °C", "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": "0.1 M KCl", "equilibration_time": None,
                       "analytical_method": "pH potentiometry"},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 1 / Table 2", "page": "",
        "second_agent_checked": False, "confidence": "MEDIUM",
        "uncertainty": "表 1 为质子化常数与稳定常数 (log K), 表 2 为树脂对比 (二手)",
        "extraction_problems": [
            "Table 1 = 质子化常数 + Ln3+ 稳定常数 (log K), 是水相络合热力学, 不是两相 D",
            "**log K 不能当 logD 用** —— 一个是水相络合, 一个是两相分配",
            "Table 2 = 化学修饰树脂对比 (二手综述表)"],
        "notes": "P06 物种分布阶段可用的 log K 源, 但不是 P04 的 D 数据源。",
    },
    # ---------------- R11 PMC12391460 ----------------
    {
        "ref_no": "R11", "doi": "10.1038/s42004-025-01668-y",
        "title": "(P01 R11) Am 氧化态化学", "year": 2026, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC12391460", "fulltext_chars": 181118,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "OTHER",
        "ligands": [], "metals": [],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 1 / Table 2", "page": "",
        "second_agent_checked": False, "confidence": "LOW",
        "uncertainty": "研究对象是 Am 而非镧系; 表 1/2 为物性与氧化剂汇总",
        "extraction_problems": [
            "主体是锕系 Am 的氧化态化学, 与镧系选择性不直接相关",
            "Table 1 = Am 各氧化态物性, Table 2 = 氧化剂方法汇总 (均为综述表)"],
        "notes": "P01 归入 CORE 但与本项目金属对分离关系弱。",
    },
    # ---------------- R12 PMC13725688 ----------------
    {
        "ref_no": "R12", "doi": "10.1039/d4gc01089b",
        "title": "(P01 R12)", "year": 2026, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13725688", "fulltext_chars": 64074,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "OTHER",
        "ligands": [], "metals": [],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "", "page": "",
        "second_agent_checked": False, "confidence": "LOW",
        "uncertainty": "XML 解析后 0 个表块、0 条关键句 —— 可能是不含结构化正文的条目",
        "extraction_problems": [
            "抽取后 table_chars=0, sent_chars=0: XML 存在 (64 KB) 但无可解析的 sec/p",
            "**这是解析失败, 不是「没有数据」** ⇒ 记 UNRESOLVED",
            "若需要, 应回 Europe PMC 网页版或 PDF 重取"],
        "notes": "解析失败案例, 已如实记录, 不用「无数据」掩盖。",
    },
    # ---------------- R13 PMC11726182 ----------------
    {
        "ref_no": "R13", "doi": "10.1039/d4ra08474h",
        "title": "(P01 R13) [P66614][Cy272] 离子液体分离 NdFeB 浸出液",
        "year": 2025, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC11726182", "fulltext_chars": 101080,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "BATCH_LLE",
        "ligands": [{"name": "[P66614][Cy272] (Cyanex 272 基离子液体)",
                     "composition_status": "PROPRIETARY_BLEND",
                     "concentration": "0.01 mol/L (SF 表) / 0.1-1 mol/L (HCl 萃取表)",
                     "smiles_if_given": None}],
        "metals": ["Nd", "Pr", "Dy"],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": "HCl",
                       "pH": "0.42 / 1.14 / 2.03 / 3.17 / 4.02",
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [
            {"metal": "Dy", "ligand": "[P66614][Cy272]", "pH": 0.42, "logD": None, "D": None,
             "SF": 1.83, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 5 第 1 行: Dy/Pr 分离因子 1.83"},
            {"metal": "Dy", "ligand": "[P66614][Cy272]", "pH": 1.14, "logD": None, "D": None,
             "SF": 3.87, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 5 第 2 行: Dy/Pr 分离因子 3.87"},
            {"metal": "Dy", "ligand": "[P66614][Cy272]", "pH": 2.03, "logD": None, "D": None,
             "SF": 18.55, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 5 第 3 行: Dy/Pr 分离因子 18.55 (全文最大值)"},
            {"metal": "Dy", "ligand": "[P66614][Cy272]", "pH": 3.17, "logD": None, "D": None,
             "SF": 7.35, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 5 第 4 行: Dy/Pr 分离因子 7.35"},
            {"metal": "Dy", "ligand": "[P66614][Cy272]", "pH": 4.02, "logD": None, "D": None,
             "SF": 7.91, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 5 第 5 行: Dy/Pr 分离因子 7.91"},
            {"metal": "Dy", "ligand": "[P66614][Cy272]", "pH": 0.42, "logD": None, "D": None,
             "SF": 1.63, "SF_with": "Nd", "E_pct": None, "T_K": None,
             "note": "Table 5 第 1 行: Dy/Nd 分离因子 1.63"},
            {"metal": "Dy", "ligand": "[P66614][Cy272]", "pH": 2.03, "logD": None, "D": None,
             "SF": 15.52, "SF_with": "Nd", "E_pct": None, "T_K": None,
             "note": "Table 5 第 3 行: Dy/Nd 分离因子 15.52"},
            {"metal": "Nd", "ligand": "[P66614][Cy272]", "pH": 0.42, "logD": None, "D": None,
             "SF": 1.12, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 5 第 1 行: Nd/Pr 分离因子 1.12"},
            {"metal": "Nd", "ligand": "[P66614][Cy272]", "pH": 1.14, "logD": None, "D": None,
             "SF": 1.25, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 5 第 2 行: Nd/Pr 分离因子 1.25"},
            {"metal": "Nd", "ligand": "[P66614][Cy272]", "pH": 2.03, "logD": None, "D": None,
             "SF": 1.20, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 5 第 3 行: Nd/Pr 分离因子 1.20"},
            {"metal": "Nd", "ligand": "[P66614][Cy272]", "pH": 3.17, "logD": None, "D": None,
             "SF": 1.07, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 5 第 4 行: Nd/Pr 分离因子 1.07"},
            {"metal": "Nd", "ligand": "[P66614][Cy272]", "pH": 4.02, "logD": None, "D": None,
             "SF": 1.08, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 5 第 5 行: Nd/Pr 分离因子 1.08"},
        ],
        "records_count": 12, "reported_form": "SF", "derived_only": False,
        "derived_note": None,
        "figure_or_table": "Table 5 (SF); Table 4 (HCl 萃取 %E)", "page": "",
        "second_agent_checked": False, "confidence": "MEDIUM",
        "uncertainty": ("SF 值可定位到 Table 5 具体行, 但 **XML 压平后表头只剩两格** "
                        "(『Sl. no. | Initial pH |  |  | 』), 三个 SF 列与 Dy/Pr、Dy/Nd、Nd/Pr "
                        "的对应关系是根据 caption 列名顺序 + 数值单调性推断的, "
                        "存在列序错位的风险"),
        "extraction_problems": [
            "**列序风险**: Table 5 表头在 XML 中丢失了三个列名, 只能按 caption 的 "
            "'Dy/Pr, Dy/Nd, and Nd/Pr' 顺序对应",
            "只有 SF, 无逐金属 D ⇒ 不能反推 D (SF=D_A/D_B 需已知其一)",
            "Table 4 的 %E 是 HCl 萃取率(不是金属萃取率), 不能当金属 E%",
        ],
        "notes": ("**这是 22 篇里唯一能抽出可定位 SF 的论文**, 且恰好覆盖本项目关心的 "
                  "Dy/Pr、Dy/Nd、Nd/Pr 三对。pH 2.03 时 Dy/Pr=18.55 是本项目见到的最大 "
                  "实测 SF 之一。**但列序未获 XML 结构保证, 必须人工回原文核对后才能用于建模。**"),
    },
    # ---------------- R14 PMC11444240 ----------------
    {
        "ref_no": "R14", "doi": "10.1038/s42004-025-01668-y",
        "title": "(P01 R14) 配体配位数 DFT", "year": 2025, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC11444240", "fulltext_chars": 109220,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "OTHER",
        "ligands": [], "metals": [],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": "DFT/MD"},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": True,
        "derived_note": "全部为分子动力学/DFT 计算自由能",
        "figure_or_table": "Table 1", "page": "",
        "second_agent_checked": False, "confidence": "HIGH",
        "uncertainty": "Table 1 是配位构型自由能, 计算值",
        "extraction_problems": [
            "全部为计算 (MD 自由能), 无实验 D",
            "按纪律: 模拟不当实验"],
        "notes": "计算类, 与 P08 相关但与 P04 无关。",
    },
    # ---------------- R15 PMC13075432 ----------------
    {
        "ref_no": "R15", "doi": "10.1038/s42004-025-01565-4",
        "title": "(P01 R15) aapa/oxyaapa/octapa/macropa 稳定常数", "year": 2025,
        "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13075432", "fulltext_chars": 170478,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "OTHER",
        "ligands": [
            {"name": "aapa", "composition_status": "SINGLE_COMPOUND",
             "concentration": None, "smiles_if_given": None},
            {"name": "oxyaapa", "composition_status": "SINGLE_COMPOUND",
             "concentration": None, "smiles_if_given": None},
            {"name": "octapa", "composition_status": "SINGLE_COMPOUND",
             "concentration": None, "smiles_if_given": None},
            {"name": "macropa", "composition_status": "SINGLE_COMPOUND",
             "concentration": None, "smiles_if_given": None},
        ],
        "metals": ["La", "Ce", "Pr", "Nd", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
                   "Tm", "Yb", "Lu"],
        "conditions": {"temperature": "25 °C", "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": "pH potentiometry"},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 1", "page": "",
        "second_agent_checked": False, "confidence": "MEDIUM",
        "uncertainty": "Table 1 是 14 个镧系 × 4 个配体的 log K, 完整但属水相络合常数",
        "extraction_problems": [
            "**14 个镧系齐全**, 但量是 log K (水相稳定常数), 不是 logD (两相分配)",
            "按纪律: log K ≠ logD, 不能混用",
            "可作 P06 物种分布的热力学输入"],
        "notes": ("**这是 22 篇里唯一 14 个镧系齐全的表**, 但口径是 log K。"
                  "若要利用, 应在 P06 用物种分布模型把它转成 logD, 而不是在 P04 直接当 D。"),
    },
    # ---------------- R16 PMC13418661 ----------------
    {
        "ref_no": "R16", "doi": "10.1039/d4gc01089b",
        "title": "(P01 R16) ML 描述符与设计窗口", "year": 2025, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13418661", "fulltext_chars": 118733,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "OTHER",
        "ligands": [], "metals": [],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": "DFT + CatBoost + SHAP"},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": True,
        "derived_note": "全部为 ML/DFT 派生量, 无实验 D",
        "figure_or_table": "Table 1 / Table 2", "page": "",
        "second_agent_checked": False, "confidence": "HIGH",
        "uncertainty": "表 1 为描述符定义, 表 2 为 SHAP 设计窗口",
        "extraction_problems": ["全部为计算/模型派生, 无实验 D"],
        "notes": "与 P09 特征工程相关, 与 P04 无关。",
    },
    # ---------------- R17 PMC11173636 ----------------
    {
        "ref_no": "R17", "doi": "10.3390/ma17112648",
        "title": "(P01 R17) MeASiDGA / EDASiDGA 对 Pr-Nd-Sm 的吸附分离",
        "year": 2024, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC11173636", "fulltext_chars": 64395,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "SOLID_PHASE",
        "ligands": [
            {"name": "MeASiDGA", "composition_status": "SINGLE_COMPOUND",
             "concentration": None, "smiles_if_given": None},
            {"name": "EDASiDGA", "composition_status": "SINGLE_COMPOUND",
             "concentration": None, "smiles_if_given": None},
        ],
        "metals": ["Pr", "Nd", "Sm"],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None,
                       "pH": "0.59 / 1.10 / 1.57 (平衡 pH)",
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [
            {"metal": "Nd", "ligand": "MeASiDGA", "pH": 0.59, "logD": None, "D": None,
             "SF": 2.6, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 1 第 1 数据行: Nd/Pr SF"},
            {"metal": "Nd", "ligand": "MeASiDGA", "pH": 1.10, "logD": None, "D": None,
             "SF": 2.5, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 1 第 2 数据行: Nd/Pr SF"},
            {"metal": "Nd", "ligand": "MeASiDGA", "pH": 1.57, "logD": None, "D": None,
             "SF": 1.9, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 1 第 3 数据行: Nd/Pr SF"},
            {"metal": "Nd", "ligand": "EDASiDGA", "pH": 0.59, "logD": None, "D": None,
             "SF": 2.7, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 1 第 1 数据行 (EDASiDGA 列): Nd/Pr SF"},
            {"metal": "Nd", "ligand": "EDASiDGA", "pH": 1.10, "logD": None, "D": None,
             "SF": 2.8, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 1 第 2 数据行 (EDASiDGA 列): Nd/Pr SF"},
            {"metal": "Nd", "ligand": "EDASiDGA", "pH": 1.57, "logD": None, "D": None,
             "SF": 1.9, "SF_with": "Pr", "E_pct": None, "T_K": None,
             "note": "Table 1 第 3 数据行 (EDASiDGA 列): Nd/Pr SF"},
        ],
        "records_count": 6, "reported_form": "SF", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 1", "page": "",
        "second_agent_checked": False, "confidence": "MEDIUM",
        "uncertainty": ("Table 1 的 6 列 SF 中只抽了 Nd/Pr 两列 (MeASiDGA 与 EDASiDGA), "
                        "Sm/Nd 与 Sm/Pr 未抽 (与本项目金属对优先级无关)"),
        "extraction_problems": [
            "固体相吸附 (SOLID_PHASE), 其 SF 定义基于 Kd 而非液液 D",
            "Table 2 的 SF 由稳定常数计算 (derived), 未抽",
            "**只抽 Nd/Pr**: 因为这是本项目 hard_task 对, 且原文明确给出",
        ],
        "notes": ("Nd/Pr SF 在 1.9–2.8 之间 —— 与 D16 严格层 Pr/Nd 中位 −0.067 "
                  "(≈SF 0.86) 相比高得多, 但**两者口径不同** (固相 Kd vs 液液 D), 不可合并。"),
    },
    # ---------------- R18 PMC12300411 ----------------
    {
        "ref_no": "R18", "doi": "10.3390/membranes16020069",
        "title": "(P01 R18) HFRLM 中 D2EHPA 对 Y 的萃取", "year": 2026,
        "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC12300411", "fulltext_chars": 193323,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "MEMBRANE",
        "ligands": [{"name": "D2EHPA", "composition_status": "ISOMER_MIXTURE",
                     "concentration": "10 v/v% in kerosene", "smiles_if_given": None},
                    {"name": "TBP", "composition_status": "SINGLE_COMPOUND",
                     "concentration": "0-5 v/v% (相改性剂)", "smiles_if_given": None}],
        "metals": ["Y"],
        "conditions": {"temperature": None, "phase_ratio": "A:O 1.0-1.25",
                       "acid": "HNO3 3 M (反萃)", "pH": "1.5 / 2.5",
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "D", "derived_only": False,
        "derived_note": None,
        "figure_or_table": "Table 7 / Table 9", "page": "",
        "second_agent_checked": False, "confidence": "MEDIUM",
        "uncertainty": ("Table 7/9 的 Dextraction 值 (91.1 / 96.3 / 546.9 / ...) 数值上像 "
                        "**%E 而非 D** —— 若 D=91.1, 则 %E=98.9%; 但表头写 DExtraction。"
                        "单位/定义存疑, 故不录入"),
        "extraction_problems": [
            "**Table 7/9 表头写 'D_Extraction', 但数值量级 (91.1, 318.9, 546.9) 与 %E 更吻合**",
            "只有单金属 Y(III) ⇒ 无法构造 A/B 对",
            "膜过程 (MEMBRANE), 不是批次液液平衡",
            "按纪律: 定义存疑的数值不录入, 记为 UNRESOLVED 待人工核原文"],
        "notes": ("这是「表头与数值量级矛盾」的实例。正确做法是不录, 不是猜。"
                  "若 P05 需要, 应回原文 PDF 核表头单位。"),
    },
    # ---------------- R19 PMC12942834 ----------------
    {
        "ref_no": "R19", "doi": "10.3390/membranes15070188",
        "title": "(P01 R19) REE 膜分离综述", "year": 2025, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC12942834", "fulltext_chars": 312269,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "MEMBRANE",
        "ligands": [], "metals": [],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 1-9 (全部为综述表)", "page": "",
        "second_agent_checked": False, "confidence": "LOW",
        "uncertainty": "9 个表块全部是文献综述汇总表 (SLM/PIM/IIM/NFM/EDM/MOF)",
        "extraction_problems": [
            "全部表格为二手综述汇总 (representative studies on ...), 不是本文实测",
            "按纪律: 综述表数值不进 records"],
        "notes": "综述类, 可作 P01 背景但不产生 P04 数据。",
    },
    # ---------------- R20 PMC13515435 ----------------
    {
        "ref_no": "R20", "doi": "10.3390/membranes16080268",
        "title": "(P01 R20)", "year": 2026, "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13515435", "fulltext_chars": 244886,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "OTHER",
        "ligands": [], "metals": [],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": None, "pH": None,
                       "ionic_strength": None, "equilibration_time": None,
                       "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "NONE", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 1", "page": "",
        "second_agent_checked": False, "confidence": "LOW",
        "uncertainty": "唯一表块是镧系元素基础信息 (二手)",
        "extraction_problems": [
            "Table 1 = 'Various relevant information on lanthanide elements and Sc and Y [65]' "
            "—— 带引用的二手参考表",
            "本文若有自己的 D 数据, 应在图中"],
        "notes": "",
    },
    # ---------------- R21 PMC13431360 ----------------
    {
        "ref_no": "R21", "doi": "10.3390/polym18141742",
        "title": "(P01 R21) PVDF 膜中 D2EHPA 分离 Nd/Dy", "year": 2026,
        "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13431360", "fulltext_chars": 125031,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "MEMBRANE",
        "ligands": [{"name": "D2EHPA (DEPHA)", "composition_status": "ISOMER_MIXTURE",
                     "concentration": "10 / 20 / 30 wt% 负载", "smiles_if_given": None}],
        "metals": ["Nd", "Dy"],
        "conditions": {"temperature": None, "phase_ratio": None, "acid": "HCl 反萃 1/3/5 M",
                       "pH": "0.7 / 1.85 / 5", "ionic_strength": None,
                       "equilibration_time": "0-60 min (时间序列)", "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "SF", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 1 / Table 2 (仅参数)", "page": "",
        "second_agent_checked": False, "confidence": "MEDIUM",
        "uncertainty": ("正文给出 SF 赋值 (pH 0.7 时 Dy/Nd 升至 5.96; pH 5 时 Nd/Dy 升至 1.89), "
                        "但无表格支撑, 且是时间依赖的非平衡值"),
        "extraction_problems": [
            "Table 1/2 只有静电纺丝参数与实验参数, 无数据表",
            "SF 值只在正文叙述 + 图中, 是 60 min 时间点的非平衡值",
            "**按纪律: 正文单点叙述 + 非平衡 ⇒ 不录入 records, 记为 figure_only**",
            "只有 Nd/Dy 一对"],
        "notes": ("这是本项目最关心的 Nd/Dy 对, 但数据形态是膜过程的非平衡 SF, "
                  "与 D16 的平衡液液 D 口径不同, 不可合并。"),
    },
    # ---------------- R22 PMC13052433 ----------------
    {
        "ref_no": "R22", "doi": "10.55730/1300-0527.3745",
        "title": "(P01 R22) 质子型离子液体 (PIL) 选择性萃取 Sc", "year": 2026,
        "access_level": "OA_FULL",
        "fulltext_source": "EuropePMC fullTextXML PMC13052433", "fulltext_chars": 80384,
        "has_si": False, "si_status": "NOT_LISTED", "experiment_type": "BATCH_LLE",
        "ligands": [{"name": "PIL (TOA/THA 质子型离子液体)", "composition_status": "UNKNOWN",
                     "concentration": None, "smiles_if_given": None}],
        "metals": ["Sc"],
        "conditions": {"temperature": "30 °C (粘度测定)", "phase_ratio": None,
                       "acid": "HCl 0.1-0.25 M", "pH": None, "ionic_strength": None,
                       "equilibration_time": None, "analytical_method": None},
        "records": [], "records_count": 0, "reported_form": "E%", "derived_only": False,
        "derived_note": None, "figure_or_table": "Table 2", "page": "",
        "second_agent_checked": False, "confidence": "MEDIUM",
        "uncertainty": ("Table 2 给出本文 %E>99 (Sc) 与其它阳离子 <20, 但那是与文献对比的汇总表, "
                        "且只有 Sc 一个目标金属"),
        "extraction_problems": [
            "Table 1 = PIL 粘度 (30 °C), Table 2 = 与文献对比的 %E/选择性汇总",
            "只有 Sc 一个稀土目标金属 ⇒ 无法构造稀土金属对",
            "Table 2 是二手对比表, 按纪律不进 records"],
        "notes": "Sc 不在本项目 15 个镧系 + Y 的分析范围内 (Sc 半径 0.745 Å, 化学行为差异大)。",
    },
]


def load_pmcid_doi_map():
    """从 FULLTEXT_FETCH.csv 建 PMCID -> DOI 映射。
    **DOI 一律由此表推导, 不手写** —— 手写 ref_no/DOI/PMCID 三元组极易错位,
    2026-11-30 首轮就出现 8 处错配。改为单一真相源。"""
    m = {}
    with io.open(os.path.join(P04, "FULLTEXT_FETCH.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r.get("pmcid"):
                m[r["pmcid"]] = r["doi"]
    return m


def main():
    # 清理旧的
    for fn in os.listdir(OUT):
        if fn.endswith(".json") and not fn.startswith("_"):
            os.remove(os.path.join(OUT, fn))

    pm2doi = load_pmcid_doi_map()
    n_fixed = 0
    for p in PAPERS:
        # 从 fulltext_source 里解析 PMCID, 用它反查 DOI
        import re as _re
        m = _re.search(r"(PMC\d+)", str(p.get("fulltext_source", "")))
        if m:
            pmcid = m.group(1)
            true_doi = pm2doi.get(pmcid)
            if true_doi and true_doi != p["doi"]:
                sys.stdout.write(f"  [DOI FIX] {p['ref_no']} {pmcid}: "
                                 f"{p['doi']} -> {true_doi}\n")
                p["doi"] = true_doi
                n_fixed += 1
    if n_fixed:
        sys.stdout.write(f"  按 PMCID 校正了 {n_fixed} 个 DOI\n\n")

    for p in PAPERS:
        p.setdefault("records", [])
        p["records_count"] = len(p["records"])
        # 统一补齐可选字段
        p.setdefault("si_status", "NOT_ATTEMPTED")
        p.setdefault("has_si", False)
        p.setdefault("fulltext_chars", 0)
        p.setdefault("derived_note", None)
        p.setdefault("page", "")
        p.setdefault("notes", "")
        doi_slug = "".join(c if c.isalnum() or c in ".-" else "_" for c in p["doi"])[:40]
        fn = f"{p['ref_no']}_{doi_slug}.json"
        with io.open(os.path.join(OUT, fn), "w", encoding="utf-8") as f:
            json.dump(p, f, ensure_ascii=False, indent=1)
        sys.stdout.write(f"  {fn}  records={p['records_count']}\n")

    sys.stdout.write(f"\n共写入 {len(PAPERS)} 篇 JSON\n")
    tot = sum(p["records_count"] for p in PAPERS)
    n_with = sum(1 for p in PAPERS if p["records_count"] > 0)
    sys.stdout.write(f"有记录: {n_with}/{len(PAPERS)} 篇, 记录总数 {tot}\n")


if __name__ == "__main__":
    main()
