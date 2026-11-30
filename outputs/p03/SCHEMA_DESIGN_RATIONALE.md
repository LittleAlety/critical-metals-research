# P03 Schema 设计理由

## 口径卡

```
1. 量      ：表结构与约束的设计决策
2. 比较方向：不涉及
3. 符号约定：无
4. 统计    ：无
5. 来源    ：P03 PROMPT 的硬要求 + 实际数据形态（D01/R06）
6. 独立 n  ：1 决策 = 1 条
7. 阈值    ：无
```

---

## 1 为什么 Condition 与 Measurement 分开

**因为「一个条件对应多个金属」是这类数据的本质。**

在 R06 中，一次实验（同配体、同酸度、同温度、同相比）通常测 14 个镧系。
若把条件字段放进 Measurement，每条测量都重复一遍同样的条件，
一旦某个条件字段被单独修改，数据就自相矛盾。

**⇒ Condition 存一次，Measurement 通过 `condition_id` 引用。**

**这也直接支撑了 C2**：既然 condition 是独立实体，
「两个 measurement 是否同条件」就成了一个**数据库层面可判定**的问题，
而不是靠人眼比对字段。

## 2 为什么 SF 需要配对字段

**`separation_factor` 不是一个独立测量值，它是两个测量的比值。**

$$lpha_{A/B} = rac{D_A}{D_B}$$

若只存 SF 而不存「与谁配对」，就无法回答：
- 这个 SF 的分子分母是哪两个金属？
- 它们是否在同一条件下测的？

**⇒ 因此 `separation_factor_with` 是必填（当 SF 非空时），
且必须与主记录共享同一个 `condition_id`。**

**这是本项目最容易出错的地方**：历史上已发生过用不同 DOI、不同 pH
的两个 D 值构造「实验分离因子」（见 `datasets/audit/CALIBER_CARD.md`）。
用数据库约束把它变成**不可表达**，比写在文档里靠自觉可靠得多。

## 3 为什么来源等级与质量等级是两套

**它们回答不同的问题：**

| 等级 | 回答 |
|---|---|
| **来源等级 A–E** | 这个数**怎么来的**？（原始表格 / SI / 图读 / 二次引用 / 估算） |
| **质量等级 Q1–Q4** | 这个数**有多完整**？（条件齐全 / 少量缺失 / 数字化 / 估算） |

**两者可以交叉但不重合**：
- 一个 A 级来源的测量，若原文缺温度，质量是 Q2
- 一个 C 级来源（图读）的测量，若图上有完整的 8 个条件点，质量仍可以是 Q3

**⇒ 合成一个 4 级标尺会丢失信息，所以保持两套。**

## 4 为什么商业萃取剂需要 `composition_status`

**因为「Cyanex 272 是什么」这个问题没有唯一答案。**

Cyanex 272 是二(2,4,4-三甲基戊基)次膦酸的**混合物**，
不同批次组成有差异。**若强行给它一个 SMILES，
后续所有基于分子描述符的计算都会建立在一个虚构的结构上。**

**⇒ 用 `PROPRIETARY_BLEND` + 禁止 SMILES（C4）把它挡在分子计算之外。**

## 5 为什么删失不能置零

**零是一个数值，删失是一个界限。**

- 置零 ⇒ 后续取 log 得 −∞，或被视为「极小但有精确值」
- 正确做法 ⇒ 存 `censoring=LEFT` + `detection_limit`，由下游的似然函数处理

**C5 强制了 `detection_limit` 必填，并禁止 `distribution_ratio=0`。**

## 6 没做什么（故意）

| 没做 | 为什么 |
|---|---|
| 没有做十几张表 | 只做承载已知数据需要的七张。过度设计会让录入负担超过收益 |
| 没有用 SQLite/PostgreSQL | 本轮是结构设计与校验，CSV/JSON 足够验证约束；真正建库等 P04 数据量明确后再定 |
| 没有做时间序列表 | R06 无时间维；D22 有 7 个时间点，但那是 P05 之后的事 |
| 没有做溶剂表 | 溶剂描述符在 R06 里是 14 个数值列，不是实体；等 P07 再建模 |

## 7 必答五问

### Q1 拿到一条 measurement，追溯原文需要几步？

**三步：**

```
Measurement.measurement_id
  → Evidence.measurement_id   （得到 page / table_number / figure_number / SI 文件名）
  → Source.source_id          （得到 DOI / 文献标题 / 许可 / 访问状态）
```

**测试中 M1/M2/M3 均已建立该链条**（见 `ENTRY_TEST_REPORT.md` §三步可追溯验证）。

### Q2 一个点同时是 C 级来源和 Q3 质量，建模时怎么用？

**可以用，但必须：**
1. 带**数字化误差**（`Evidence.extraction_method = DIGITIZED`，
   误差幅度写进 `Measurement.uncertainty`）
2. **不进核心训练集**（核心训练只用 Q1）
3. 在模型报告里**单列「含 Q3 点的子集」的性能**，与纯 Q1 对比

### Q3 跨条件构造 SF 的错误，Schema 层面能否阻止？

**能。`check_sf_pairing()` 的实现：**
1. 若 `separation_factor` 非空而 `separation_factor_with` 为空 → 报错
2. 若 `separation_factor_with` 指向自己 → 报错
3. 若对方金属**在同一 condition 下无记录** → 报错，且错误信息明确写
   「跨 condition 构造 SF 是被禁止的」

**测试 T2 已证明它能拒绝跨 condition 的 SF；T3 证明同 condition 的合法 SF 不被误杀。**

### Q4 商业混合物在 Ligand 表里如何表示才不会误导？

**三步：**
1. `composition_status = PROPRIETARY_BLEND`
2. `canonical_smiles = NULL`，`isomeric_smiles = NULL`
3. `name` 用**产品名**（如 `Cyanex 272`），不用猜测的化学名

**C4 强制了第 2 条。**

### Q5 本 Schema 现在最不能表达的是什么？

**四件事：**

1. **时间序列** —— 无 `time_series_id`，D22 的 7 个时间点无法表达
2. **多组分的协同萃取** —— 一个 condition 只能挂一个 `experiment`，
   但协同体系（如 D2EHPA+TBP）需要「配体组合」这个实体
3. **温度依赖的完整曲线** —— 有 `temperature_K`，但没有「同一样品多个温度」的关联
4. **测量之间的相关结构** —— 同一批实验的多个金属之间存在共同误差，
   Schema 只存了单点的 `uncertainty`，没有协方差位置

**⇒ 这四条写在这里，等 P04 数据实际形态暴露后再决定是否扩展。**
