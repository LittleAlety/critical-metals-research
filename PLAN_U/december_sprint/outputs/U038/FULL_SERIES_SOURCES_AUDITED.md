# U038 附件：全序列来源审计（依据团队核实更新）

**生成**：`scripts/pe_g198_u038_update.py`
**核实人**：literature-scout（`LITERATURE_FULL_SERIES_AUDIT.md`）

---

## 一、全部候选来源

| 文献 | 金属数 | 全序列？ | 机构/课题组 | 判定 |
|---|---|---|---|---|
| Liu2022 | 14 | **是** | Harbin Eng. Univ. / Yang Gao | 独立来源 1 |
| Flores2022 | 14 | **是** | Idaho + Oak Ridge NL | 独立来源 2 |
| Zhao2025 | 10 | **是（但仍同源）** | Harbin Eng. Univ. / Yang Gao（与 Liu2022 同组） | 不计入独立来源 |
| Zhao2026 | 7 | 否（声称 14 实际 7） | Harbin Eng. Univ. | 不合格 |
| Sasaki2015 | 7 | 否 | JAEA | 不合格 |
| Stamberga2020 | 4–10 | 否（无完整 D 表） | Oak Ridge NL | 不合格 |
| Kajan2021 | 2 | 否（仅斜率） | — | 不合格 |
| Narita2013 | 4 | 否（单配体浓度） | AIST | 不合格 |
| Gergoric2017 | 3 | 否（仅 3 金属） | Chalmers | 不合格（但用于本项目 U030） |

## 二、Zhao 2025 的同源判定

**团队发现**：Zhao 2025（`zhao2025_net_branched.pdf`）声称 "La–Lu (14 lanthanides)"，正文提及 10 个金属。

**但团队同时警告**：「Zhao 2025 可能与 Liu2022 同源」。

**★ Lead 独立核实署名**：

| | Liu2022 | Zhao2025 |
|---|---|---|
| 第一作者 | Yaoyang Liu | **Chuang Zhao** |
| 共同作者 | **Chuang Zhao**, Zhibin Liu, Sheng Liu, **Yu Zhou**, **Caishan Jiao**, **Meng Zhang**, **Yang Gao\*** | **Chuang Zhao**, Hao Zhou, Chunhui Li, **Yang Gao\***, Tingting Liu, **Yu Zhou**, Hongguo Hou, **Meng Zhang**, **Caishan Jiao**, ... |
| 机构 | Harbin Engineering University | **Harbin Engineering University** |
| 通讯作者 | **Yang Gao** | **Yang Gao** |

**⇒ 6 位共同作者 + 同一机构 + 同一通讯作者 ⇒ 同一课题组 ⇒ 不计为独立来源。**

## 三、最终计数

| 计数方式 | 来源数 |
|---|---|
| 声称全序列（≥10 金属）| **3**（Liu2022、Flores2022、Zhao2025）|
| **真正独立** | **2**（Liu2022、Flores2022）|
| 留一后训练集 | **1–2** |

## 四、U038 判定

**不变：外部预测数学上不可行。**

**但理由精确化为**：不是「只有 3 个来源」，而是
「有 3 个声称全序列的来源，但其中 2 个（Liu2022 与 Zhao2025）同组同源，
真正独立的只有 2 个 ⇒ 留一后训练集 1–2 个」。

## 五、一处 Lead 自身的分类错误

**我先前的表述把 Gergoric2017 列为「3 个全序列来源」之一，但它只有 Nd/Pr/Dy 三个金属。**

**⇒ 这是明显的分类错误，被团队核实间接暴露。**
