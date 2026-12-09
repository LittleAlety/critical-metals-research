# U061 计算预检

**生成**：`scripts/u061/u061_lead_fallback_files.py`

---

## 可用性检查

| 项 | 状态 |
|---|---|
| Python + numpy + scipy | ✅ 可用 |
| pymupdf | ✅ 可用 |
| ORCA / Gaussian / VASP | ❌ **未确认** |
| WHU-HPC 连接 | ❌ **未验证** |
| 软件许可 | ❌ **未确认** |

## 判定

**⇒ `HPC_AVAILABILITY` = `NOT_VERIFIED`**

按协议「先检查连接、目录、版本、调度、配额和已有作业」，这些一项都没做。
**⇒ 不提交任何生产作业。**

## 若将来要算：最小试点

| 项 | 内容 |
|---|---|
| 体系 | La³⁺、Lu³⁺ 与一个 DGA 配体 |
| 方法 | B3LYP/def2-SVP 预优化 → M06-2X/def2-TZVP 单点 |
| 溶剂 | SMD（n-dodecane）|
| 检查 | SCF 收敛、无虚频、自旋、ECP、相对论 |
| 成本 | 每体系约 16–20 CPU 小时 |
| **前提** | **先确认授权与配额，经 Lead 批准** |
