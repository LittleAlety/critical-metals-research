# U057 判定的修正：`NOT_TESTABLE` → `APPROXIMATELY_TESTABLE`

**生成**：Lead，2026-12-08
**依据**：`scripts/u054/u054_ratio_test.py` → `outputs/u054/U054_CROSSOVER_RESOLUTION.md`
**触发**：Agent 7 复核发现「Agent 5 的 `NOT_TESTABLE` 与自身 Type ② 数据矛盾」

---

## 一、U057 的原始结论与理由

| 项 | 内容 |
|---|---|
| 结论 | `testability: "NOT_TESTABLE"` |
| 理由 | `type_1_found: false` —— 0 个数据集含**金属进料浓度扰动**（Type ①） |
| 自身数据 | `type_2_found: true`，且 `supports_multi_state_test: "approximate_only"` |

**★ 矛盾点**：U057 自己承认 Type ② 数据「近似可用」，却在 `summary` 里给出
`can_support_multi_state_test: false` 和 `NOT_TESTABLE`。**这是把
「最强检验不可做」等同于「任何检验都不可做」。**

---

## 二、为什么 `NOT_TESTABLE` 过强

U054 的比值检验（`U054_CROSSOVER_RESOLUTION.md` §4）表明：

```
R_i = (∂lnD_i/∂lnL_T) / (∂lnD_i/∂lnH_T)
```

- **M1（rank 1）**：`R_i = A/B` ⇒ **与金属 i 无关**（实测相对差 **6.1e−11**）
- **M2（rank 2）**：`R_i = ν_i A/(ν_i B + m_i)` ⇒ **随金属变**（实测相对差 **1.9e−1**）

**★ 关键**：这个检验只需要**两个扰动方向**，**不需要 Type ①**。

| 需要什么 | 1970 三元系数据（OSTI 4102449）是否有 |
|---|---|
| 方向 1：组成变化 | ✓ Type ②（固定总浓度 0.64 M，摩尔分数 x_Sm/(x_Sm+x_Nd) 0.1→0.9）|
| 方向 2：酸度变化 | ✓ **酸度 0.35–0.9 M 是变量** |
| 每个金属的 D | ✓ 可由 Y_T 反推 |
| 金属数 ≥ 3 | ✗ **仅 2（Sm/Nd）⇒ R 只有 2 个值** |

**⇒ 判据在数学上可算，但统计功效极低。**

---

## 三、修正后的分级

| 旧 | 新 |
|---|---|
| `NOT_TESTABLE` | **`APPROXIMATELY_TESTABLE`** |

**定义**：**判据可算，但功效不足以定论。**

**★ 为什么不是 `SUPPORTED`**：
1. Type ② 的组成扰动同时改变金属间竞争，**不纯是单一通道**；
2. 只有 2 个金属 ⇒ `R_i` 只有 2 个值 ⇒ 无法区分「相同」与「偶然接近」；
3. 1970 年代的 D 值精度约 5–10% ⇒ `lnD` 误差 0.05–0.1，而 M1/M2 的 R 差异是
   0.19 ⇒ **信噪比约 2–4，勉强可分但不足以定论**。

**★ 为什么不是 `NOT_TESTABLE`**：
判据**确实可算**——两个扰动方向都在数据里。把「功效不足」写成「不可检验」
是**低估了现有数据**。

---

## 四、这对 UT07 意味着什么

| 项 | 状态 |
|---|---|
| UT07（rank-1 假设检验）| **从 `NOT_TESTED` 改为 `APPROXIMATELY_TESTABLE`** |
| 是否可下结论 | **否**——可做初步检验，结论只能是 `UNCERTAIN` |
| 是否需要新实验 | **是**——U056 已提出 `PROPOSED` 方案（27 条件，预期秩 6）|

**⇒ 完整的分级链**：

```
NOT_TESTABLE  ──(比值检验可用)──>  APPROXIMATELY_TESTABLE
                                          │
                                          ├─ 若做了且功效够 ──> SUPPORTED / REFUTED
                                          └─ 若做了但功效不足 ──> UNCERTAIN  ← 当前位置
```

---

## 五、方法论教训

**U057 的错误类型是「把最强检验的门槛当成检验的门槛」。**

- Type ① 检验（金属进料扰动）确实是**最干净**的——它直接隔离单金属响应；
- 但**不是唯一**的——比值检验用两个非 Type ① 方向也能区分 M1/M2；
- **⇒ 「最强检验不可做」≠「不可检验」。**

**★ 可操作的检查**：**在写 `NOT_TESTABLE` 之前，先问
「是否存在【替代判据】只需要现有数据就能算？」**

**⇒ 与 U054 的教训同族**：
- U054：把「一个模型的特征」当成「独有特征」（crossover 两模型都有）；
- U057：把「一种检验不可做」当成「全都不可做」。

**两者都是「把必要条件当成充分条件」的变体。**

---

## 六、对 U057 其他结论的影响

**不受影响的部分**：

| 结论 | 状态 |
|---|---|
| 1970 论文是 Type ②（非 Type ①）| ✅ 成立 |
| Liu2022 / Flores2022 / Mowafy2014 / DiazGomez2023 是 Type ⑤ | ✅ 成立 |
| Mowafy2014 的 `feed_mM` 只有唯一值 5 | ✅ 成立 |
| 0 个数据集含 Type ① | ✅ 成立 |

**受影响的部分**：

| 结论 | 变化 |
|---|---|
| `testability: NOT_TESTABLE` | → `APPROXIMATELY_TESTABLE` |
| `can_support_multi_state_test: false` | → `"approximate_only"`（与自身 `type_2` 字段一致）|
| `UT07 remains NOT_TESTED` | → `APPROXIMATELY_TESTABLE`（尚未做，但可做）|
