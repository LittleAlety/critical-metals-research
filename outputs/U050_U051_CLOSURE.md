# U050 与 U051 正式收口

**生成**：`scripts/pe_g277_u050_u051_close.py`

---

## 一、交付物核对

### U050（§4.2 要求 8 个）

**已产出 1 / 8**

- ✅ `SOURCE_RELATION_DATABASE.csv` —— 来源关系主表

**未产出 7 个**

- ⏳ `PUBLICATION_IDENTITY.csv` —— 文献身份表
- ⏳ `EXPERIMENT_BATCH_REGISTRY.csv` —— 实验批次登记
- ⏳ `DATA_LINEAGE_GRAPH.json` —— 数据谱系图
- ⏳ `SOURCE_INDEPENDENCE_MATRIX.csv` —— 独立性矩阵
- ⏳ `SOURCE_COUNT_REASSESSMENT.md` —— 来源计数重评
- ⏳ `SOURCE_AUDIT_TESTS.md` —— 来源审计测试
- ⏳ `U050_COMPLETION_REPORT.md` —— 完成报告

### U051（§5.6 要求 7 个）

**已产出 1 / 7**

- ✅ `U051_FINAL_VERDICT.md` —— 最终判定

**未产出 6 个**

- ⏳ `CPFE_APPLICABILITY_MAP.csv` —— 适用域地图
- ⏳ `MULTIMETAL_DATA_CANDIDATES.csv` —— 多金属候选数据
- ⏳ `CPFE_SENSITIVITY_REPORT.md` —— 灵敏度报告
- ⏳ `CPFE_IDENTIFIABILITY_REPORT.md` —— 可辨识性报告
- ⏳ `CPFE_PARAMETER_CORRELATION.csv` —— 参数相关性
- ⏳ `CPFE_MODEL_LIMITATIONS.md` —— 模型局限

## 二、U050 的结论

**核心命题：来源数量不等于独立证据数量。**

| # | 结论 |
|---|---|
| 1 | **DOI 归一化失败会让来源计数直接错**（27→25）|
| 2 | **台账有 6 处编号冲突**（C457–C461、C552），之前所有脚本没发现 |
| 3 | **维度⑤ 可从「全 UNCERTAIN」变为可判定**（用数值比对）|
| 4 | **Liu2020 与 Liu2022 是两组不同数据**（14 个 logD 全部不同）|

### 未能回答的问题

**「CEIL-2 需要的 ≥3 个独立全序列来源，现在究竟有几个？」**

**名义 3 个，但因同组关系与配体重叠，实际数仍不确定 ⇒ 需逐篇核对实验批次（人力密集）。**

## 三、U051 的结论

**核心命题：CPFE 的共享配体机制在什么条件下可观测。**

| # | 结论 |
|---|---|
| 1 | **J 必然秩 1**（数学证明 + 200 组验证）|
| 2 | **参数结构性不可辨识**（FIM 秩 = n，r = −1.0000）|
| 3 | **0 个数据集含金属进料扰动** |
| 4 | **「耗竭小 ⇒ 机制不可观测」是三步跳跃的第二步错误** |

### 最终判定（§5.6）：双标签

- **`NOT_IDENTIFIABLE`**（理论层面）
- **`BLOCKED_BY_DATA`**（数据层面）

### 未能回答的问题

**「CPFE 是否比独立金属模型更好？」—— 做不到，不是还没做。**

## 四、对 U052 的建议

**`CONDITIONAL_START`：只做 §6.2 的两层数学框架定义 + 参数注册表，不做模型比较。**

**★ 这是 §11 的要求：一个具有明确适用域、可辨识条件、预测能力和失败边界的分层框架。**
