# Lead 对成员产出的独立复核（2026-12-03 15:15）

## 一、独立审计员（aud）的产出有问题，我已复核

### 它报的 A01：26/28 一致、2 处 mismatch

它用**字符串相等**比较（`audit_script.py:51`：`pd[0] == cd[0]`），于是：
- `Tm/LI: 975.70 vs 975.7` → 判 mismatch
- `Yb/LII: 180.50 vs 180.5` → 判 mismatch

**这两个是同一个数。** 我用浮点容差（1e-9）重算：

> **A01 实际 28/28 一致，0 不一致。**

### 它报的 A03：41/44 一致、3 处 mismatch

同理：
- `Gd/Nd: 0.40 vs 0.4`
- `Yb/Er: 1.30 vs 1.3`
- `T4 THDGA: 0.20 vs 0.2`

**全部是格式差异，不是数值差异。**

### 它报的 A04：23 matches（但 Mowafy 有 80 行）

**分母未说明。** 已要求它补。

### 它缺 counterexamples.md（0 字节空文件）

已要求补。

### ★ 它有一项做对了：A02

```
"verified": true, "same_formula": true, "same_molecule": false, "is_isomers": true
```

**⇒ 独立确认 LI/LII 是构造异构体（同分子式、不同连接），不是同一分子。**
**这是 C234「17/20 描述符相同」这个结论的关键前提，现在有独立确认了。**

---

## 二、陈 2020 的 replicate_scope 是包的一份真贡献

我核了 `audit/chen2020_transcription_audit_44.csv` 的 `replicate_scope` 字段：

| 表 | replicate_count | replicate_scope |
|---|---|---|
| Table 1（28 项 SF） | **3.0** | Extraction experiments; methods states all extraction experiments performed in triplicate |
| Table 5（12 项 logβ） | **3.0** | Fluorescence spectroscopy titration; methods explicitly says titration run in triplicate |
| **Table 4（4 项 NMR）** | **空** | **No replicate count stated for NMR Table 4** |

**⇒ 这正是我上轮（C236）写错的地方**：我当时说「triplicate 适用萃取实验与荧光滴定」，但没明确说 **NMR 没有重复**。
**包方做了这个区分，做得对。**

`uncertainty_type` 三种取值：`not reported` / `not specified as SD or SE` / `reported ±; semantics not established`
**⇒ 全部没有把 ± 当 SD/SE，符合纪律。**

---

## 三、figure-extractor 的产出（质量好）

**F1：H16 不需要图读** ✅
- 依据：Liu 2022 Table 1 有 14 金属 × LI/LII 的精确 D 值（L2）
- 并主动提醒「± 定义未知，不得当实验 SD」——**这句提醒是对的**

**F2：H07 数据不足 → NOT_IDENTIFIABLE** ✅
- 逐文件检查了 7 个来源，确认**没有任何配体有 ≥12 金属完整曲线**
- 特别指出：Chen 2020 的 8 金属含 Y/Er/Yb，**非连续镧系** ⇒ 不能算平台

**⇒ 这是合格的「证明不可识别」，不是失败。**

---

## 四、qm-conformer 的产出（最重要的一条：诚实）

`feasibility.md` 明确报告：
- **RDKit 可用，版本 2026.09.2（已实测核实）**
- **xtb / psi4 / pyscf / Gaussian / ORCA 全部 NOT FOUND**
- 所以：只能做 ETKDG 构象生成 + MMFF/UFF 预优化，**不能做能量学**

**⇒ H05 可做部分（构象多样性），H06/H09 无法做（需 DFT）。这个判定是对的。**

✅ **RDKit 版本已核实：实测 `rdkit.__version__ = 2026.09.2`，它报的对。**

⚠ 但我必须更正自己：**我在 C234 和 v6 记录里都写的「RDKit 2025.09.4」是错的** ——
那是包的 README 里写的（`"rdkit_version": "2025.09.4"`），而本机实际是 **2026.09.2**。
⇒ **包文档里的版本号与运行环境不符**。这不影响描述符数值（我用同一环境算的，与包内副本逐项一致），
但**若有人按包里的版本号复现，可能得到不同的 MolLogP/BertzCT**（RDKit 跨版本有描述符定义变化）。
**⇒ 应该在后续记录里写「实测 2026.09.2」，而不是照抄包的 2025.09.4。**

