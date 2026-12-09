#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g98_negative_test.py — ★★★ 对门禁 11 项检查逐项做「负向测试」（验证验证器本身）
=====================================================================================
CALIBER_CARD
  C  Context      : PE-G97 发现门禁「判定计数」一项存在**假 PASS bug**（正则匹配不了
                    加粗数字 ⇒ 逐行核对从未执行）。**其余 10 项是否有同类缺陷未知**
                    ⇒ **在检查器被负向测试证明可靠之前，所有「PASS」都打折扣**。
                    **本脚本对 11 项检查逐项注入一个已知缺陷，验证门禁是否真的报 FAIL。**
  A  Assumption   : ①**方法**：备份目标文件 → 注入缺陷 → 跑 selfcheck → 断言该检查项
                    出现 FAIL → 恢复文件 → 核对恢复后仍为 PASS（防止测试本身破坏仓库）；
                    ②**每项只注入一个最小缺陷**，且缺陷与该检查项的语义直接对应；
                    ③判定标准：**注入缺陷后该项必须 FAIL**；
                    若仍 PASS/WARN ⇒ **该检查项不可靠（缺陷）**。
  L  Limitation   : ①有些检查项**按设计只能 WARN 不会 FAIL**（如「撤销标记 ≤6」、
                    「判定表最新更新块」）—— 它们不是真正的门禁，本脚本应如实指出；
                    ②负向测试只证明「该检查对该类缺陷敏感」，不证明它覆盖所有缺陷类型。
  I  Input        : DECISIONS.md / EVIDENCE_LEDGER.md / PROJECT_STATE.md /
                    outputs/H01_H17_CONSOLIDATED_REVIEW.md / PLAN_C/...REPORT.md
  B  Bounds       : **只做临时修改，每次测试后立即恢复**；最后校验全绿
  E  Expectation  : 11 项各自的可靠性判定
  R  Reproduce    : python scripts/pe_g98_negative_test.py
