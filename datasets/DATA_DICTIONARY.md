# 数据字典与配对协议

建议关系式表格（CSV/Parquet 均可）。字段不是已经存在的实测数据。

| 表 | 主键及关键字段 |
|---|---|
| sources | source_id, original_doi, dataset_id, citation, table_figure_page, license, retrieved_at, sha256 |
| ligands | ligand_id, original_name, canonical_smiles, inchikey, charge, protonation_form, isomer, commercial_mixture, structure_source, verification_status |
| metals | metal_id, element, oxidation_state, spin_if_known, ionic_radius, radius_coordination_number, radius_source |
| systems | system_id, aqueous_acid, initial_ph, equilibrium_ph, ionic_strength, metal_feed_composition, temperature_K, phase_ratio_org_aq, diluent, modifier, contact_time, equilibrium_evidence |
| components | system_id, component_id, role, concentration_value, concentration_unit, free_or_total |
| measurements | measurement_id, system_id, metal_id, property, value_original, unit_original, value_normalized, unit_normalized, uncertainty, uncertainty_type, replicate_id, censoring, lower_bound, upper_bound, method, source_id, extraction_method, status |
| pairs | pair_id, target_metal, competitor_metal, target_measurement_id, competitor_measurement_id, signed_log_alpha, match_type, matching_rule_version, uncertainty, source_group |
| properties | entity_id, property, value, unit, condition, evidence_type, source_id, method_version, applicability_domain |

## 标签与单位
- SX-logD 与 octanol-water logD 使用不同字段名。保存底数；常用对数转换写公式。D 必须大于零才可计算 logD，低于检出限记删失。
- E 使用百分比，换算需明确相体积比及物料守恒；相体积比无量纲，方向固定 org/aq。
- pH 区分初始/平衡；酸浓度不替代 pH；温度使用 K，原始 °C 保留。
- 稳定常数需记录具体反应、化学计量、活度/浓度定义、温度、离子强度。
- EXPT、CALC、PRED、DERIVED 分列，DERIVED 需能追溯原记录。

## 配对准入
STRICT_MIXTURE：同一混合金属实验、同条件和分析定义。STRICT_SINGLE_PROXY：独立单金属实验但明确条件一致，不能宣称真实竞争。APPROX：预定义容差匹配并做敏感性分析，仅探索。INVALID：条件、物种或来源不足。目标方向固定，不把所有分离因子取绝对值。

## 缺失及重复
禁止默认填 pH、浓度、温度、相体积比。技术重复保留但不当作独立来源；跨库复制用同一 original_measurement_id。若无法确认是否重复，用疑似组标记并做保守分析。
