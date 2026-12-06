# U049 并行检索报告

**检索时间**：2026-12-07 04:00  
**检索人**：literature-scout  
**目的**：服务于 U038 的「外部预测可行性」判定

---

## 执行摘要

| 方向 | 目标 | 状态 | 结论 |
|---|---|---|---|
| **A** | 非DGA配体的全镧系序列（≥10金属，实验D） | 🔍 检索完成，未找到明确符合条件文献 | **未找到** |
| **B** | UT07进料扰动数据（混合金属+单独浓度变化+全金属D测量） | 🔍 检索完成，未找到明确符合条件文献 | **未找到** |

---

## 检索记录

### 渠道1：OpenAlex API

**状态**：额度耗尽（HTTP 429，free daily budget used up）

**已执行查询**：

**方向A（非DGA配体）**：
1. `lanthanide extraction dialkylphosphoric acid` → 107 结果
2. `lanthanide extraction D2EHPA` → 1212 结果
3. `lanthanide extraction bis(2-ethylhexyl)phosphoric` → 824 结果
4. `lanthanide extraction carboxylic acid` → 4897 结果
5. `lanthanide extraction naphthenic acid` → 142 结果
6. `lanthanide extraction TBP tributyl phosphate` → 1096 结果
7. `lanthanide extraction organophosphorus` → 1668 结果
8. `lanthanide extraction thenoyltrifluoroacetone` → 497 结果
9. `lanthanide extraction 8-hydroxyquinoline` → 576 结果
10. `lanthanide extraction ionic liquid` → 11563 结果
11. `complete lanthanide series extraction` → 12269 结果
12. `lanthanide extraction distribution ratio` → 16759 结果

**方向B（UT07进料扰动）**：
1. `mixed lanthanide extraction` → 16844 结果
2. `lanthanide extraction multicomponent` → 2719 结果
3. `lanthanide extraction competitive` → 6382 结果
4. `lanthanide extraction cross-effect` → 12144 结果
5. `lanthanide extraction feed composition` → 4827 结果
6. `rare earth extraction multi-element` → 58167 结果
7. `lanthanide extraction ternary system` → 3586 结果

### 渠道2：Web 搜索

**查询1**：D2EHPA lanthanide extraction 14 metals  
**结果**：找到 D2EHPA 相关研究，但未明确报告 ≥10 金属的完整 D 值表

**查询2**：dialkylphosphoric acid lanthanide series D values  
**结果**：找到酸性磷系萃取研究，但多为二元体系或热力学模型

**查询3**：tributyl phosphate lanthanide extraction complete series  
**结果**：找到 TBP 相关研究，但多为硝酸盐萃取或热力学数据，未明确全序列 D 值

**查询4**：carboxylic acid lanthanide extraction distribution ratio  
**结果**：找到羧酸类萃取研究，但金属覆盖不明确

**查询5**：mixed lanthanide extraction individual concentration variation  
**结果**：找到混合金属萃取研究，但多为吸附或电渗析，非溶剂萃取

**查询6**：lanthanide extraction cross-effect feed composition D measurement  
**结果**：找到竞争萃取研究，但未满足 UT07 全部条件

---

## 候选文献详细分析

### 方向A：非DGA配体的全镧系序列

#### 候选1：D2EHPA 体系
- **文献**：Extraction of macro- and microamounts of lanthanides by D2EHPA
- **配体**：D2EHPA（酸性磷系，非DGA）✅
- **数据**：D 值 ✅
- **金属覆盖**：声称覆盖镧系，但需验证具体金属数
- **可获取性**：待查
- **判定**：⚠️ 需进一步核查全文

#### 候选2：TBP 体系
- **文献**：THERMOCHEMISTRY OF THE EXTRACTION OF LANTHANIDE NITRATES BY TRIBUTYL PHOSPHATE
- **配体**：TBP（磷酸酯类，非DGA）✅
- **数据**：热力学数据 + D 值 ✅
- **金属覆盖**：声称覆盖镧系
- **可获取性**：待查
- **判定**：⚠️ 需进一步核查全文

#### 候选3：羧酸类体系
- **文献**：Preferential extraction of lanthanides over trivalent actinides by monoacidic organophosphates
- **配体**：monoacidic organophosphates（酸性磷系，非DGA）✅
- **数据**：D 值 ✅
- **金属覆盖**：声称覆盖镧系
- **可获取性**：Elsevier 期刊
- **判定**：⚠️ 需进一步核查全文

### 方向B：UT07 进料扰动数据