"""
import io
import os
import re
import shutil
import subprocess
import sys

PY = sys.executable
ROOT = '.'
DEC = 'DECISIONS.md'
LED = 'EVIDENCE_LEDGER.md'
PS = 'PROJECT_STATE.md'
REV = 'outputs/H01_H17_CONSOLIDATED_REVIEW.md'
PCR = 'PLAN_C/PLAN_C_COMPLETION_REPORT.md'


def read(p):
    return io.open(p, encoding='utf-8').read()


def write(p, t):
    io.open(p, 'w', encoding='utf-8', newline='\n').write(t)


def run_selfcheck():
    """跑 selfcheck，返回 (输出文本, 退出码)"""
    r = subprocess.run([PY, 'scripts/selfcheck.py'],
                       capture_output=True, text=True,
                       encoding='utf-8', errors='replace',
                       env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
    return (r.stdout or '') + (r.stderr or ''), r.returncode


def check_line(out, name):
    """从输出里取该检查项那一行的状态与内容"""
    for ln in out.splitlines():
        if name in ln:
            if '✘' in ln:
                return 'FAIL', ln.strip()
            if '!' in ln.split(name)[0] + '!':
                return 'WARN', ln.strip()
            if '✔' in ln:
                return 'PASS', ln.strip()
    return 'MISSING', ''


# ---- 各检查项的缺陷注入器（返回 (文件, 原内容, 缺陷内容)）----
def inj_dec_gap():
    t = read(DEC)
    # 删掉一整条 DEC-0500 行
    lines = t.split('\n')
    for i, ln in enumerate(lines):
        if ln.startswith('| DEC-500 |'):
            return DEC, t, '\n'.join(lines[:i] + lines[i + 1:])
    return None


def inj_ledger_gap():
    t = read(LED)
    lines = t.split('\n')
    for i, ln in enumerate(lines):
        if re.match(r'^\| C300 \|', ln):
            return LED, t, '\n'.join(lines[:i] + lines[i + 1:])
    return None


def inj_ps_version():
    t = read(PS)
    m = re.search(r'已到 \*\*DEC-\d+\*\*', t)
    if not m:
        return None
    return PS, t, t[:m.start()] + '已到 **DEC-1080**' + t[m.end():]


def inj_ps_recent():
    t = read(PS)
    # 把最近几条 DEC 的提及全部替换成占位（不改变其他内容）
    t2 = re.sub(r'DEC-11\d\d', 'DEC-XXXX', t)
    if t2 == t:
        return None
    return PS, t, t2


def inj_rev_hyp():
    t = read(REV)
    m = re.search(r'### H17[^\n]*\n', t)
    if not m:
        return None
    return REV, t, t[:m.start()] + '### （此条目被测试移除）\n' + t[m.end():]


def inj_rev_count():
    t = read(REV)
    m = re.search(r'(\|\s*SUPPORTED_WEAK\s*\|\s*\*\*)(\d+)(\*\*)', t)
    if not m:
        return None
    n = int(m.group(2))
    return REV, t, t[:m.start(2)] + str(n + 3) + t[m.end(2):]


def inj_dec_path():
    t = read(DEC)
    marker = '模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。'
    if marker not in t:
        return None
    bogus = '| DEC-9999 | 【负向测试注入】 | `scripts/__no_such_file_zzz.py` | 测试 |\n\n'
    return DEC, t, t.replace(marker, bogus + marker, 1)


def inj_pcr_hyp():
    t = read(PCR)
    if not re.search(r'\bH13\b', t):
        return None
    # ★ 该检查看的是「H13 是否在 t_pcr 中出现过」⇒ 必须移除**全部**出现
    # ★ 不能用 \b：CJK 也算 \w，中文旁的 'H13' 不构成词边界 ⇒ 会漏替换
    t2 = t.replace('H13', 'HXX')
    return PCR, t, t2


def inj_discipline():
    # ★ 该检查读的是 t_dec（DECISIONS.md），不是 PLAN_C ⇒ 注入目标必须是 DECISIONS.md
    t = read(DEC)
    if 'DEC-1016' not in t and 'DEC-1029' not in t:
        return None
    t2 = t.replace('DEC-1016', 'DEC-XXXX').replace('DEC-1029', 'DEC-YYYY')
    return DEC, t, t2


TESTS = [
    ("DEC 编号连续性", inj_dec_gap),
    ("台账编号连续性", inj_ledger_gap),
    ("PROJECT_STATE 版本号", inj_ps_version),
    ("PROJECT_STATE 覆盖最近 DEC", inj_ps_recent),
    ("汇总报告覆盖全部假说", inj_rev_hyp),
    ("汇总报告判定计数行", inj_rev_count),
    ("DEC 引用的路径存在", inj_dec_path),
    ("判定表覆盖全部假说", inj_pcr_hyp),
    ("关键纪律已登记", inj_discipline),
]


def main():
    print("=" * 100)
    print("★ 门禁负向测试：对每项检查注入一个已知缺陷，验证门禁是否真的报 FAIL")
    print("=" * 100)

    # 基线
    out0, rc0 = run_selfcheck()
    base_ok = (rc0 == 0)
    print("\n【基线】selfcheck 退出码 %d ⇒ %s" % (rc0, "全绿" if base_ok else "非绿"))
    if not base_ok:
        print("  ★ 基线非绿，负向测试仍可进行，但结论需谨慎")

    results = []
    for name, injector in TESTS:
        r = injector()
        if r is None:
            results.append((name, 'SKIP', '无法构造缺陷（锚点缺失或无该检查项）'))
            print("\n  %-26s SKIP（无法构造缺陷）" % name)
            continue
        path, orig, broken = r
        try:
            write(path, broken)
            out, rc = run_selfcheck()
            status, line = check_line(out, name)
            if status == 'FAIL' and rc != 0:
                verdict = 'OK'
                note = '注入缺陷后正确 FAIL'
            elif status == 'WARN':
                verdict = 'WEAK'
                note = '注入缺陷后只 WARN（未阻断提交）'
            elif status == 'PASS':
                verdict = 'BROKEN'
                note = '★★ 注入缺陷后仍 PASS ⇒ 该检查不可靠'
            else:
                verdict = 'UNKNOWN'
                note = '未定位到该检查项输出'
            results.append((name, verdict, note + ' | ' + line[:90]))
            print("\n  %-26s %-7s %s" % (name, verdict, note))
            if line:
                print("      → %s" % line[:110])
        finally:
            write(path, orig)      # 立即恢复
            # 校验恢复
            t_after = read(path)
            assert t_after == orig, '★ 恢复失败：%s' % path

    # 恢复后最终校验
    out1, rc1 = run_selfcheck()
    print("\n" + "=" * 100)
    print("★ 恢复后最终校验：退出码 %d ⇒ %s" % (rc1, "全绿 ✓" if rc1 == 0 else "★ 非绿"))

    # 汇总
    print("\n" + "=" * 100)
    print("★ 负向测试结果汇总")
    print("=" * 100)
    print("  %-26s %-8s %s" % ("检查项", "结论", "说明"))
    ok = weak = broken = skip = 0
    for name, verdict, note in results:
        print("  %-26s %-8s %s" % (name, verdict, note[:70]))
        if verdict == 'OK':
            ok += 1
        elif verdict == 'WEAK':
            weak += 1
        elif verdict == 'BROKEN':
            broken += 1
        else:
            skip += 1
    print("\n  ⇒ OK %d ／ WEAK %d ／ BROKEN %d ／ SKIP %d（另有 2 项按设计只能 WARN）"
          % (ok, weak, broken, skip))

    md = 'PLAN_E/g98_negative_test/NEGATIVE_TEST_REPORT.md'
    os.makedirs(os.path.dirname(md), exist_ok=True)
    with open(md, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# 门禁负向测试报告\n\n")
        f.write("**生成**：`scripts/pe_g98_negative_test.py`\n\n")
        f.write("**方法**：对每项检查注入一个**已知缺陷**，验证门禁是否真的报 FAIL；"
                "每项测试后立即恢复文件并校验。\n\n")
        f.write("**基线**：selfcheck 退出码 %d（%s）\n\n"
                % (rc0, "全绿" if base_ok else "非绿"))
        f.write("| 检查项 | 结论 | 说明 |\n|---|---|---|\n")
        for name, verdict, note in results:
            f.write("| %s | **%s** | %s |\n" % (name, verdict, note[:110]))
        f.write("\n**恢复后最终校验**：退出码 %d ⇒ %s\n\n"
                % (rc1, "全绿 ✓" if rc1 == 0 else "★ 非绿"))
        f.write("## 按设计只能 WARN 的两项（不是真正的门禁）\n\n")
        f.write("- **台账撤销标记**：`PASS if ≤6 else WARN` ⇒ **不可能 FAIL**\n")
        f.write("- **判定表最新更新块**：未识别 PE-G 编号时只 WARN ⇒ **不阻断提交**\n")
        f.write("\n⇒ 这两项是**信息性检查**而非门禁，应在文档中如实标注。\n")
    print("\n-> %s" % md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())