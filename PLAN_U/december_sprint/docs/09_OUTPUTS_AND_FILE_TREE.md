# 09 — 必须输出的文件树

建议进入仓库`PLAN_U/december_sprint/`，原始数据只读。

```text
PLAN_U/december_sprint/
  README.md
  docs/00...15*.md
  data/raw/                         # 原始文献只读
  data/processed/
    source_registry.csv
    experiment_registry.csv
    gregoric_absolute_d.csv
    gregoric_sf.csv
    measurement_method.csv
    digitization_replicates.csv
  data/derived/
    gregoric_aq_implied.csv
    gregoric_dy_closure.csv
    ut01_interaction_free_energy.csv
    ut03_peak_audit.csv
    ut07_response_matrix.csv
  data/manifests/raw_sha256.txt
  src/cpfe/                         # 见05_CODE_ARCHITECTURE
  scripts/                          # validate/hash/run_m0..m2/run_ut01..07
  tests/
  configs/m0.yaml m1.yaml m2.yaml validation_lockbox.yaml
  outputs/U030/ ... outputs/U039/
  logs/daily/ logs/agent_runs/ logs/model_runs/
  decisions/DEC-*.md
  audits/independent_audit.md reproduction_log.md
  reports/CPFE_v1_candidate.md EXECUTIVE_SUMMARY.md
```

## 每个输出的必需元数据
目的；输入路径+SHA256；代码commit；运行环境；方程/方法；参数和单位；结果；不确定性；局限；验收人；复现命令。

## 版本规则
原始文件不覆盖；修订生成新版本；小而清晰commit；关键报告记录commit；研究分支完成后开PR；不自动合并main。
