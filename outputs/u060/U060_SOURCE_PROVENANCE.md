# U060 溯源审计：1970 资料（OSTI 4102449）

**生成**：`scripts/u060/u060_lead_source_provenance_audit.py`

---

## 〇、先记一个教训

**首次审计时，我用 `find` 搜索因 Windows 编码问题崩溃，据此误判「文件不存在」。**

**⇒ 「搜索工具失败」不等于「对象不存在」。**改用 `os.walk` + 直接路径检查后，文件立刻找到了。

这正是 PLAN U 3.2 要防的那类错误：**把工具的盲区当成世界的真相。**

## 一、文件确实存在（但在仓库外）

| 项 | 声称 | 核实 | 判定 |
|---|---|---|---|
| 路径 | `scihub/osti_4102449_1970_ternary.pdf` | `..\scihub\osti_4102449_1970_ternary.pdf` | **在上级目录** |
| 字节数 | 3752649 | 3752649 | ✅ 一致 |
| SHA256 | — | `3ed242642d951e8a95e3d018217104c25b722859e3141bd2b6794408a6d51a29` | 已记录 |
| 页数 | 133 | 133 | ✅ |

**⇒ 文件真实存在，U057 的声称不是伪造。**

## 二、逐字引用验证

| 引用 | 关键词 | 在原文中找到 |
|---|---|---|
| total aqueous lanthanide concentrations of ~ 0.64 M | `~0.64 M` | ✅ |
| The total aqueous lanthanide concentration | `kept constant` | ✅ |

**⇒ 判定：`VERIFIED`（2/2 命中）**

## 三、可复现性缺口

**文件在仓库外（`../scihub/`），因此不在 `MANIFEST.sha256` 与 `PLAN_U31_SHA256SUMS` 中。**

**⇒ 记录但不擅自移动**：可能涉及第三方版权，按 `DATA_AND_COMPUTE.md` 不公开分发无许可原文。

**⇒ 补救措施**：把 SHA256 写入 `outputs/u060/` 的溯源表，使后续复核者可确认「用的是同一份文件」。

## 四、对 G60 的影响

**原始资料可得 ⇒ G60 可以尝试解锁。**

U060 主任务（提取 Table 8/9、反推 D、秩检验）**不再 `BLOCKED_BY_DATA`**。
