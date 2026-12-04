# 06 — 数据字典与CSV规范

## 数据类型
`observed`原文直接报告实验测量；`digitized`图像数字化；`derived`由公式计算；`simulated`数值模拟。不得混淆。

## 必须表
### source_registry.csv
`source_id,doi,title,year,journal,source_url,fulltext_status,source_hash,notes`

### experiment_registry.csv
`experiment_id,source_id,system_id,ligand,diluent,modifier,temperature_K,acid_initial_M,acid_type,phase_ratio_org_aq,metal_feed_basis,method,replicate_count,independence_group,notes`

### absolute_d.csv
`record_id,source_id,experiment_id,metal,ligand_M,diluent,temperature_K,phase_ratio_org_aq,D_value,D_type,uncertainty_type,uncertainty_value,lower,upper,data_status,figure_table,page,extractor,reviewer,raw_file_sha256,notes`

### separation_factor.csv
`record_id,source_id,experiment_id,metal_numerator,metal_denominator,ligand_M,diluent,temperature_K,SF_value,uncertainty_type,uncertainty_value,lower,upper,data_status,figure_table,page,shared_D_group,extractor,reviewer,notes`

### aqueous_implied.csv
`record_id,source_id,experiment_id,metal,ligand_M,diluent,feed_M_aq,phase_ratio_org_aq,D_value,Caq_implied_M,Caq_implied_ppb,derivation_formula,input_record_ids,uncertainty_lower,uncertainty_upper,measurement_status,notes`

### digitization_replicates.csv
`point_id,extractor,source_image_sha256,page,figure,curve_label,x_pixel,y_pixel,x_value,y_value,axis_calibration_id,read_uncertainty,software,version,timestamp,notes`

### measurement_method.csv
`experiment_id,instrument,method_matrix,reported_range_text,calibration_range,LOD_value,LOQ_value,LOD_basis,LOQ_basis,dilution_factor,blank_method,spike_recovery,standard_addition,matrix_match,source_page,notes`

### model_runs.csv
`run_id,model_id,git_commit,input_manifest_sha256,config_sha256,seed,train_source_ids,test_source_ids,parameters_json,converged,objective,metrics_path,log_path,created_at,notes`

## 数据等级
A：原始测量、分析范围/校准和误差足够明确。  
B：原始测量和误差可追溯，但LOD/LOQ或部分方法细节不完整。  
C：图读或由D/SF推导，探索性使用。  
D：明确删失、低于经验证LOQ或不可定量；删失模型/排除。  
X：来源、单位或对应关系不清，暂不使用。  
每条记录必须写判定理由；等级不是简单质量分数。

## 单位和缺失
温度K；浓度内部mol/L但保留原始单位；θ明确为Vorg/Vaq；D/SF无量纲；能量J/mol或kJ/mol。ppm/ppb注明质量/质量、质量/体积等基准。缺失留空，不写0；低于LOQ写状态，不以0代替；异常值先标记不删除。

## 来源独立性
同一论文不同条件通常不是独立文献来源；同一实验系列的多篇文章检查重复数据；共享金属D的SF有相关误差；分组不得按表格行随机拆分。
