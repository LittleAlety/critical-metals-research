# U050：五维独立性判定的完整化

**生成**：`scripts/pe_g269_u050_five_dim_complete.py`
**★ 动因**：上一轮（DEC-1402）我诚实地说维度②⑤「全 UNCERTAIN」。U050 不能停在这里，故本轮用【数值指纹】把维度⑤变成可判定。

---

## 一、转录声明检测

**14 行**，来源 ['Liu2020_JRNC_325_409']

> Liu2022 Table1 标注 "Literature 16 Previous study" ⇒ 实为 Liu2020 数据，非本文新测

**命中转录关键词**：['Literature', 'Previous study', 'previous study']

**14 行**，来源 ['Liu2022_RSCAdv_12_790']

> Liu2022 本文新测

**命中转录关键词**：无

**80 行**，来源 ['Mowafy2014_SPT_128_18']

> Table1 印名保留；T2EHGGA→T2EHDGA 为同一化合物

**命中转录关键词**：无

## 二、数值指纹比对

**跨来源共享的 (金属, logD@3位) 组合：0**


## 三、★★★ 用证据填维度⑤

| source | 行数 | 维度⑤ | 依据 |
|---|---|---|---|
| Liu2020_JRNC_325_409 | 14 | TRANSCRIBED | provenance_note 明示引自他文 |
| Liu2022_RSCAdv_12_790 | 14 | ORIGINAL（未发现转录） | 无转录声明、无大量数值共享 |
| Mowafy2014_SPT_128_18 | 80 | ORIGINAL（未发现转录） | 无转录声明、无大量数值共享 |

## 四、★★★ 重算独立性（关键产出）

| source | 维度⑤ | 作者重叠 | 综合判定 | 理由 |
|---|---|---|---|---|
| Liu2020_JRNC_325_409 | TRANSCRIBED | 8 人 | **DEPENDENT** | 维度⑤ = TRANSCRIBED |
| Liu2022_RSCAdv_12_790 | ORIGINAL | 8 人 | **UNCERTAIN** | 维度⑤=ORIGINAL 但作者重叠 8 人 |
| Mowafy2014_SPT_128_18 | ORIGINAL | 0 | **PROBABLY_INDEPENDENT** | 维度⑤=ORIGINAL、无作者重叠 |

## 五、结论

**维度⑤ 从「全 UNCERTAIN」变成了可判定。**

**关键发现**：`Liu2022_RSCAdv_12_790` 的 `provenance_note` 明示「Literature 16 Previous study ⇒ 实为 Liu2020 数据，非本文新测」 ⇒ **维度⑤ = TRANSCRIBED ⇒ DEPENDENT**。

**⇒ 这意味着 Liu2022 与 Liu2020 【不是两个独立来源】，在 CEIL-2 计数中只能算一个。**
