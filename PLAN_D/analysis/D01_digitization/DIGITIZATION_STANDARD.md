# PLAN D 数字化标准（D01 前置）

- 阶段：PLAN D / D01
- 日期：2026-12-03
- 适用：Liu2020 Fig2、Liu2020 Fig3、Liu2022 Fig3、Liu2022 Fig4

---

## 一、铁律

1. **raw 永不修改**：`PLAN_D/raw/source_pdf/` 与 `original_pages/` 只读
2. **不得把数字化值标为「原文精确报告值」**：必须标 `source_type = digitized_from_figure`
3. **不得跨子图混数据**：每个 panel 独立标定、独立记录
4. **不得靠颜色猜曲线归属**：优先用图内印的拟合方程（Liu2020 Fig3、Liu2022 Fig4 有）
5. **不得平均两份独立数字化结果**：差异必须追溯到原因
6. **缺失用空，不用 0**

---

## 二、四张图的标定要点（已目视核对）

| 图 | PDF 页 | panel | X 轴 | Y 轴 | 特殊注意 |
|---|---|---|---|---|---|
| **Liu2020 Fig2** | p.3 | 1 | `[HNO3]` 线性 0–6.5 | `D_Ln` **对数** 0.01–2000 | y 对数标定 |
| **Liu2020 Fig3** | p.5 | 3 | `log[DMDODGA]` 线性 −2.2–−0.8 | `logD` 线性 | **图内有拟合方程** |
| **Liu2022 Fig3** | p.2 | 2 | `[HNO3]` 线性 0–6 | `D_Ln` **双 y 轴**（左 0–14 / 右 0–500）**线性** | **双轴 + 非线性对数 + 仅 LII** |
| **Liu2022 Fig4** | p.3 | 3 | `log[L]` 线性 −2.0–−0.8 | `logD` 线性 | **图内有拟合方程** |

### 2.1 三个必须先确认的陷阱

**(a) Liu2022 Fig3 是双 y 轴**
- 左轴 0–14（La/Ce/Pr/Nd 等轻稀土）
- 右轴 0–500（Ho/Er/Tm/Yb 等重稀土）
- **若用单一标定，会把两组数据混成一团**

**(b) Liu2022 Fig3 的 y 是线性，不是对数**
- 与 Liu2020 Fig2（y 对数）**不同**
- 不能套用同一套标定脚本

**(c) Liu2022 Fig3 与 Fig4 都只有 LII**
- 图注明确 `by LII`
- **⇒ 无法从这两张图得到 LI/LII 的酸度响应对照**
- LI 的酸度响应只在 Liu2020 Fig2（因 LI = DMDODGA）

---

## 三、两种数字化方法

### 方法 1：图内拟合方程重建（优先，适用 Liu2020 Fig3、Liu2022 Fig4）

**这两张图每个 panel 都印了 `y = a·x + b` 形式的拟合方程。**

**做法：**
1. 从图内逐字读出 a、b 与对应的金属名
2. 用已知的 x 轴刻度位置（原文报告的配体浓度）代入方程
3. 得到 logD 的「拟合线值」

**标注要求：**
- `source_type = reconstructed_from_printed_fit`
- `not_a_measured_point = TRUE`
- 必须注明「这是拟合线，不是原始标记点」

**优点**：精度远高于像素读数，且**斜率就是配位数 n**，可与 Table 1 交叉验证。
**缺点**：不是原始标记点，无法反映散点偏离。

### 方法 2：像素数字化（必需，适用 Liu2020 Fig2、Liu2022 Fig3）

**做法：**
1. 裁剪图区，记录像素尺寸
2. 定位坐标轴（框线）的像素位置
3. 建立 pixel → data 映射（对数轴须在对数空间标定）
4. 对每个标记点，记录其像素中心
5. 反算数据值

**标注要求：**
- `source_type = digitized_from_figure`
- `digitization_uncertainty` 必填（至少 ±半个标记直径）
- `calibration_report` 必填

