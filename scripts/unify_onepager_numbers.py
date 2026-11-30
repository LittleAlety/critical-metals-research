# -*- coding: utf-8 -*-
"""统一一页总结里的样品数口径（消除 §四 旧方案与 §六ter 新方案的冲突）。

CALIBER_CARD（zip 7 字段）
1. 量: 一页总结中出现的「样品数」数字（个）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 仅文本替换；替换后校验三处数字一致。
5. 来源: R65-R72 的样本量重算（SAMPLE_SIZE_RECALC.csv / EXPERIMENT_MATRIX_POWERED.csv）。
6. 独立 n: 独立单位 = 方案（A/B/C）。
7. 阈值: 合格线 = 全文不再出现旧数字「42 个样品 / 24 个样品」作为主方案。

可复现: python scripts/unify_onepager_numbers.py
"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "outputs", "DECISION_ONE_PAGER.md")

OLD_BLOCK_START = "## 四、要你决定什么"
OLD_BLOCK_END = "## 五、成本诚实版"

NEW_BLOCK = '''## 四、要你决定什么

### 决定 1：要不要做，以及做到哪一档

**样品数已按实测效应重算（早期版本的数字已作废，勿再引用）。**

| 档 | 样品数 | 覆盖 | 说明 |
|---|---:|---|---|
| **最小** | **30** | 只回答核心假说（选择性 + 不确定性 + 回收率） | RSD ≤2% 前提 |
| **推荐** | **42** | 5/6 项 zip 决策指标（+ 混合进料测纯度） | **我的建议** |
| **完整** | **≈68** | 6/6 项（+ 容量 + 精确操作窗口） | 可用于工艺评估 |

**另需先做 P0 预实验**（3 配体 × La × 7 pH × 2 重复 = **42 样品**）确定匹配 pH ——
这一步与上表**不重叠**，是确定 pH 条件的必要前置。

**⇒ 总样品数 = P0（42）+ 主实验（30/42/68 三档之一）。**

### 决定 2：能否满足两个硬门槛

| # | 门槛 | 若做不到 |
|:--:|---|---|
| **①** | **D 的批内 RSD ≤5%**（最好 ≤2%） | **RSD 10% 时，无论多少重复都测不出 0.048 的效应 ⇒ 建议不做** |
| **②** | **能否加 Pr/Nd 作阳性对照** | 没有它，无法判断结果是方法问题还是化学问题 |

### 决定 3（可选）：MIDOA 要不要做

MIDOA（桥 `−N(CH₃)−`）在酸性下**会质子化**，机理从络合变离子交换
⇒ **单变量不成立** ⇒ 我建议**只作探索**（6 个样品），不纳入主结论。

**另见 §二bis 的 12 项待批准清单（A1–A12），那是逐项细目。**

---

'''


def main():
    s = io.open(P, encoding="utf-8").read()
    i = s.find(OLD_BLOCK_START)
    j = s.find(OLD_BLOCK_END)
    if i < 0 or j < 0 or j <= i:
        print("找不到 §四 的边界，未修改")
        return 1
    s = s[:i] + NEW_BLOCK + s[j:]
    io.open(P, "w", encoding="utf-8").write(s)

    # 校验
    txt = io.open(P, encoding="utf-8").read()
    checks = {
        "不再出现『24 个样品』": "24 个样品" not in txt,
        "不再出现『42+24=66』": "42+24" not in txt,
        "含 30 样品档": "**30**" in txt,
        "含 42 样品档": "**42**" in txt,
        "含 68 样品档": "≈68" in txt,
        "含 RSD 门槛": "RSD ≤5%" in txt,
    }
    ok = 0
    for k, v in checks.items():
        print(f"  {'✅' if v else '❌'} {k}")
        ok += 1 if v else 0
    print(f"\n{ok}/{len(checks)} 项校验通过")
    return 0 if ok == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
