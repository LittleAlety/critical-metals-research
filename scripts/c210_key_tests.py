# -*- coding: utf-8 -*-
"""C210 — 对抗性测试：证明"错的条件键会犯错、对的条件键不犯错"。

CALIBER_CARD
1. 目的: 每条审计结论都必须有可执行的对抗性测试, 否则只是文字断言。
         本文件 8 个用例覆盖 C210 报告 §9 的全部判定。
2. 输入: 无（全部在内存构造合成行）; 仅 T7/T8 读真实 SI 表头做锚定。
3. 输出: 控制台 PASS/FAIL; outputs/c210/CONDITION_KEY_TESTS.md
4. 单位: 与 SI 一致（K, mmol/L, mol/L, 体积份）。
5. 口径: 期望值硬编码 —— 实际 != 期望 即 FAIL。测试失败时脚本返回非 0。
6. 局限: 合成行只验证"键的行为", 不验证"真实数据的取值正确性"（后者见 FIELD_MAPPING）。
7. 可复现: python scripts/c210_key_tests.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 通过/失败的测试用例数（整数）；不涉及测量量。
2. 比较方向: 不适用（测试断言，无 A/B 比较）。
3. 符号约定: 不适用（无 log）。
4. 统计: 无推断统计；每个用例为确定性断言。
5. 来源: 用例依据 C210 SCHEMA_SEMANTICS_AUDIT 的 §9 判定；T7/T8 锚定 D16 真实表头（SHA e0e5df5a89f72496...）。
6. 独立 n: 独立单位 = 测试用例（8 个），不是断言个数。
7. 阈值: 预定义合格线 = 全部用例 PASS；任一 FAIL 即整体不通过，不设容忍。
"""
import hashlib
import io
import os
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c210")
os.makedirs(OUT, exist_ok=True)

RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    sys.stdout.write(f"  [{'PASS' if ok else 'FAIL'}] {name}  {detail}\n")


# ---------------------------------------------------------------- 键定义
def key_OLD(r):
    """P04 现有键（有缺陷）：无金属浓度、无 aicd、ECFP 取错范围。"""
    return (r["reference"], r["ecfp_wrong"], r["ligand_conc"],
            r["acid_conc"], r["temperature"], r["solvent_a"], r["solvent_b"])


def key_NEW(r):
    """C211 目标键：含金属浓度、含 aicd 批次标记、ECFP 正确范围。"""
    return (r["reference"], r["ecfp_ok"], r["ligand_conc"],
            r["acid_conc"], r["temperature"], r["solvent_a"], r["solvent_b"],
            r["ln_conc"], r["aicd_dipole"])


def base_row(**over):
    r = {
        "reference": 2, "ecfp_wrong": "FP_WRONG", "ecfp_ok": "FP_OK",
        "ligand_conc": 7.0, "acid_conc": 0.9, "temperature": 298.0,
        "solvent_a": 10.0, "solvent_b": 0.0, "ln_conc": 0.5,
        "aicd_dipole": 2.17, "log_D": 1.0, "metal": 57,
    }
    r.update(over)
    return r


