import pathlib
p = pathlib.Path(r"F:/偷偷做点东西/Critical-Metals-Research-v0.2/PROJECT_STATE.md")
s = p.read_text(encoding="utf-8")
s = s.replace(
    "- Status: **P00 COMPLETE_WITH_CAVEAT / P01 PASS-WITH-CAVEAT / P02 完成但 frozen=false / 下一步 P03**",
    "- Status: **P00–P03 全部完成；收口三件套已产出；等待人工审核后再决定是否进入 P04**",
)
s = s.replace(
    "| **P03** 数据规范 | 🔄 下一步 | — | Schema 设计不依赖体系冻结 |",
    "| **P03** 数据规范 | ✅ **PASS** | 七表 Schema + 五条硬约束 + 6/6 测试通过 + raw 零修改 | 过程中发现并修正 SF 自配对缺陷 |",
)
idx = s.find("## 下一步")
if idx > 0:
    s = s[:idx] + """## 收口三件套（P00–P03）

| 文件 | 内容 |
|---|---|
| `outputs/PHASE_0_1_COMPLETION_REPORT.md` | 四阶段逐条结论 + 合计量 |
| `outputs/PHASE_0_1_RECOMMENDATION.md` | **必答 8 问全部作答** |
| `outputs/PHASE_0_1_BLOCKERS.md` | 7 个 blocker（4 硬 + 3 软）|

## 人工审核关口：需要你决定的四件事

1. **是否接受 P02 的 `frozen=false`**（缺温度/相比列、无阳性对照）就进 P04？
2. **是否先补阳性对照**（从 P01 的 206 篇 CORE 里筛 α≥10 的有机磷体系）？
3. **是否安装 rdkit/scipy/sklearn**（否则 P06/P07/P09 无法执行）？
4. **P03 的 Schema 是否够用**（已知缺陷：无时间序列、无多组分协同、无协方差位置）？

## P04 的前置条件（已具备）

- 51 篇可取全文的 CORE 文献（`outputs/p01/DEEP_REVIEW_EXTRACT.csv`）
- 206 篇有 DOI 的初筛池（`outputs/p01/P01_CORE_CANDIDATES.csv`）
- 七表 Schema + 五条校验（`outputs/p03/`）
- 两套可直接使用的数据（D01 CC BY 4.0、R06 开放获取）

## P04 的已知风险

- **D01 的 `source_ref` 是图号不是 DOI** ⇒ 逐篇追溯路径不通
- **R06 的配体无 SMILES** ⇒ 只能靠 RDKit 描述符反推
- **P03 Schema 不含时间序列** ⇒ D22 的 7 个时间点在 P04 无法录入
"""
p.write_text(s, encoding="utf-8")
print("PROJECT_STATE 已更新")
