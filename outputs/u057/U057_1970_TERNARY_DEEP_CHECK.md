# U057 深度核查：1970 年三元体系（OSTI 4102449）

**核查人**：Agent 5 (t28)  
**日期**：2026-12-08  
**来源**：`scihub/osti_4102449_1970_ternary.pdf` (3,752,649 字节, 133 页)  
**状态**：已逐页核查实验部分

---

## 一、论文基本信息

| 字段 | 值 |
|---|---|
| 标题 | Prediction of Equilibrium Data for the Solvent Extraction of Di-(2-ethylhexyl) Phosphoric Acid in Amsco |
| 作者 | Iowa State University (IS-T-412) |
| 年份 | 1970 |
| 配体 | 1 M D2EHPA |
| 稀释剂 | Amsco Odorless Mineral Spirits |
| 金属 | Sm, Nd, Ce（三元）；Ce（单组分）；Sm-Nd（二元） |

---

## 二、实验设计核查

### 2.1 总浓度是否固定？

**✅ 确认固定。**

原文（Abstract，逐字摘录）：
> 「The data for the binary salt system were obtained at total aqueous lanthanide concentrations of **~0.64 M and ~0.11 M** over a wide range of acidities and mole fraction of Sm in the aqueous phase. The ternary salt system was studied at a total aqueous metal concentration of **~0.64 M** over a wide range of acidities...」

原文（第22页，逐字摘录）：
> 「The total aqueous lanthanide concentration, XT, was **kept constant** and the mole fraction of samarium was varied from **0.1 to 0.9**. The aqueous acidity was also varied from **0.35 M to 0.9 M**。」

### 2.2 变的是什么？

**✅ 摩尔分数，不是绝对浓度。**

- 二元体系：变 xSm/XT（0 → 1.0）
- 三元体系：变 xCe（cerium 含量）和 xSm/(xSm+xNd)（cerium-free 基准）

### 2.3 酸度是变量还是固定？

**❌ 酸度是变量**（0.35–0.9 M），不是固定参数。

但每张表内酸度是恒定参数，可在固定酸度下做组成扫描。

### 2.4 测的是 D 还是 Y_T？

**⚠ 测的是有机相总浓度 Y_T 和分离因子 β，不是逐金属 D 矩阵。**

- Table 2/3：报告有机相 Total RE, Sm, Nd 浓度 + β_Sm,Nd
- Table 8/9：报告有机相 Total RE + 各金属浓度 + 分离因子
- Table 10-12：报告交互效应 ΔY_T, ΔY_Sm, ΔY_Nd, ΔY_Ce

**D 值可通过 y_M / x_M 反推**（已知 O:A = 1:1），但原文并未直接报告 D 矩阵。

### 2.5 每个组成点是否测了全部 3 个金属？

**✅ 是。**

- Table 2/3（二元 Sm-Nd）：每点都测 Sm 和 Nd
- Table 8/9（三元）：每点都测 Sm, Nd, Ce
- Table 10-12（交互效应）：给出 ΔY_Sm, ΔY_Nd, ΔY_Ce

---

## 三、扰动类型判定

| 类型 | 描述 | 是否匹配 |
|---|---|---|
| ① 金属进料浓度变化 | 改 C_{j,0}，测全部金属 D | ❌ |
| ② 金属组成变化（总浓度固定） | 改摩尔分数，其他金属反向变化 | **✅ 匹配** |
| ③ 配体浓度变化 | 只给单个金属的 l 依赖 | ❌ |
| ④ 酸度变化 | 只给 pH 依赖 | ❌（酸度是伴随变量） |
| ⑤ 换配体/换研究 | 完全不是扰动 | ❌ |

**⇒ 该体系属于 Type ②（金属组成变化，总浓度固定）。**

---

## 四、对多状态检验的影响

### 4.1 优点

| 优势 | 说明 |
|---|---|
| 三元体系 | Sm/Nd/Ce 三金属共存 |
| 2 个独立组成变量 | xCe 和 xSm/(xSm+xNd) 独立可调 |
| 逐金属测量 | Sm, Nd, Ce 各自有有机相浓度 |
| 交互效应数据 | Table 10-12 直接给出 ΔY_T, ΔY_Sm, ΔY_Nd, ΔY_Ce |

### 4.2 缺陷

| 缺陷 | 说明 |
|---|---|
| 非 Type ① | 总浓度固定 ⇒ 改 Sm 时 Nd 必然反向变化 |
| 酸度是变量 | 需在固定酸度下筛选数据子集 |
| 测 Y_T 而非 D | 需额外假设 O:A=1:1 才能反推 D |
| 1970 年方法 | 不确定度报告不完整（无重复实验统计） |

### 4.3 能否做 rank ≤ 1 检验？

**⚠ 可做近似检验，但不是 UT07 定义的 J_ij。**

- 2×2 Jacobian 可由 2 个独立组成方向确定
- Table 10-12 的交互效应 ΔY_M 几乎就是响应矩阵的原始形式
- 但：①变量是 Y_T 而非 D，②总浓度约束引入耦合，③需从 Y_T 反推 D

---

## 五、结论

**该体系是 Type ② 扰动（组成变化），不是 Type ①（进料浓度变化）。**

- 它是**迄今最接近多金属耦合检验的数据集**
- 但它**不满足 UT07 的「单一金属扰动、其他固定」定义**
- **UT07 仍为 NOT_TESTED**，但依据从「找不到数据」变为「有近似数据，但设计偏离定义」

---

## 六、引用原文证据

| 页面 | 原文摘录 |
|---|---|
| Abstract | 「total aqueous lanthanide concentrations of ~0.64 M... mole fraction of Sm in the aqueous phase」 |
| p22 | 「The total aqueous lanthanide concentration, XT, was kept constant and the mole fraction of samarium was varied from 0.1 to 0.9」 |
| p43 | Table 3: 二元 Sm-Nd 体系，固定 XT，变 xSm/XT |
| p65 | Table 8: 三元体系，XT~0.64M，xSm/(xSm+xNd)~0.9 |
| p75 | Table 10-12: Sm-Nd-Ce 交互效应 |