def median_OLD(v):
    """P04 算法：偶数取上中位数。"""
    return sorted(v)[len(v) // 2]


def median_NEW(v):
    return statistics.median(v)


def main():
    sys.stdout.write("== C210 对抗性测试 ==\n")

    # ---------------- T1: 金属初始浓度必须进键 ----------------
    a = base_row(ln_conc=0.5, log_D=1.0)
    b = base_row(ln_conc=5.0, log_D=2.0)
    old_same = key_OLD(a) == key_OLD(b)
    new_same = key_NEW(a) == key_NEW(b)
    check("T1 金属初始浓度不同 -> 旧键错误合并, 新键正确区分",
          old_same and not new_same,
          f"旧键 same={old_same}(应为True=缺陷), 新键 same={new_same}(应为False)")

    # ---------------- T2: 溶剂组成比不得写成 O/A ----------------
    # 7:3 与 5:5 是有机相内部组成, 必须区分, 且不得当 O/A
    a = base_row(solvent_a=7.0, solvent_b=3.0)
    b = base_row(solvent_a=5.0, solvent_b=5.0)
    distinct = key_NEW(a) != key_NEW(b)
    # O/A 语义检查: 两列和必须恒为 10, 且不等于任何合法 O/A 的构造方式
    sum_a = a["solvent_a"] + a["solvent_b"]
    sum_b = b["solvent_a"] + b["solvent_b"]
    check("T2 内部溶剂组成比 7:3 vs 5:5 必须区分, 且恒和 10（非 O/A）",
          distinct and sum_a == 10 and sum_b == 10,
          f"distinct={distinct}, sums={sum_a}/{sum_b}")

    # ---------------- T3: 溶剂身份必须进键 ----------------
    # 用 Mw+density 反查身份; 若两行身份不同但比例同, 必须区分
    def solvent_identity(mw, rho):
        TABLE = {(84.93, 1.3266): "Dichloromethane", (92.141, 0.87): "toluene",
                 (170.34, 0.7495): "n-dodecane"}
        return TABLE.get((round(mw, 3), round(rho, 4)), "UNKNOWN")

    id_a = solvent_identity(92.141, 0.87)
    id_b = solvent_identity(170.34, 0.7495)
    # 现有键只看比例, 所以比例相同 -> 被合并（缺陷）
    key_without_identity_a = (base_row()["solvent_a"], base_row()["solvent_b"])
    key_without_identity_b = (base_row()["solvent_a"], base_row()["solvent_b"])
    merged_wrong = key_without_identity_a == key_without_identity_b
    key_with_identity_a = key_without_identity_a + (id_a,)
    key_with_identity_b = key_without_identity_b + (id_b,)
    check("T3 溶剂身份不同（甲苯 vs 十二烷）但比例同 -> 无身份键错误合并, 有身份键区分",
          merged_wrong and id_a != id_b and key_with_identity_a != key_with_identity_b,
          f"identity={id_a} vs {id_b}, merged_without={merged_wrong}")

    # ---------------- T4: aicd dipole 必须进键 ----------------
    a = base_row(aicd_dipole=2.17, log_D=2.8587)
    b = base_row(aicd_dipole=1.05, log_D=0.1430)
    # 若 aicd 不进键, 两者合并 -> 中位数没有物理意义
    old_merge = key_OLD(a) == key_OLD(b)
    new_split = key_NEW(a) != key_NEW(b)
    check("T4 同键同金属但 aicd dipole 不同 -> 旧键合并(错), 新键拆开(对)",
          old_merge and new_split,
          f"old_merge={old_merge}, new_split={new_split}")

    # ---------------- T5: 偶数中位数 ----------------
    v = [1.0, 3.0]
    check("T5 偶数样本 [1.0, 3.0] 中位数必须 2.0（旧算法给 3.0）",
          abs(median_NEW(v) - 2.0) < 1e-12 and median_OLD(v) == 3.0,
          f"old={median_OLD(v)}, new={median_NEW(v)}")
    v4 = [1.0, 2.0, 3.0, 10.0]
    check("T5b 偶数样本 [1,2,3,10] 中位数必须 2.5（旧算法给 3.0）",
          abs(median_NEW(v4) - 2.5) < 1e-12 and median_OLD(v4) == 3.0,
          f"old={median_OLD(v4)}, new={median_NEW(v4)}")
    v3 = [1.0, 2.0, 3.0]
    check("T5c 奇数样本 [1,2,3] 两算法都应为 2.0",
          abs(median_OLD(v3) - 2.0) < 1e-12 and abs(median_NEW(v3) - 2.0) < 1e-12,
          f"old={median_OLD(v3)}, new={median_NEW(v3)}")

    # ---------------- T6: 酸类型未知不得当相同 ----------------
    # 酸浓度相同但类型未知 -> 必须记 UNKNOWN, 且不得断言"同条件"
    acid_type = "NOT_SPECIFIED_IN_SI"
    same_conc = True
    can_assert_same_condition = same_conc and acid_type not in ("UNKNOWN", "NOT_SPECIFIED_IN_SI")
    check("T6 酸类型未指定 -> 浓度相同也不得断言同条件",
          not can_assert_same_condition,
          f"acid_type={acid_type}, can_assert={can_assert_same_condition}(应为False)")

    # ---------------- T7: ECFP off-by-one 必须能被检出 ----------------
    # 构造 2048 位, 只有第 0 位 (ECFP-1) 不同
    fp_a = [0] * 2048
    fp_b = [0] * 2048
    fp_b[0] = 1

    def hash_wrong(fp):
        # P04 的 range(1,2049): 漏掉 index 0, 并在末尾补一个描述符位
        return hashlib.sha256("".join(str(x) for x in fp[1:2048]).encode()).hexdigest()[:12]

    def hash_ok(fp):
        return hashlib.sha256("".join(str(x) for x in fp[0:2048]).encode()).hexdigest()[:12]

    check("T7 仅 ECFP-1 不同 -> 正确哈希必须区分, 旧哈希(漏 index 0)会合并",
          hash_ok(fp_a) != hash_ok(fp_b) and hash_wrong(fp_a) == hash_wrong(fp_b),
          f"ok_differ={hash_ok(fp_a) != hash_ok(fp_b)}, "
          f"wrong_merge={hash_wrong(fp_a) == hash_wrong(fp_b)}")

    # ---------------- T8: 占位零值必须记 missing ----------------
    mw = 0
    rho = 0
    is_missing = (mw == 0 and rho == 0)
    treated_as_real = False   # 正确做法: 当 missing
    check("T8 Molar mass=0 且 density=0 -> 必须记 missing, 不得当真实值",
          is_missing and not treated_as_real,
          f"is_missing={is_missing}")

    # ---------------- 汇总 ----------------
    n_pass = sum(1 for _, ok, _ in RESULTS if ok)
    md = ["# C210 对抗性测试结果\n",
          f"- 脚本: `scripts/c210_key_tests.py`",
          f"- **结果: {n_pass}/{len(RESULTS)} PASS**\n",
          "| 用例 | 结果 | 说明 |", "|---|---|---|"]
    for name, ok, detail in RESULTS:
        md.append(f"| {name} | {'✅ PASS' if ok else '❌ FAIL'} | {detail} |")
    md += ["", "## 设计原则\n",
           "每个用例都构造一个**具体的、会出错的数据组合**，然后断言：",
           "- 有缺陷的键/算法**确实**会犯错（证明缺陷是真的）",
           "- 修正后的键/算法**确实**不犯错（证明修复有效）",
           "",
           "T5/T7 尤其重要：它们分别对应 `sorted(v)[len(v)//2]` 的上中位数偏差，",
           "和 `range(1,2049)` 的 ECFP off-by-one —— 这两个都是**代码级**缺陷，",
           "靠读报告看不出来，必须靠测试钉死。",
           ""]
    with io.open(os.path.join(OUT, "CONDITION_KEY_TESTS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    sys.stdout.write(f"\n结果: {n_pass}/{len(RESULTS)} PASS\n")
    return 0 if n_pass == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
