# U2.1.1 §3.3：文献索引字段拆分

**生成**：`scripts/pe_g257_u2111_lit_index.py`
**新索引**：`outputs/u2111/UPDATED_LITERATURE_LOCAL_INDEX.csv`（52 行 × 13 列）

**★ 旧索引 `PLAN_U_2_0/week6/LITERATURE_LOCAL_INDEX.csv` **保留不删**。**

---

## 一、核心原则：五个状态字段【互不派生】

**§3.3 明确要求：「不要把文件是否在仓库中、能否获取、是否允许重新分发混成一个字段。」**

| 字段 | 回答的问题 | 取值 |
|---|---|---|
| `repository_status` | 文件**在不在版本控制内**？ | IN_REPO / IN_REPO_COPYRIGHT_RISK / EXTERNAL_ONLY |
| `access_status` | 我**能不能拿到**它？ | OBTAINED / UNKNOWN |
| `redistribution_status` | 我**有没有权再分发**它？ | **PROHIBITED（默认）** / ALLOWED:许可证 |
| `retrieval_status` | 通过**什么途径**拿到的？ | OBTAINED_LOCAL / UNKNOWN |
| `duplicate_group` | 是否为**重复文件**？ | DUP_BY_SHA256:N |
| `manual_review_required` | 是否**需人工判断**？ | YES:原因 / NO |

**★★⇒ 关键验证**：**仓库内有 14 个 PDF，其 `redistribution_status` 取值为 ['ALLOWED:CC-BY-3.0', 'PROHIBITED']** —— **不全是 ALLOWED，证明两字段确实互不派生。**

## 二、★★★ `redistribution_status` 默认 PROHIBITED 的理由

**绝大多数文献是订阅内容。** **「能下载」不等于「能分发」** —— **Sci-Hub 获取的 PDF 尤其不能入库分发（PLAN U 3.0 §3.3 明确禁止）。**

**仅在以下情况标 ALLOWED：**

- `10.1039/d2nj05663a*` → **CC-BY-3.0**
- `10.2172/*` → **US-GOV-OPEN**
- `10.31274/*` → **CLOSED**

**★ 其余全部 PROHIBITED，需人工按期刊政策覆盖。**

## 三、哈希从「前 16 位前缀」升级为「全文件 SHA256」

**旧索引只有 `sha256_first16` —— 不足以校验完整性，也无法可靠判重。****新索引用全文件哈希，重复检测【按哈希而非按 DOI】。**

## 四、统计

| 项 | 值 |
|---|---|
| PDF 总数 | **52** |
| 重复组（按 SHA256） | **9** |
| 需人工复核 | **21**（40.4%）|
| DOI 未解析 | 17 |

## 五、★★ 一个必须上报的合规发现

**`repository_status = IN_REPO_COPYRIGHT_RISK` 的条目：2 个**

**这些是【在仓库里但按 §3.3 不应分发】的 PDF**（远端 `/scihub` 下的第三方文献）。

**⇒ 这不是我能单方面删除的决定**（涉及仓库历史与已发布内容），**需用户判断**。已列入 `manual_review_required`。
