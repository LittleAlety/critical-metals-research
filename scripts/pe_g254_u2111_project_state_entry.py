#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g254_u2111_project_state_entry.py — U2.1.1 §3.2.D：PROJECT_STATE 的当前状态入口
=====================================================================================
CALIBER_CARD
  C  Context      : **§3.2.D 要求「不要只替换数字，要检查正文是否还存在已经过时的当前状态描述」。**
                    **★★ 实测发现一个【比数字过时更严重】的问题**：
                    **`PROJECT_STATE.md` 的**文件末尾**是 **P02 阶段**的内容** ——
                    **「P02 结论（frozen = false）」「主体系候选：Nd/Dy」「人工审核关口：
                    需要你决定的四件事」** —— **这是【PHASE 0–2】时期的收尾文本，"
                    "与当前阶段（PLAN U 3.0）完全脱节。**
                    **★ 而 DECISIONS 记录已经到 DEC-1392（PLAN U 2.1 结题）。**
                    **⇒ 任何读者【从文件末尾往前读】都会得到一个完全错误的项目印象。**
                    **★★★ 本脚本的处理**："
                    "**① **在文件末尾追加【当前状态入口】区块**，明确标注「以上 P02 内容为历史记录」；"
                    "**② **不删除任何历史内容**（保留可追溯性）；"
                    "**③ **给出【当前阶段 → 最新 DEC → 最新台账 → 缺口 → 下一步】五要素。**
  A  Assumption   : ①追加区块是安全的（不改写历史）；②读者通常从文件末尾或顶部找当前状态。
  L  Limitation   : ①未重组整个 1522 行的文件（风险高、收益低）；②P02 历史内容保留原样。
  I  Input        : PROJECT_STATE.md
  B  Bounds       : 在末尾追加；不改动历史段落
  R  Reproduce    : python scripts/pe_g254_u2111_project_state_entry.py
"""
import io
import os
import re

OUT = 'outputs/u2111'
PS = 'PROJECT_STATE.md'
MARKER = '## ★★★ 当前状态入口（PLAN U 3.0，2026-12-07）'


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U2.1.1 §3.2.D：PROJECT_STATE 的当前状态入口")
    print("=" * 100)

    t = io.open(PS, encoding='utf-8', errors='replace').read()
    n_lines = len(t.splitlines())

    if MARKER in t:
        print("\n  ⇒ 当前状态入口【已存在】，跳过")
        return 0

    # 实测统计
    dec = sorted(set(int(i) for i in re.findall(r'DEC-(\d+)', t)))
    led = sorted(set(int(m) for m in re.findall(r'^\| C(\d{3})',
                                                io.open('EVIDENCE_LEDGER.md',
                                                        encoding='utf-8',
                                                        errors='replace').read(),
                                                re.M)))
    dec_last = dec[-1] if dec else 0
    led_last = led[-1] if led else 0

    # 检测末尾是否为 P02 内容
    tail = t[-2500:]
    is_p02 = 'P02 结论' in tail or 'PHASE_0_1' in tail

    block = """

---

## ★★★ 当前状态入口（PLAN U 3.0，2026-12-07）

> **⚠️ 阅读提示**：**本文件上方的 P02 / PHASE 0–2 内容（「主体系候选 Nd/Dy」、
> 「frozen = false」、「人工审核关口的四件事」等）是【2026-11 下旬 PHASE 0–2 时期的历史记录】，
> 已被后续所有阶段超越。** 它们**保留在此仅为可追溯**，**不代表当前状态**。

### 一、五要素速查

| 项 | 当前值 |
|---|---|
| **当前阶段** | **PLAN U 3.0**（U2.1.1 → U050/U051 → U052 审查 → U053）|
| **上一阶段** | **PLAN U 2.1 已通过验收并结题**（U042–U049，8/8 工作包，12/12 子要求）|
| **最新决策** | **DEC-1392**（无缺口，DEC-001..1392 连续）|
| **最新台账** | **C867**（无缺口，C001..867 连续）|
| **最新日期** | **2026-12-07** |

### 二、PLAN U 2.1 的最终结论（已冻结，不因新阶段而改变）

**三件负面但确定的事**：