---

## 四、记录字段（所有数字化 CSV 必须含）

| 字段 | 说明 |
|---|---|
| `fig_id` | 如 `Liu2020_Fig2` |
| `panel` | 子图编号（单 panel 填 `p1`） |
| `curve_label` | 原文图例中的金属名 |
| `curve_attribution_method` | `printed_legend` / `printed_fit_equation` / `color_guess`（**禁用**） |
| `x_pixel`, `y_pixel` | 原始像素坐标 |
| `x_value`, `y_value` | 标定后的数据值 |
| `x_axis_scale`, `y_axis_scale` | `linear` / `log` |
| `y_axis_side` | `left` / `right`（仅双轴图） |
| `digitization_uncertainty` | 读图误差估计 |
| `source_type` | `digitized_from_figure` / `reconstructed_from_printed_fit` |
| `not_a_measured_point` | TRUE/FALSE |
| `error_bar_lower`, `error_bar_upper` | 误差棒上下界（若有） |
| `error_bar_definition` | `SD` / `SE` / `CI` / `UNKNOWN`（**默认 UNKNOWN，禁止默认 SD**） |
| `extraction_method` | 方法描述 |
| `digitizer` | 成员标识 |

---

## 五、独立复核流程

1. **digitizer-A** 独立数字化 → `raw/independent_digitization/A/`
2. **digitizer-B** 独立数字化（**不看 A 的结果**）→ `raw/independent_digitization/B/`
3. **independent-auditor** 第三方：
   - 检查两者的坐标标定是否一致
   - 比较逐点差异
   - 追溯差异原因（标定 / 曲线归属 / 读数）
   - 形成审计记录
4. **Lead** 决定采用哪份或标记为 BLOCKED

**禁止**：把 A 与 B 平均来「消除差异」。

---

## 六、误差棒处理

**四张图的误差棒定义：**

| 图 | 原文说法 | 判定 |
|---|---|---|
| Liu2020 | "The error of the data obtained in the experiment is **within 5%**" | `UNKNOWN`（非 SD/SE，是「5% 以内」的笼统说法） |
| Liu2022 | Table 1 有 ± 但**未声明 SD/SE** | `UNKNOWN` |
| PM24（参考） | "**two standard deviations from triplicate**" | `SD×2`（这是唯一明确的） |

**⇒ 四张图的误差棒一律标 `UNKNOWN`，不得默认 SD。**

---

## 七、第一张图的验收标准（Lead 检查）

完成 **Liu2020 Fig2** 后，必须满足：

- [ ] 14 条曲线全部识别，归属有依据
- [ ] 坐标标定报告含：像素尺寸、轴框位置、映射公式、y 对数标定方式
- [ ] 每条曲线至少记录 6 个点（原文 x 轴 0–6 M，每 0.5–1 M 一个点）
- [ ] 误差棒上下界已记录，定义标 `UNKNOWN`
- [ ] 每个点可追溯到原图（含像素坐标）
- [ ] 与已知锚点交叉验证：**Liu2022 Table 1 的 LI 列 = Liu2020 在 3 M HNO3 的 D 值**
  - 这是**强验证**：若数字化在 3 M 处读出 La≈0.28、Lu≈1351，则标定正确
- [ ] 独立数字化差异报告

**⇒ 最后一项是本轮验收的关键：Liu2020 Fig2 在 3 M 处必须复现 Liu2022 Table 1 的 LI 列。**

---

## 八、禁止事项（重申）

| 禁止 | 理由 |
|---|---|
| 把数字化值写成「原文报告值」 | 精度不同 |
| 用颜色猜曲线 | Liu2020 Fig2 有 14 条线，颜色相近易错 |
| 跨 panel 合并 | 各 panel 标定不同 |
| 默认误差棒 = SD | 原文未定义 |
| 用 0 填充缺失 | 0 是有效值 |
| 平均两份独立结果 | 掩盖系统误差 |
