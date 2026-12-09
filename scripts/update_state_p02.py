import pathlib
p = pathlib.Path(r"F:/偷偷做点东西/Critical-Metals-Research-v0.2/PROJECT_STATE.md")
s = p.read_text(encoding="utf-8")
s = s.replace(
    "- Status: **P00 完成（COMPLETE_WITH_CAVEAT）；P01 完成（PASS-WITH-CAVEAT）；下一步 P02**",
    "- Status: **P00 COMPLETE_WITH_CAVEAT / P01 PASS-WITH-CAVEAT / P02 完成但 frozen=false / 下一步 P03**",
)
s = s.replace(
    "| P02 体系选择 | ⏳ 待解锁 | — | 依赖 P01 |",
    "| **P02** 体系选择 | ⚠ **frozen=false** | 12 变体敏感性分析完成；Nd/Dy 全变体前3；**两项验收未达标** | 缺温度/相比列；无阳性对照 |",
)
s = s.replace(
    "| P03 数据规范 | ⏳ 待解锁 | — | 依赖 P02 |",
    "| **P03** 数据规范 | 🔄 下一步 | — | Schema 设计不依赖体系冻结 |",
)

idx = s.find("## 下一步")
if idx > 0:
    s = s[:idx] + """## P02 结论（frozen = false）

**主体系候选：Nd/Dy** —— 六项评分 4.664（第 1），且在 **12 个权重变体全部稳居前 3**（唯一做到的对）。
78 个配对、26 个独立 ref，D01 与 R06 的 Δ 中位同号（−0.93 / −0.22）。

**但两项验收未达标，故 frozen=false：**

1. **关键条件覆盖率 < 80%** —— D01/MARIS 结构性缺失温度列与相比列（不是遗漏）；
   稀释剂两源均只有密度/logP 等代理
2. **无阳性对照** —— R06 全为酰胺类，ΔlogD 中位普遍 |Δ|<0.3，缺 α≥10 的易分体系

**两个 blocker 都不是靠再分析能解决的，需要新数据或新数据源。**

## 下一步：P03 数据规范

P03 不依赖 P02 的冻结结果——它设计的是**数据结构**，与选哪个体系无关。

P03 硬要求：

- 七表 Schema（Source / Experiment / Ligand / Metal / Condition / Measurement / Evidence）
- A–E 五级来源等级
- **`separation_factor` 只能由同一 `condition_id` 的两个 measurement 构造**，并写一个「故意违规应被拒绝」的测试
- 3 个真实数据点的端到端录入测试（A 级、B 级、C 级或含删失各一）
- `raw/` 零修改（用哈希证明）
"""
p.write_text(s, encoding="utf-8")
print("PROJECT_STATE 已更新")
