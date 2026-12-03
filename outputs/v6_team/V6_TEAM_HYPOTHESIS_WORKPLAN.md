# H01–H17 全部假说的分组与分工（Lead 制定 2026-12-03）

## 分组依据
按「需要什么能力」而非按编号分。三类：

### A 组：结构 → 选择性曲线（只需现有数据 + 统计）
H01 两端取代基均衡有利重稀土
H02 支化越近酰胺氮，重稀土选择性抑制越强
H03 亲脂性偏整体强度、位阻偏曲线形状
H04 正构链长存在最优区间（非单调）
H07 取代基移动选择性平台位置
H15 三种改变类型不是同一变量
H16 选择性曲线交叉位置 Z*
**负责**：statistician（主）+ identity-curator（结构侧）+ table-extractor（数据侧）

### B 组：机制（需 QM / MD 或机制数据）
H05 构象预组织占比 > 单最低能构象
H06 镧系收缩结合增益 vs 配位应变
H09 Eu/Gd 局部反转与配位构型/物种
H11 阴离子外配位调节支化效应
H12 聚集程度与性能非单调
H17 溶解度/聚集调节表观选择性
**负责**：qm-conformer（H05/H06/H09）+ md-mechanism（H12）+ phase-behavior-scout（H17/H11）

### C 组：物种、进料、数据质量（多数是「先审数据再谈假说」）
H08 1:2/1:3 物种竞争
H10 共萃取水与重平台
H13 水相竞争/进料依赖
H14 检测限与第三相造成表观高选择性
**负责**：table-extractor（H08/H10 数据）+ figure-extractor（图读）+ independent-auditor（H14 审）

## 当前已建成员（4）
lit(T01) / aud(T12) / tab(T13) / ident(T11)

## 待补成员
- **statistician**：A 组全部 7 个假说的检验执行者（最缺）
- **figure-extractor**：C 组图读 + H07/H16 曲线数字化
- **phase-behavior-scout**：H17/H11 的溶解度/聚集/相行为数据
- qm-conformer：B 组 H05/H06/H09（需先有冻结结构）
- md-mechanism：H12（需先有力场预检）
- github-api-scout：SAFE API / 外部仓库（无 key 则 BLOCKED）

## 纪律（全部假说通用）
1. 每个假说必须报「支持 / 反证 / 不可识别 / 待检验」四态之一，**不允许只写「有线索」**
2. 金属对不能当独立样本；按 DOI + 配体对留出
3. 无显著性 ≠ 相同
4. 派生量必须存 parent_ids
5. 证据分级 L0–L4，L2 不等于严格训练准入
