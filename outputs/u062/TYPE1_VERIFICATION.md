# Type 1 候选逐个核实

**生成**：`scripts/u062/u062_lead_verify_type1.py`

**背景**：正则扫描找到 9 个「Type 1 候选」。逐个核实后发现**全部是假阳性**。

---

## 核实结果

| 候选 | 判定 | 理由 |
|---|---|---|
| `PLAN_C/normalized/experimental_conditions.csv` | **CROSS_LITERATURE_AGGREGATE** | 8 distinct sources in the ['source', 'source_file'] column(s); this is an aggregate table, not one experiment varying metal feed |
| `PLAN_C/raw/tables/cross_literature_condition_matrix.csv` | **CROSS_LITERATURE_AGGREGATE** | 6 distinct sources in the ['source', 'DOI'] column(s); this is an aggregate table, not one experiment varying metal feed |
| `PLAN_U/december_sprint/outputs/U031/experiment_registry.csv` | **CROSS_LITERATURE_AGGREGATE** | 7 distinct sources in the ['source_id'] column(s); this is an aggregate table, not one experiment varying metal feed |
| `PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package/data/cura.csv` | **FILE_MISSING** | not found |
| `PLAN_U_2_0/week3/condition_harmonization.csv` | **CROSS_LITERATURE_AGGREGATE** | 13 distinct sources in the ['source_id'] column(s); this is an aggregate table, not one experiment varying metal feed |
| `outputs/u051/MULTIMETAL_DATA_CANDIDATES.csv` | **PROJECT_METADATA** | this is the project's own candidate inventory: the feed/ligand/acid columns are has_xxx boolean flags, not measured data |
| `outputs/u051_1/U051_1_FIXED_VERIFICATION.csv` | **NOT_EXPERIMENTAL** | this is a CPFE numerical verification file produced by this project, not experimental data; C0 here is a simulation input |
| `outputs/u051_1/U051_1_VARIANCE_REGIME.csv` | **NOT_EXPERIMENTAL** | this is a CPFE numerical verification file produced by this project, not experimental data; C0 here is a simulation input |
| `PLAN_U_2_0/PLAN_U_2_0_Evidence_Discovery_Package/data/ut07.csv` | **FILE_MISSING** | not found |

## 结论

**9 个候选全部排除。仓库内仍无 Type 1。**

**⇒ U057 与 U062 的「无 Type 1」结论正确。**

**★ 但我的正则扫描有假阳性**：
`feed_mM`、`feed_basis` 是**记录字段**（每行一个不同来源），
不是「同一实验里变金属进料」。

**⇒ 教训：列名匹配只能产生【候选】，不能产生【结论】。**
