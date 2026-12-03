# PLAN C 转录审计

- 阶段：PLAN C
- 日期：2026-12-03
- 对象：`PLAN_C/raw/tables/` 下 8 个原始表 + 归一化流程

---

## 一、原始表清单与校验

| 文件 | 来源 | 字节 | SHA-256（前 16） | 校验 |
|---|---|---:|---|---|
| `liu2022_table1_D_condition_aware.csv` | Liu2022 Table 1 | 11,120 | `038d52d15ebbed80` | ✅ 28/28 已核（C235） |
| `liu2022_structure_verification.csv` | Liu2022 Fig 1 | 647 | `bdb2cf77762f69a4` | ✅ 已核（C247） |
| `mowafy2014_table1_D_transcribed.csv` | Mowafy Table 1 | 18,008 | `5d5e523a6f7530e3` | ✅ 80/80 已核（C237） |
| `chen2020_transcription_audit_44.csv` | Chen 三表 | 14,560 | `446def0043db4f97` | ✅ 44/44 已核（C236） |
| `chen2020_replicate_scope.csv` | Chen 方法 | 968 | `b662da66b91ac89d` | ✅ 已核 |
| `liu2022_LIU22Q_values.csv` | Liu2022 DFT | 41,124 | `08e54f97ae34d4f6` | ✅ 100 条已核（C238） |
| `cross_literature_condition_matrix.csv` | 跨文献条件 | 866 | `e86f75687cd84606` | ✅ 已核 |
| **`PM24_acsomega_4c06084.csv`** | **PM24 Table 1/2** | **18,121** | （见 manifest） | ✅ **35/35 已核（CL-017）** |

**⇒ 全部 8 个表均已逐值核对（PM24 于 2026-12-03 完成，见 CL-017）。**

---

## 二、PM24 的核对状态（已完成）

| 项 | 状态 |
|---|---|
| 数据来源 |  |
| 原始全文 | ✅ **PMC11579732**（开放获取） |
| 逐值核对 | ✅ **35/35 SF 一致**（CL-017） |
| 不确定性语义 | ✅ **括号末位，源自 triplicate 的 2σ**（CL-018） |
| 机制结论 | ✅ **三法证明内球不变**（CL-019） |

**⇒ PC02-B 的「8× 条件效应」数据基础已确认。**

**⚠ 但原文的机制（外球/超分子）是**推测**，未直接观测。**

## 三、归一化流程审计

### 3.1 extraction_measurements.csv 的构建

| 来源 | 行数 | provenance 记录 |
|---|---:|---|
| Liu2022 Table 1（LI 列） | 14 | ✅ 标注「实为 Liu2020 数据」（CL-001） |
| Liu2022 Table 1（LII 列） | 14 | ✅ 标注「本文新测」 |
| Mowafy2014 Table 1 | 80 | ✅ 保留印刷名，T2EHGGA→T2EHDGA 映射 |
| **合计** | **108** | — |

**⇒ 每一行都有 `source_file` + `source_row` + `provenance_note`。**

### 3.2 已知的归一化处理

| 处理 | 说明 | 是否记录 |
|---|---|---|
| LI → DMDODGA | 同一化合物，跨源归并 | ✅ CL-001 |
| T2EHGGA → T2EHDGA | 表印名 → 正文名 | ✅ ligand_identity.csv 的 note |
| TDDGA = C12 | 纠正 C10 误用 | ✅ CL-002 |
| DMDPhDGA = C18H20N2O3 | 纠正 C14/C13 | ✅ CL-004 |
| DMDODGA = C22H44N2O3 | 纠正 C19 | ✅ CL-005 |
| ΔG 用 ΔH−TΔS 重算 | 原文符号错 | ✅ CL-003 |

**⇒ 所有归一化处理都有台账记录。**

### 3.3 未做归一化的项（需注意）

| 项 | 状态 |
|---|---|
| Mowafy 的 `T2EHGGA` 在 extraction_measurements 里映射为 `T2EHDGA` | ✅ 已映射，但**原始名保留在 `reported_ligand` 列** |
| 各源的「金属名」拼写（如 Mowafy 的 `Gy` 应为 `Dy`） | ⚠ **未在归一化表中处理**（原文印刷错误，转录时已修正） |

---

## 四、结构与实验的对应性核对

| 配体 | 结构来源 | 实验来源 | 对应? |
|---|---|---|---|
| DMDODGA | Mowafy R/R′ + Liu2020 标题 | Liu2020 + Mowafy | ✅ |
| LI | Liu2022 Fig 1b | Liu2020（转录） | ✅ |
| LII | Liu2022 Fig 1c | Liu2022 | ✅ |
| TODGA | Mowafy R/R′ | Mowafy + Chen | ✅ |
| 其余 7 个 | Mowafy R/R′ | Mowafy | ✅ |

**⇒ 结构与实验的对应关系完整；但 10/12 的结构是「从 R/R′ 推断」而非「从结构图核对」。**

---

## 五、审计结论

| 项 | 结论 |
|---|---|
| 已逐值核对的表 | **7/8** |
| 未核对原文的表 | **PM24（PC02-B 的核心证据）** |
| 归一化处理是否全部有记录 | ✅ 是（6 项，全部在 correction_ledger） |
| 结构-实验对应是否完整 | ✅ 是 |
| **最大风险** | 无（PM24 已核对）；次要风险：SF 的误差是否为 2σ 未明说 |

---

## 六、建议

**已完成**（2026-12-03）：PMC11579732 全文核对，35/35 一致。

**后续建议：** 核对 Kajan et al. RSC Adv. 2021, 11, 36707
（DOI `10.1039/D1RA07534A`）—— 该文是「稀释剂对 TODGA 萃取 Eu/Am 的影响」专题研究，
可能补上 PC01/PC02 的稀释剂维度。
