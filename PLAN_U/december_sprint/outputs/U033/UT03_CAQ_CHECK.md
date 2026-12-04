# U033 修正版的 C_aq 核实

**生成**：`scripts/pe_g152_ut03_final.py`

## 一、判定一致性（已确认）

U033 修正版与本项目的 VERIFIED 版**逐行一致**：

- `SIGNIFICANT` **2**（Toluene 的 Dy/Nd 与 Dy/Pr，均在 0.05 M）
- `MONOTONIC_NOT_A_PEAK` **6**
- `NOT_SIGNIFICANT` **2**
- 新增 `max_position` 列（leftmost 6 / internal 3 / none 1）

**⇒ 「端点最大值不是峰」这条修正已被完全采纳。**

## 二、但有一处说法需修正

它写「0.05 M 处 C_aq 是 µM 级 ... well above instrument detection limits」。

**按摩尔单位：8.33 µM —— 这没错。**

**但按质量单位：1354.4 ppb = 1.3544 ppm —— 这是 ppb 级。**

**而原文的仪器量程声明是「ppm scale」（质量/体积）⇒ 1.3544 ppm 低于 ppm 量级 ⇒ 不能断言「远高于检测限」。**

## 三、正确表述

> 「0.05 M 处 Dy 的 C_aq ≈ 8.33 µM ≈ 1354.4 ppb。按摩尔单位不算极低，但按质量单位已在 ppb 级 ⇒ **不能断言「远高于检测限」**，只能说「**比 0.40 M 处高约 39 倍**」。」

**★ 这不削弱 UT03**：UT03 只需「峰不是检测限伪影」这一较弱主张，而「比高浓度段安全 39 倍」已足以支撑它。**只是论证措辞要改。**
