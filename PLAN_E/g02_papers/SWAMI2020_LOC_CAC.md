# Swami 2020 Table 2：LOC / CAC 定量数据

**出处**：K.R. Swami et al., *J. Mol. Struct.* 2020, DOI `10.1016/j.molstruc.2020.128795`，Table 2（印刷 p.12 / PDF p.14）
**读取方式**：office_render 200 dpi 渲染后逐格读取**印刷表格** ⇒ **L2**
**体系**：0.2 M 对称 DGA / n-烷烃，萃取 **HNO₃**（非镧系）

## 表

| 稀释剂 | 配体 | 配体 C | LOC /M | CAC /M | 三相起始 [HNO₃] |
|---|---|---|---|---|---|
| n-octane | THDGA | 6 | 0.13 | 2.20 | 3 M |
| n-octane | TODGA | 8 | 0.50 | 7.80 | 9 M |
| n-octane | TDDGA | 10 | — | — | 16 M 无三相 |
| n-octane | TDdDGA | 12 | — | — | 16 M 无三相 |
| n-decane | THDGA | 6 | 0.11 | 1.25 | 2 M |
| n-decane | TODGA | 8 | 0.43 | 6.50 | 7 M |
| n-decane | TDDGA | 10 | — | — | 16 M 无三相 |
| n-decane | TDdDGA | 12 | — | — | 16 M 无三相 |
| n-dodecane | THDGA | 6 | 0.08 | 1.30 | 2 M |
| n-dodecane | TODGA | 8 | 0.29 | 4.40 | 5 M |
| n-dodecane | TDDGA | 10 | — | — | 16 M 无三相 |
| n-dodecane | TDdDGA | 12 | — | — | 16 M 无三相 |
| n-tetradecane | THDGA | 6 | 0.07 | 1.20 | 2 M |
| n-tetradecane | TODGA | 8 | 0.21 | 3.10 | 4 M |
| n-tetradecane | TDDGA | 10 | 0.62 | 12.70 | 14 M |
| n-tetradecane | TDdDGA | 12 | — | — | 16 M 无三相 |

## 三条定量规律

1. **稀释剂链长↑ ⇒ LOC、CAC 单调下降**（同配体内）
   - THDGA：LOC 0.13→0.11→0.08→0.07；CAC 2.2→1.25→1.3→1.2
   - TODGA：LOC 0.50→0.43→0.29→0.21（**2.38×**）；CAC 7.8→6.5→4.4→3.1（**2.52×**）
2. **配体链长↑ ⇒ LOC、CAC 单调上升**（同稀释剂内） ⇒ 链越长越能承载硝酸，越不易三相
3. **★ 非单调**：TDDGA 在 n-octane/decane/dodecane 均「16 M 无三相」，却在 n-tetradecane 中 CAC=12.7 M、三相起始 14 M ⇒ **长稀释剂 + 中等链长配体反而最稳定**

## 对本项目的意义

| 假说 | 作用 | 判定 |
|---|---|---|
| **H17** | 提供此前空白的**定量溶解度指标 LOC/CAC**（16 行） | 维持 NOT_IDENTIFIABLE（硝酸体系 + 无 LI/LII），但从「无数据」升级为「有指标与参照表」 |
| **H14** | 提供**「本文来源的三相数据」**（16 行，含 4 处有据的「无三相」） | 维持 NOT_IDENTIFIABLE；**本项目的缺口被精确定位为「缺镧系的三相数据」** |
| **H12** | 出现非单调现象 | 维持 NOT_IDENTIFIABLE（硝酸体系，仅机制类比） |

---

*产物：`swami2020_table2_LOC_CAC.csv`*
