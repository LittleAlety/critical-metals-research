# C213 缺口分析（基于现有资产实测盘点）

- 脚本: `scripts/c213_targeted.py`
- pilot: 146 D / 4 DOI / 4 个 source_group
- CRST 新 D: 346 / 1 DOI

| 缺口 | 描述 | 为什么重要 | 当前状态 | 证据 |
|---|---|---|---|---|
| G1 | 无醚 O 给体酰胺的独立实验数据 | H_ether 的「无醚→轻稀土」半边只有 R06 一个来源（W54） | **NOT_SATISFIED** | pilot 的酰胺类配体: ['DMDODGA', 'DGA-LII', 'TODGA']; 全部为 DGA 骨架（含醚氧） |
| G2 | DOODA / 二酰胺 / 单酰胺 与 DGA 的对照 | 醚氧效应的化学空间需要同类骨架内对照 | **R2_PARTIAL** | Sasaki 2019 (SERDJ): TODGA vs TDGA(C8) matched pair found - valid chemically. BUT only 1 REE (Nd) tested, insufficient for selectivity calculations. Cited refs [26],[30],[31] also fail: [26]=precious metals only; [30]=TODGA only; [31]=no TDGA. No reference provides TODGA vs TDGA with ≥2 REEs. |
| G3 | 桥接醚 vs 侧链醚 | W49: 208 个 RDKit 描述符不能区分桥接醚与侧链醚 | **NOT_SATISFIED** | 现有资产无桥接醚 vs 侧链醚的配对结构信息 |
| G4 | 1/2/3 个醚氧的匹配系列 | W49: ether≥2 的 4 个配体都没有 Nd/Dy 数据 | **NOT_SATISFIED** | 现有配体无 1/2/3 醚氧的匹配系列 |
| G5 | 同配体多酸度 / 多配体浓度系列 | W53: 有醚/无醚可比酸度层只有 4 个，每层 2–8 观测 | **PARTIAL** | CRST 的 346 条新 D 有 4 种配方浓度 × 35 条件，但酸度系列覆盖不全 |
| G6 | 同一真实混合 feed 的单/混合四值数据 | CRST single_mixed_matches = 0 条 | **NOT_SATISFIED** | single_mixed_matches = 0 条（C212 已确认） |

## pilot 现有配体全清单

| 配体 | n | 家族 |
|---|---:|---|
| `TOMANO3+TBP` | 34 | ionic+neutral blend |
| `D2EHPA` | 32 | acidic organophosphorus |
| `DMDODGA` | 30 | DGA |
| `TODGA` | 20 | DGA |
| `DDHPA` | 16 | DGA |
| `DGA-LII` | 14 | DGA |

> **关键**: pilot 的酰胺类配体全部是 **DGA 骨架**（diglycolamide 含醚氧）。
> 因此 **G1（无醚 O 酰胺）在现有资产中完全没有** —— 这确认了 W54 的判断。
