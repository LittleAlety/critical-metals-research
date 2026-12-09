# U051：检查器误报复核

**生成**：`scripts/pe_g266_u051_checker_falsepositives.py`
**★ 动因**：上一步检查器报「5/22 数据集四项全通过」，但其中一个（`fig2_logD.csv`）我【知道】是单条件数据。

---

## 一、核心判据

**真正的组成扰动必须是【金属进料的变化】。**

- 换配体 ≠ 改金属进料；
- 换酸度 ≠ 改金属进料；
- 换研究/换论文 ≠ 改金属进料。

## 二、5 个「4/4」的复核

| 文件 | 判定 |
|---|---|
| `PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv` | NEEDS_MANUAL |
| `PLAN_E/g99_osti_dga/fig2_logD.csv` | **FALSE_POSITIVE** |
| `PLAN_U/december_sprint/outputs/gregoric_absolute_d.csv` | **FALSE_POSITIVE** |
| `PLAN_U/december_sprint/outputs_QUARANTINE/extracted_points.csv` | **FALSE_POSITIVE** |
| `PLAN_U/december_sprint/outputs_QUARANTINE/gregoric_absolute_d_FABRICATED.csv` | **FALSE_POSITIVE** |

**⇒ 误报 4 / 5。**

## 三、★★★ 检查器的逻辑缺陷

| 检查器的 R2 逻辑 | 问题 |
|---|---|
| 「找一个列，它有 ≥2 个水平、每个水平含 ≥3 金属」| **满足的列可能是 `ligand`/`source`/`acid` —— 全都不是「金属进料」** |
| ⇒ 把「换配体」当成「组成扰动」| **扰动性质误判** |

**正确的 R2 应当是**：

> 「存在一个列，其语义是【金属进料浓度】，且有 ≥2 个水平。」

**★ 按此正确判据，5 个「4/4」全是误报 ⇒ 真正能支持秩检验的数据集 = 0。**

## 四、UT07 的【双重不可行】

| 层面 | 判定 | 依据 |
|---|---|---|
| 理论层面 | **在 CPFE 内不可证伪** | J 必然秩 1（DEC-1404 的数学证明）|
| 数据层面 | **在现有数据上不可检验** | 0 个数据集含金属进料扰动 |

**★★ 这是本轮最有价值的结论：一个可判定的、双向的不可行性。**