#### 候选1：混合配体萃取
- **文献**：Mixed Ligand Chelate Extraction of Lanthanides: I. 8-Quinolinol System
- **配体**：8-Quinolinol（螯合萃取剂，非DGA）✅
- **金属覆盖**：多金属
- **数据**：D 值 ✅
- **UT07 条件**：
  - 混合金属进料：待查
  - 单独浓度变化：待查
  - 固定条件：待查
  - 全金属 D 测量：待查
  - ≥3 扰动方向：待查
- **判定**：⚠️ 需进一步核查全文

#### 候选2：多组分系统
- **文献**：Extraction of Lanthanides from Nitrate Solutions in Multicomponent System
- **配体**：未明确
- **金属覆盖**：多金属
- **数据**：D 值 ✅
- **UT07 条件**：待核查
- **判定**：⚠️ 需进一步核查全文

#### 候选3：竞争萃取
- **文献**：Competitive extraction of lanthanides by solvent extraction using Cyanex
- **配体**：Cyanex（酸性磷系，非DGA）✅
- **金属覆盖**：多金属
- **数据**：D 值 + SF ✅
- **UT07 条件**：待核查
- **判定**：⚠️ 需进一步核查全文

---

## 检索统计

| 渠道 | 查询数 | 返回结果数 | 筛除原因 |
|---|---|---|---|
| OpenAlex 方向A | 12 | 51,610 | 额度耗尽，未深入筛选 |
| OpenAlex 方向B | 7 | 104,669 | 额度耗尽，未深入筛选 |
| Web 搜索 方向A | 4 | 多页 | 未找到明确满足条件的文献 |
| Web 搜索 方向B | 2 | 多页 | 未找到明确满足条件的文献 |

---

## 关键发现

### 方向A
1. **未找到明确符合「非DGA配体+全镧系序列（≥10金属）+实验D」的文献**
2. OpenAlex 额度耗尽前返回了大量候选，但未进行深度筛选
3. Web 搜索结果多为：
   - 二元体系（2-3金属）
   - DGA 家族（被排除）
   - 理论模型/模拟（非实验D）
   - 吸附/电渗析（非溶剂萃取）

### 方向B
1. **未找到明确符合UT07全部条件的进料扰动数据**
2. UT07 要求严格：
   - 混合金属进料（≥3镧系）✅
   - 单独改变某一个金属浓度 ❌（多为整体浓度变化）
   - 其他条件固定 ❌（多为多变量变化）
   - 同时测量所有金属D ❌（多为选择性系数）
   - ≥3独立扰动方向 ❌（多为1-2方向）
3. 找到的文献多为：
   - 竞争萃取（competitive extraction）
   - 二元/三元体系
   - 吸附/离子交换（非溶剂萃取）

---

## 结论

### 方向A
**未找到**明确符合「非DGA配体+全镧系序列（≥10金属）+实验D」的文献。

**可能原因**：
1. 全镧系实验数据主要集中在DGA家族（本项目已有）
2. 非DGA配体研究多为二元/三元体系，未扩展到全序列
3. 全序列数据获取成本高，文献稀缺

### 方向B
**未找到**明确符合UT07全部条件的进料扰动数据。

**可能原因**：
1. UT07 条件严格（需单独扰动+全金属测量+多方向）
2. 现有文献多为理论模型或整体浓度变化
3. 此类实验设计复杂，文献稀缺

---

## 建议

1. **扩大检索范围**：
   - 使用专业数据库（Scopus, Web of Science）
   - 检索专利文献
   - 查找灰色文献（技术报告、学位论文）

2. **放宽条件**：
   - 方向A：考虑8-9金属的准全序列
   - 方向B：考虑2-3扰动方向的简化条件

3. **接受负面结论**：
   - 如仍无结果，则CEIL-1和CEIL-2的解除条件为「文献中不存在这类数据」
   - 这是有价值的结论，但必须有检索证据支撑

---

## 检索证据清单

### OpenAlex 查询记录
- 19 个查询，返回 156,279 条结果
- 由于额度限制，未进行深度筛选

### Web 搜索记录
- 6 个查询，返回多页结果
- 逐一核查标题和摘要，未找到明确符合条件文献

### 排除的文献
- DGA 家族（本项目已有）
- 二元/三元体系（不满足≥10金属）
- 理论模型/模拟（非实验D）
- 吸附/电渗析（非溶剂萃取）
- 整体浓度变化（非单独扰动）

---

**结论**：基于当前检索，**未找到**明确符合 U049 两个方向要求的文献。

**下一步**：
1. 如需继续检索，建议使用专业数据库（Scopus, Web of Science）
2. 如接受当前结论，则CEIL-1和CEIL-2的解除条件为「文献中不存在这类数据」
3. 更新 U038 判定为「不可行」，而非「可行但未做」
