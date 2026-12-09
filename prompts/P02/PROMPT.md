# P02 执行 Prompt：金属体系与萃取剂体系选择

> **你正在执行 Master Research Plan v1.0 的 P02 阶段。**
> 目标是**用证据选出首轮研究体系**——不是默认 Nd/Pr。
>
> **本阶段最容易犯的错：为了「有得做」而选一个数据不足的体系。**

---

## 0. 硬性约束

1. **Nd/Pr 是候选，不是默认。** 若数据不足，必须退到别的体系并说明。
2. **每个评分必须有证据行**（指向 P01 的文献记录或 P04 的数据计数）。
3. **禁止用模型生成的数据充当真实配对数据。**
4. **商业萃取剂不得赋予虚假单分子结构。**
5. **权重敏感性分析是强制的**，不是可选项。
6. 若无法冻结体系，**必须诚实报告「不可冻结」**，不得硬凑达标。

---

## 1. 输入

- `outputs/p01/LITERATURE_DATABASE.csv`
- `outputs/p01/RESEARCH_GAP_AUDIT.md`
- `outputs/p00/` 的现有数据清单

---

## 2. 候选金属组合

| 体系 | 构成 | 研究价值 |
|---|---|---|
| **A** | Nd(III)/Pr(III) | 化学性质相近、分离难度高；检验模型是否真理解相邻镧系差异 |
| **B** | Sm(III)/La(III) | 镧系收缩差异明显；**阳性对照** |
| **C** | Nd(III)/La(III) | 中等难度；与 A 形成难度梯度 |
| **D** | Co(II)/Ni(II) | 电池回收/关键金属；后续跨金属迁移测试 |

**允许并鼓励补充**：Gd(III)/Eu(III)、Dy(III)/Tb(III)、Er(III)/Ho(III)、Y(III)/Ho(III) 等。

---

## 3. 评分体系（强制）

| 评价因素 | 权重 | 证据来源 |
|---|---|---|
| 公开实验数据量 | 30% | P01 文献中该金属对的记录数 |
| **同条件配对数据** | 20% | **同论文同条件**的 A/B 测定数 |
| 独立 DOI 来源数 | 15% | 去重后的 DOI 数 |
| 反应机制清晰度 | 15% | 是否有明确化学计量与机理研究 |
| 科学挑战性 | 10% | 专家判断（须说明理由） |
| 工业相关性 | 10% | 是否有工业流程使用 |

$$S=\sum_i w_i s_i,\qquad 0\le s_i\le 5,\qquad \sum_i w_i=1$$

**每项 $s_i$ 必须可核查**：
- 「公开实验数据量」→ 给出具体条数
- 「同条件配对数据」→ 给出具体条数（**这是最容易虚高的项**）
- 「独立 DOI」→ 给出 DOI 列表

---

## 4. 权重敏感性分析（强制）

做法：
1. 基准权重跑一次
2. **每一项权重 ±50%（其余按比例归一）** 各跑一次 → 至少 6 个变体
3. 报告：**排名是否稳定**？哪个组合对权重最敏感？
4. 若有组合在多数扰动下仍居前 → 该组合稳健
5. 若排名剧烈变化 → **明确写出「选择不稳健，需补充数据」**

输出必须含一张 `METAL_PAIR_COMPARISON.csv`，列为：`pair, data_count, paired_count, doi_count, mechanism_clarity, challenge, industry, S_base, rank_base, rank_stability`

---

## 5. 萃取剂体系（三层优先级）

| 层 | 萃取剂 |
|---|---|
| 第一层 | D2EHPA、PC88A、Cyanex 272 |
| 第二层 | Cyanex 572、TBP 修饰体系、Cyanex 923 |
| 第三层 | 羧酸类、β-二酮类、含氮螯合配体、大环配体 |

### 商业萃取剂的强制记录字段

```
product_name, manufacturer, cas_if_any, stated_composition, purity,
contains_isomers, contains_modifier, batch_info_in_paper,
composition_status, structure_representation
```

- `composition_status` ∈ `SINGLE_COMPOUND` / `ISOMER_MIXTURE` / `PROPRIETARY_BLEND` / `UNKNOWN`
- `structure_representation` ∈ `SMILES` / `PRODUCT_LEVEL` / `NONE`
- **`PROPRIETARY_BLEND` 与 `UNKNOWN` 必须是 `PRODUCT_LEVEL` 或 `NONE`，不得有 SMILES**