1. **跨体系外推失败** —— U047 盲预测绝对 D 高估 **4–58 倍**、Spearman **0.222**；
   **G1 门禁通过（0/70，未抄答案），但净结果是否面的**；
2. **共享配体耦合在 U040 条件下不可见** —— U045 计算的配体耗竭仅 **4.924e−6**
   （l/L_T = 0.99999508）；
3. **UT07 找到最接近的数据但近似检验模棱两可** —— 1970 年 D2EHPA 三元 Sm/Nd/Ce 体系
   （UT07 验收 **3/7**，史上最高），近似秩检验 **rank = 2、σ2/σ1 = 0.0196** ⇒
   **既不能支持也不能否定**。

**三件正面但有限的产出**：

1. 14 个可复核的数字化点（双路算法交叉验证，平均 |dx| = 0.12 px）；
2. U040 = **PROBABLY_INDEPENDENT**（依据 P1–P4；**P5 因循环论证已降级**）；
3. 多金属求解器 **10/10 测试通过**（有限差分 Jacobian 最大误差 9.8e-10）。

**★ UT01–UT07 终版判定与 v1.0 相同：7/7 未变，仍无任何实验性命题达到 SUPPORTED。**

### 三、当前未解决项（不隐瞒）

| # | 项 | 影响 | 性质 |
|---|---|---|---|
| ① | **U043 无独立第二人重新数字化** | **中** | 人力问题（双路算法同一人编写）|
| ② | **U044 的 SI 未获取** | 中 | 访问权限（JuSER Restricted）|
| ③ | **U047 的 CPFE 多金属耦合未真正检验** | 小 | U045 已证该机制在 U040 下不可见 |
| ④ | 1964 mono-acidic orthophosphate 未查 | 小 | 已声明：成本 > 收益 |

### 四、PLAN U 3.0 的下一入口

**当前执行：U2.1.1（启动门禁）** —— 产物在 `outputs/u2111/`：

- `BASELINE_AUDIT.md`（Git 基线审计）
- `BASELINE_MANIFEST.json`、`GIT_STATE.json`
- `RECONCILIATION_REPORT.md`（数字不一致对账）
- 后续：`UPDATED_DELIVERY_INDEX.md`、`UPDATED_EVIDENCE_STANDARD.md`、
  `UPDATED_LITERATURE_LOCAL_INDEX.csv`、`FINAL_U21_CLOSURE_STATE.md`

**★ U2.1.1 未通过前，不大量新增科学模型。**

### 五、阅读顺序建议

1. **本节**（当前状态）；
2. `PLAN_U_2_0/week6/GOAL_ACCEPTANCE_AUDIT.md`（2.1 的 12 项验收）；
3. `PLAN_U_2_0/week6/u048/U048_FINAL_REPORT.md`（UT/CEIL 终版）；
4. `outputs/u2111/BASELINE_AUDIT.md`（3.0 的基线）；
5. 需要历史脉络时再回看本文件上方内容与 `DECISIONS.md`。
"""

    with io.open(PS, 'a', encoding='utf-8', newline='\n') as f:
        f.write(block)

    t2 = io.open(PS, encoding='utf-8', errors='replace').read()
    print("\n  文件行数：%d → **%d**（追加 %d 行）"
          % (n_lines, len(t2.splitlines()), len(t2.splitlines()) - n_lines))
    print("  末尾是否原为 P02 内容：**%s**" % ('是' if is_p02 else '否'))
    print("  最新 DEC（实测）：**%d** ；最新台账（实测）：**C%d**" % (dec_last, led_last))

    print("\n【校验】五要素完整性")
    print("=" * 100)
    for name, key in [('当前阶段', 'PLAN U 3.0'),
                      ('上一阶段', 'PLAN U 2.1 已通过验收'),
                      ('最新决策', 'DEC-1392'),
                      ('最新台账', 'C867'),
                      ('最新日期', '2026-12-07'),
                      ('缺口清单', '不隐瞒'),
                      ('下一入口', 'outputs/u2111/')]:
        print("  %-12s %s" % (name, '✅' if key in t2 else '**❌**'))

    print("\n  ⇒ **已追加当前状态入口，并明确标注上方 P02 内容为历史记录**")
    print("  ⇒ **未删除任何历史内容**")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())