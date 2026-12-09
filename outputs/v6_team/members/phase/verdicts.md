# H11 / H12 / H17 四态判定

## H17 溶解度/聚集调节表观选择性
判定：NOT_IDENTIFIABLE

依据：
- 包内无定量溶解度数值。Chen 2020 的“TODGA 溶解度较大”仅为作者定性解释（`HYPOTHESIS.md`、`evidence_index.csv` 均记为定性），无 mg/L / g/L / mM 等定量值。
- 包内无 TODGA/THDGA 在匹配条件下的溶解度、聚集数或第三相边界。
- DLS24 仅覆盖 HDODGA/HD2DGA，且为水力学粒径（nm），非 TODGA/THDGA。
- Chen/Mowafy 冲突涉及酸度、稀释剂、接触时间、金属进料四变量同时不同，无法单因子归因。

缺什么才能检验：
1. TODGA/THDGA 在 30/70 n-octanol/kerosene（3.0 M HNO₃）与 toluene（1.5 M HNO₃）中的饱和溶解度定量值。
2. 相同配体在匹配条件下的逐金属 D/logD/SF。
3. 有机相含水量、酸负载、游离配体浓度。
4. 同条件 DLS/SAXS（含聚集数，非粒径）与逐金属 D 的联合数据。
5. 第三相边界定量数据。

---

## H11 阴离子外配位调节支化效应
判定：NOT_IDENTIFIABLE

依据：
- 包内不存在 An 2024 SI S19 的 56 项 HCl/HNO₃ 液液萃取率原表。
- 现有 HCl 相关数据（HES25、SOLID24）均为浸出液质量或固液吸附 SF，非液液萃取 D。
- 无同配体、同酸度、同稀释剂、同 O:A、同温度、同接触时间下的 HCl vs HNO₃ 液液萃取率配对。

缺什么才能检验：
1. An 2024 SI S19 原表（56 项 HCl/HNO₃ 液液萃取率）。
2. 若 S19 不可恢复，需在同条件下重新测定 HCl 与 HNO₃ 体系的液液萃取 D/SF。

---

## H12 聚集程度与萃取性能非单调
判定：NOT_IDENTIFIABLE

依据：
- 包内无 `md_aggregation_compositions.csv`，无 MD 轨迹，无聚集数（aggregation number）。
- 无「聚集量 + 同条件 D」联合标签。
- DLS24 仅提供 HDODGA/HD2DGA 的 DLS 水力学粒径（Zavg/FWHM，nm）和有机相平衡负载（mM）。
- 不得将粒径当聚集数（用户纪律明确）。
- 包内不存在 TODGA/DMDODGA 在同条件 D 下的聚集数数据。

缺什么才能检验：
1. MD 轨迹（TODGA/DMDODGA）及聚合度/簇分布/单体比例。
2. 同条件下聚集数（或可核验物种分布）与液液萃取 D 的配对数据。
3. 至少 2 个独立来源的联合数据。

---

## DLS24 数据能否支持 H12 的部分检验

**不能。**

`DLS24`（DOI: 10.1039/D3NJ02840B，`source_registry_v5.csv` 中已登记）测的是 **HDODGA/HD2DGA** 的：
- DLS 水力学直径（Zavg/FWHM，nm）
- 有机相平衡负载（organic_equilibrium_loading，mM）

**关键限制：**
- **配体不匹配**：DLS24 是酸性二甘醇酸（acidic diglycolamic acids），非中性 DGA（TODGA/THDGA/DMDODGA）。
- **量纲不匹配**：DLS24 无液液萃取分布比（D）数据，仅有粒径和负载。
- **无聚集数**：仅有水力学粒径，无法换算为聚集数。

因此 DLS24 **不能用于 H12 的聚集-性能非单调检验**。H12 需要的是 TODGA/DMDODGA 的 MD 轨迹或同条件 D 与聚集数的联合标签，这些在包内不存在。