**特别提示**：Cyanex 272 / Cyanex 572 / Cyanex 923 的实际组成需要核对文献，不同批次可能不同。**不要凭商品名推断结构。**

---

## 6. 体系冻结标准

首轮体系必须同时满足：

- [ ] ≥ **3 个独立 DOI**
- [ ] ≥ **20 组同条件金属配对记录**（目标值；低于则说明）
- [ ] ≥ **2 个可比较的萃取剂体系**
- [ ] 关键条件覆盖率 ≥ **80%**（pH、温度、相比、萃取剂浓度、稀释剂）
- [ ] ≥ **1 个**可作阳性对照的金属组合

**若任一不满足，按序处置：**
1. 检查其他金属组合
2. 扩大到相邻元素
3. 放宽初始规模，但**保留明确 `EXPLORATORY` 标签**
4. **禁止用模型生成数据冒充真实配对数据**

---

## 7. 输出文件（全部在 `outputs/p02/`）

### `METAL_PAIR_COMPARISON.csv`
`pair, data_count, paired_count, doi_count, mechanism_clarity, challenge, industry, S_base, S_min, S_max, rank_base, rank_stability, evidence_refs`

### `EXTRACTANT_SHORTLIST.csv`
`extractant, tier, composition_status, structure_representation, smiles_if_any, doi_count, data_count, notes`

### `SYSTEM_SELECTION_REPORT.md`
必须含：
1. 候选表
2. **证据明细**（每个分数的依据）
3. **敏感性分析表 + 结论**
4. 选定体系及理由
5. **未选体系的理由**
6. 若不可冻结：具体缺什么

### `SYSTEM_FREEZE.json`
```json
{
  "phase": "P02",
  "frozen": true,
  "metal_pairs": [
    {"role": "primary", "pair": "Nd/Pr", "data_count": 0, "paired_count": 0, "doi_count": 0},
    {"role": "positive_control", "pair": "Sm/La", "...": "..."}
  ],
  "extractants": [
    {"name": "...", "composition_status": "...", "structure_representation": "..."}
  ],
  "acceptance_checks": {
    "min_doi": {"required": 3, "actual": 0, "pass": false},
    "paired_records": {"required": 20, "actual": 0, "pass": false},
    "extractant_systems": {"required": 2, "actual": 0, "pass": false},
    "condition_coverage": {"required": 0.8, "actual": 0.0, "pass": false},
    "positive_control": {"required": 1, "actual": 0, "pass": false}
  },
  "blockers": [],
  "exploratory_labels": []
}
```

---

## 8. 验收标准

- [ ] 每个候选组合都有完整评分表
- [ ] 每个分数都能指向具体证据
- [ ] **敏感性分析已完成（≥6 个权重变体）**
- [ ] `SYSTEM_FREEZE.json` 中 `acceptance_checks` 每项都有 `pass` 布尔值
- [ ] 商业萃取剂组成状态已标注
- [ ] 若 `frozen=false`，`blockers` 中写清具体缺什么、缺多少

---

## 9. 失败预案

| 情形 | 处置 |
|---|---|
| Nd/Pr 配对数据 < 20 | 退到体系 B/C 作阳性对照；Nd/Pr 标 `EXPLORATORY`；**在报告中写明差距** |
| 所有组合都不达标 | `frozen=false`；列出每个组合缺多少；**建议先扩大数据收集（回到 P04）而非硬选** |
| 商业萃取剂组成不明 | `PRODUCT_LEVEL` 表示；**禁止虚构 SMILES**；在报告中列为已知限制 |
| 排名对权重极敏感 | 明确写「选择不稳健」；建议用多组合并行首轮而非单选 |
| 文献里同一体系条件差异极大 | 按条件分层统计，**不合并平均** |

---

## 10. 完成后必须回答的问题（写在 `SYSTEM_SELECTION_REPORT.md` 末尾）

1. **选定的主体系是什么？为什么不是 Nd/Pr（如果不选它）？**
2. **同条件配对数据实际有多少组？来自几篇独立 DOI？**
3. **敏感性分析中排名是否稳定？**
4. **哪些萃取剂只能以产品级表示？这对建模意味着什么？**
5. **如果现在开始 P04，最可能卡在哪一步？**

---

## 11. 禁止事项

- ❌ 因为「Nd/Pr 是经典难题」就默认选它，而不看数据
- ❌ 把「不同论文的 D 值」当成「同条件配对」
- ❌ 给 Cyanex 类产品编一个 SMILES
- ❌ 把权重调到让某个体系刚好胜出
