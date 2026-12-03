# Ravi 2016 四配体组的「分配不均衡度」严格量化

**生成**：2026-12-04 · `scripts/pe_g28_asym_metric.py`

## 判据

把 4 个 N-取代基看作多重集 M；「分配」= M 分成两臂的方式（由命名隐含：N,N-di-X-N′,N′-di-Y ⇒ 臂1={X×2}，臂2={Y×2}）。

| 配体 | 多重集 M | 臂1 | 臂2 | ΔC | 两臂种类相同 | 两臂等价 | 总 C | D 序位 |
|---|---|---|---|---|---|---|---|---|
| TODGA | octyl×4 | octyl | octyl | 0 | 是 | YES | 32 | 1 |
| D²DHDGA | decyl×2;hexyl×2 | decyl | hexyl | 4 | 否 | NO | 32 | 2 |
| DEHDODGA | 2-ethylhexyl×2;octyl×2 | 2-ethylhexyl | octyl | 0 | 否 | NO | 32 | 3 |
| TEHDGA | 2-ethylhexyl×4 | 2-ethylhexyl | 2-ethylhexyl | 0 | 是 | YES | 32 | 5 |

## ★ 两个可分离的维度

- **维度 1「两臂是否等价」**：TODGA / TEHDGA ≡ 等价；D²DHDGA / DEHDODGA ≡ 不等价
- **维度 2「等价的两臂用哪种基团」**：TODGA（全正辛）vs TEHDGA（全 2-EH）

**★ DEHDODGA 是关键点**：两臂碳数相同（EH 与辛都是 C8）但种类不同⇒ 它把「分配」与「同臂内支化」**分离**了。

## ★ D 排序的二维解读

TODGA(等价,全辛) > D²DHDGA(不等价,癸/己) > DEHDODGA(不等价,EH/辛) > TEHDGA(等价,全EH)

- **「两臂等价」这一端**：TODGA ≫ TEHDGA ⇒ **同一分配方式下，位阻（支化）主导**
- **「两臂不等价」这一端**：D²DHDGA > DEHDODGA ⇒ **同一总组成下，两臂碳数差越大 D 越低**

**⇒ 该组是真正的二维结构-性能关系，可用于分解 H01 的「分配」与「身份」两个维度；但它是 **Am(III) 的 D**（非 SF、非全镧系），故**只能作方向性参照，不能与本项目的 SF_Lu/La 定量合并**。
