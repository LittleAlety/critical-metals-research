# U2.1.1 独立验收报告

## 一、四个数字

| 项 | 我算出的值 | Lead 报告值 | 一致? |
|---|---|---|---|
| DEC 唯一编号数 | **1415** | 1410 | **不一致** |
| DEC 最大编号 | **1414** | 1410 | **不一致** |
| 台账条目数 | **895** | 885 | **不一致** |
| MANIFEST 行数 | **2635** | 2632 | **不一致** |

**结论**：四个数字全部不匹配。差异分别为 +5、+4、+10、+3。

---

## 二、MANIFEST 旧值核实

- **changes 条数**：4 条（符合）
- **每条是否有 old_sha256 与 new_sha256**：是，且两者不同（符合）
- **关键验证**：
  - `PROJECT_STATE.md` 实际 SHA256：`976df789a6ca47d1da36c9337a4f20ebe02fdd110f8dc3c60713ebe1605b8be3`
  - MANIFEST_REVISION_LOG 声称的 new_sha256：`4a756db146b90f18d01d9a97ba3142f811c3ca926f541607fe0108bec3638b67`
  - **实际哈希 ≠ 日志记录的新哈希** ❌

**结论**：旧值确实保留，但日志中的 new_sha256 与文件实际哈希不符，存在数据完整性问题。

---

## 三、对 DGDGA2020 判定的独立意见

**选择**：(a) **DEPENDENT**

**理由**：
1. **作者重叠**：DGDGA2020（Liu et al. 2020）与 Liu2022（Liu et al. 2022）共有 **8 位完全相同作者**：Yaoyang Liu、Chuang Zhao、Zhibin Liu、Yu Zhou、Caishan Jiao、Meng Zhang、Yang Gao、Hui He。
2. **机构一致**：两文第一单位均为 Harbin Engineering University。
3. **主题连续性**：均为 DGA 类萃取剂对镧系元素的萃取行为研究，Liu2022 明确引用并延续 DGDGA2020 的工作（文中多次提及 "previous studies"）。

仅凭"8 位共同作者 + 同机构"这一信号，足以判定为 **DEPENDENT**。UNCERTAIN 过于保守，该信号强度已达到依赖来源的阈值。

---

## 四、总体判定

**FAIL**

原因：
1. 四个统计数字全部与 Lead 报告不符；
2. MANIFEST_REVISION_LOG 中的哈希值与实际文件哈希不匹配，存在潜在的数据完整性问题；
3. DGDGA2020 应判为 DEPENDENT 而非 UNCERTAIN。

---

## 五、其他发现

- DEC 唯一编号数（1415）与最大编号（1414）相差 1，暗示可能存在 DEC-0 或编号跳跃。
- 台账条目数差异达 10 条，建议重新核对 EVIDENCE_LEDGER.md 的条目统计口径。
