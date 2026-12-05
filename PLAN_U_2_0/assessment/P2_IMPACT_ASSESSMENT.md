# PLAN U 2.0 对 1.0 判定的影响评估

**生成**：`scripts/pe_g205_p2_new_sources.py`
**包**：`PLAN_U_2_0_Evidence_Discovery_Package`（v0.1.0，33 文件，已解压至 `PLAN_U_2_0/`）

---

## 一、新来源（6 个，本项目此前未使用）

| source_id | 年份 | 配体族 | 金属覆盖 | data_class |
|---|---|---|---|---|
| SRC-TURGEON-2023 | 2023 | D2EHPA; Cyanex 572; Cyanex 272; P507 | La,Ce,Pr,Nd,Sm,Eu,Gd,Tb,Dy,Ho,Er,Tm,Yb,Lu (+Y,Sc) | reported_table_values_plus_model_parameters |
| SRC-PETRAGLIA-2026 | 2026 | D2EHPA (acidic organophosphorus) | Nd,Pr,Dy,Fe,Cu,Co,B | reported_table_values |
| SRC-BELFQUEH-2024 | 2024 | TODGA (neutral DGA) | Nd,Pr,Dy,Fe,Co,B,Ni | reported_table_values_plus_figure_candidates |
| SRC-ALLAHKARAMI-2022 | 2022 | Cyanex 572 (mixed phosphonic/phosphinic acidic extractant) | Ce,Nd,La,Pr,Y | reported_table_values_plus_figure_candidates |
| SRC-BALDWIN-2018 | 2018 | TODGA | La,Pr,Sm,Gd,Dy,Tm,Yb (coverage varies by measurement) | orthogonal_measurement_and_figure_digitization_candidate |
| SRC-SALEHI-2025 | 2025 | Cyanex 272/572/923; PC88A; TBP modifiers | La,Ce,Pr,Nd,Sm | reported_summary_plus_supplementary_files_to_retrieve |

## 二、UT07：维持 NOT_TESTED（且有独立支持）

**PLAN U 2.0 自己的 7 条审计中，确认满足「独立单金属进料扰动」的：0 个。**

**这与 1.0 的判定完全一致。**

**2.0 还给出了更严格的「什么不算」清单**：

- 总 REE 进料一起缩放 —— 不够
- 变配体浓度 / 变 A/O / 变 pH·硝酸根 —— 不够
- 单金属饱和 —— 不够
- 模拟 Jacobian —— 不够
- 无平衡接触数据的工艺流表 —— 不够

**⇒ 这 7 条把本项目此前所有候选都排除了。**

## 三、Turgeon 2023 不能解决 G5（必须拒绝的诱惑）

**表面**：5 个萃取剂 × 14 金属，同温度、同稀释剂 ⇒ 看似「4+ 独立配体族」。

**但三理由否定**：

1. **同一个来源**：全部来自 Turgeon 2023 Table 1（同一篇、同一模型）⇒ **1 个来源，不是 5 个**
2. **是估计参数不是原始数据**：`data_status = reported_estimated_parameter` ⇒ 不是实测 D
3. **配体族不全**：D2EHPA / Cyanex 572 / 272 / P507 / P507 dimer **全部是酸性磷系** ⇒ 同一族

## 四、各目标的影响

| 目标 | 1.0 | 2.0 后 | 理由 |
|---|---|---|---|
| G1 | 达成 | **加强** | 新增 6 来源 / 196 行 |
| G2 | 达成 | **加强** | Baldwin 水共萃取 + 外球证据约束 M2/M3 |
| **G3** | 达成（无 LOD）| **显著加强** | **Belfqueh 提供 ICP-OES/ICP-MS LOQ** |
| G4 UT07 | NOT_TESTED | **不变** | 2.0 审计也是 0 个确认 |
| G4 曲线形状 | 达成 | 可能加强 | 需 Baldwin SI S4（未获取）|
| G5 | 不可行 | **仍不可行** | Turgeon 同源；仍只有 2 个独立来源 |

## 五、结论

**2.0 的最大贡献在 G3**：1.0 判 G3「达成」但注明「无正式 LOD/LOQ」，
**而 Belfqueh 2024 提供了分析物特定的 LOQ ⇒ 这是 1.0 明确缺失、2.0 补上的。**

**但 2.0 没有改变 G4（UT07）与 G5 的判定** —— 而且它自己的审计也支持这个结论。
