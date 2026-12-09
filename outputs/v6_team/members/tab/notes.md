## 条件是否全同
答案：是。10 配体（TBDGA/THDGA/TODGA/TDDGA/TIBDGA/T2EHGGA/DMDPhDGA/DMDODGA/DIBDODGA/D2EHDODGA）在相同条件下测得。

## 证据
groupby `ligand_as_printed` 检查 `acid_M, ligand_M, diluent, temperature_C, O_A, contact_min, feed_mM`：
- 所有配体：`acid_M=1.5, ligand_M=0.1, diluent=toluene, temperature_C=25 ± 0.5, O_A=1:1, contact_min=15, feed_mM=5`
- 表注原文："Influence of substituents ... on the distribution ratio of selected lanthanides in 1.5 M HNO3 with 0.1 M of different diglycolamides (R'RNCOCH2OCH2CONRR') in toluene at 25 ± 0.5 °C."

## T2EHGGA vs T2EHDGA
- `ligand_as_printed` = `T2EHGGA`（Table 1 打印形式）
- `normalized_ligand` = `T2EHDGA`（正文/文献用名）
- 两者是同一配体的印刷差异，不是不同配体。
