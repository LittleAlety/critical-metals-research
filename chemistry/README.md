# chemistry/ 工作规范

## 转抄前核验关卡（强制）

从 `knowledge/`、早期笔记、或其他任何非交付来源，向本目录（或任何交付目录）转抄以下三类内容前，**必须**先在 `references/REFERENCES.md` 中定位对应条目并逐字核对，在文件内记录核对人与日期：

1. **配体名 / 萃取剂商品名**（如 Cyanex 272、D2EHPA、P507、TODGA…）
2. **论文结论**（尤其选择性、R²、容量、条件范围）
3. **数据集规模数字**（记录数、配体数、来源数）

未核对的必须标 `ABSTRACT_ONLY` 或 `待复核`，**不得写成事实**，不得进入正式结论。

## 由来

2026-11-27 ~ 28 的 R10 误述传播事故（BTP/BEP → 实为 Cyanex 272 + D2EHPA）：
- 种子错误写于 `knowledge/06-coordination-hydration.md:11`（早于 literature 核验），
- 被 CHEM-01 交付物 `notes/speciation_map.md:46,50` 原样转抄，
- 根因即缺少上述关卡。详见 `notes/r10_correction_audit.md`。

## 检索工具铁则

本仓库所有 grep / glob 复核用 `**/*.md` 递归模式。`*.md` 顶层模式会漏掉子目录（`knowledge/`、`chemistry/notes/`、`theory/` 等 13 个目录），2026-11-27 的清理事故即由此产生。

## 目录内容

- `notes/speciation_map.md` — 金属对物种平衡图（t4 交付物）
- `notes/formula_readiness.md` — 公式就绪度矩阵（t4 交付物）
- `notes/r10_correction_audit.md` — R10 配体误述更正审计（CHEM-02）