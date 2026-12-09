# U032 第 3 轮的 Lead 核验

**生成**：`scripts/pe_g150_u032_r3_review.py`

## 一、做对的（应保留）

1. **自我纠正 v1/v2 的 note 误导**：主动写「'Fixed: independent logK per metal' 是误导性的」，并说明 v2 只是 tile→broadcast，两者都是 shared_logK。**这是对【自己上一轮声称】的纠正，很难得。**
2. **min_sv=0 的问题链准确**（logK 1D → 金属共享 → J 三行相同 → rank≤1）。
3. **三版本状态表清楚**（v1/v2/debug/correct 的参数化、浓度点数、观测数）。
4. **承认当前交付是 shared_logK + 单浓度**，没有冒充。

## 二、必须修（3 项，局部）

1. **`identifiability_precheck.csv` 列错位**：`n_states` 值 `[2, 3]` 含逗号未加引号 ⇒ 后续全部右移一格 ⇒ **无法被程序读取**。改为 `"[2, 3]"`。
2. **`identifiable` 判定无阈值**：三行给 True/True/False 但未说明判据，无法复核。
3. **`limit_tests.csv` 三项 pass=False 但 note 承认「预期写错」**：应修预期后重跑，让 pass 反映求解器质量；建议加 `failure_class` 列。

## 三、一句方法学提醒

**「pass=False 但 note 说其实是预期错了」比 pass=False 本身更危险** —— 它同时传达两个相反信号。测试失败时，要么修测试、要么修代码，不要让失败挂着。