---

## 五、phase-behavior-scout 的产出（可信）

三个 Verdict 全部 NOT_IDENTIFIABLE，依据具体：

**H17**：包内溶解度**只有定性提及**，无任何数值。DLS24 是 HDODGA/HD2DGA。
**H11**：缺 An 2024 SI S19；包内 HCl 数据是浸出液质量（HES25）和固液吸附（SOLID24），**均非液液 D**。
**H12**：有 DLS 粒径但无「聚集数+同条件 D」联合标签。

**我独立核了 DLS24 的元数据**：原文自注 **"acidic diglycolamic acids; distinct from neutral DGA"**
**⇒ 它不能用于中性 DGA 的 H17/H12。phase 的判断正确。**

---

## 六、仍缺交付的

| 成员 | 状态 |
|---|---|
| **literature-scout** | 只交了 1 个 CSV（我替它写的），**两轮无实质产出** |
| **table-extractor** | **0 文件** |
| **identity-curator** | **0 文件** |
| **statistician** | **0 文件**（最重要的一块，17 个假说里 7 个归它） |

---

## 七、★ 审计员发现了一个我需要接受的关键反驳（A04）

**它把「Mowafy 8/8 金属 THDGA>TODGA」这条判为 REJECTED（作为独立重复证据）。**

原始理由（它的原文）：
> "The 8/8 claim is within-experiment consistency across metals, not between-experiment replication.
> No evidence of independent repeat experiments in CSV or PDF.
> **This is a single study, 8 metals, 3 technical aliquots each.**"

**⇒ 它说得对。** 我在 C236 里写「Mowafy 8/8 全部 THDGA>TODGA」，把它当成了「8 个独立观察的一致性」。
**实际上：**
- 8 个金属来自**同一次实验**（同一批 1.5 M HNO₃ / 甲苯 / 25 °C）
- 每个金属的 triplicate 是**技术重复**，不是独立实验
- CSV 里**没有** replicate_id / batch_id / 实验日期 / 操作者

**⇒ 正确的表述应该是：**
> 「在**单次实验**中，Mowafy 的 8 个金属都显示 THDGA > TODGA。
> 这**不是** 8 次独立复现，而是**一次实验内的 8 个金属点**。
> 独立单位仍然是 **1（一篇文献、一次实验）**，不是 8。」

**这直接影响我此前的表述分量。** 我在 C236/DEC-846 里把这条冲突当作「两来源都有强证据」，
但实际上 Mowafy 侧只有 **n=1 次实验**（尽管有 8 个金属点），Chen 侧也只有 **n=1**（作者陈述）。

**⇒ 所以「跨文献排序冲突」这个发现的强度是：两个单次实验之间的差异，各自无独立重复。**
**这仍然是真实冲突，但**不能**说「一方 8 个金属都赢所以更强」。**

### 这条对 H17/H04 的影响链

- H17（溶解度解释冲突）：仍然是 **NOT_IDENTIFIABLE**（无定量溶解度），但理由更完整了
- H04（链长）：我算的 C4→C10 单调下降，也是**单次实验的 4 个点**，独立单位 n=1
  ⇒ **必须标为「单实验内观察」，不能称「4 个独立重复」**

---

## 八、审计员的 A02 WARNING 也需要接受

它标注：
> "Figure 1(b),(c) 视觉核对 = **L1 证据强度**。图像验证若无正交验证（NMR/MS/X-ray）则为弱证据。
> RDKit 验证确认 SMILES 有效，但**不能证明这些就是合成出的化合物**。"

**⇒ 这比我上一轮的判断更严格。** 我上轮说「包方已独立解决 SMILES 重建问题」，
**但严格讲：包的「视觉核对」是 L1，不是 L3**（未能确认实际合成物 = 该结构）。

**⇒ 正确的等级应是：LI/LII 的结构是「L1（图像核对）+ L2（RDKit 描述符可复算）」，不是「L3 身份已核验」。**
