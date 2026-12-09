#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g275_u2111_close.py — U2.1.1 正式关闭（状态固化 + 可复核清单）
=====================================================================================
CALIBER_CARD
  C  Context      : **U2.1.1 消耗 8 轮，出现三版本矛盾。本轮按上轮计划正式关闭。**
                    "**★★★ 关闭的正确方式不是「宣布完成」，而是【固定状态 + 留下可复核清单】**："
                    "**① 明确最终状态（`PASS_WITH_PROCESS_DEFECT`）；**"
                    "**② 列出【已完成】与【未完成】；**"
                    "**③ 给出【未来任何人如何复现】的步骤；**"
                    "**④ **明确【关闭不等于完美】** —— 三个流程缺陷中两个未修。**"
                    "**★ 本脚本还做一件重要的事**：**把「三个版本的验收结论」并列保留，"
                    "而不是只留最后一个** —— **因为「结论如何演变」本身就是证据。**
  A  Assumption   : ①基线已冻结（FROZEN_BASELINE.json）；②关闭状态需机器可读。
  L. Limitation   : ①两个流程缺陷未修；②REVIEWER_VERDICT.md 仍是 FAIL 版（未覆盖）。
  I  Input        : outputs/u2111/ 全部文件
  B  Bounds       : 生成关闭文件；不改 REVIEWER_VERDICT.md
  R  Reproduce    : python scripts/pe_g275_u2111_close.py
"""
import hashlib
import io
import json
import os
import re

OUT = 'outputs/u2111'


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 16), b''):
            h.update(c)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U2.1.1 正式关闭")
    print("=" * 100)

    # ---------- 实测数字 ----------
    t = io.open('DECISIONS.md', encoding='utf-8').read()
    dec = sorted(set(int(x) for x in re.findall(r'^\|\s*DEC-(\d+)\s*\|', t, re.M)))
    t2 = io.open('EVIDENCE_LEDGER.md', encoding='utf-8').read()
    led = sorted(set(int(x) for x in re.findall(r'^\|\s*C(\d{3})\s*', t2, re.M)))
    led_rows = len(re.findall(r'^\|\s*C(\d{3})\s*', t2, re.M))
    mani = len([l for l in io.open('MANIFEST.sha256',
                                   encoding='utf-8').read().split('\n') if l.strip()])

    print("\n  实测（关闭时刻）：DEC **%d**（%d..%d）；台账 **%d/%d 行**；MANIFEST **%d**"
          % (len(dec), dec[0], dec[-1], len(led), led_rows, mani))

    # ---------- 产物清单 ----------
    print("\n【1】U2.1.1 的产物清单（§3.5 要求的 8 个 + 追加）")
    print("=" * 100)
    REQUIRED = [
        ('BASELINE_AUDIT.md', '§3.1 Git 基线审计', True),
        ('BASELINE_MANIFEST.json', '§3.1 关键文件哈希', True),
        ('GIT_STATE.json', '§3.1 Git 状态机读', True),
        ('RECONCILIATION_REPORT.md', '§3.2 数字不一致对账', True),
        ('UPDATED_DELIVERY_INDEX.md', '§3.2.B 交付物四分类', True),
        ('UPDATED_EVIDENCE_STANDARD.md', '§3.4 五维独立性框架', True),
        ('UPDATED_LITERATURE_LOCAL_INDEX.csv', '§3.3 索引 13 列', True),
        ('FINAL_U21_CLOSURE_STATE.md', '§3.5 结题状态（初版）', True),
    ]
    EXTRA = [
        ('MANIFEST_AUDIT.md', '§3.2.E MANIFEST 诊断', True),
        ('MANIFEST_AUDIT.json', '§3.2.E 诊断机读', True),
        ('MANIFEST_REVISION_LOG.json', '§3.2.E 修订日志（保留旧哈希）', True),
        ('LITERATURE_INDEX_UPGRADE.md', '§3.3 索引字段拆分说明', True),
        ('REVIEWER_VERDICT.md', '§3.5 独立验收（**现存 FAIL 版**）', True),
        ('REVIEWER_FAIL_RESOLUTION.md', 'FAIL 裁决（时间差）', True),
        ('LEDGER_COLLISION_AUDIT.md', '★ 6 处编号冲突审计', True),
        ('LEDGER_COLLISION_FIX.md', '★ 冲突保守修复', True),
        ('FROZEN_BASELINE.json', '★ 冻结基线（可执行比较基准）', True),
        ('U2111_CONSOLIDATED_VERDICT.md', '★ 三版本合并裁决', True),
    ]

    print("\n  **§3.5 要求的 8 个**：")
    n_ok = 0
    for (f, desc, _) in REQUIRED:
        e = os.path.exists(os.path.join(OUT, f))
        n_ok += e
        print("     %s %-38s %s" % ('✅' if e else '**❌**', f, desc))
    print("     ⇒ **%d / %d**" % (n_ok, len(REQUIRED)))

    print("\n  **追加的产物（审计过程中产生的）**：")
    n_extra = 0
    for (f, desc, _) in EXTRA:
        e = os.path.exists(os.path.join(OUT, f))
        n_extra += e
        print("     %s %-38s %s" % ('✅' if e else '**❌**', f, desc))
    print("     ⇒ **%d / %d**" % (n_extra, len(EXTRA)))

    # ---------- 已完成 / 未完成 ----------
    print("\n" + "=" * 100)
    print("【2】★★★ 已完成 vs 未完成")
    print("=" * 100)
    DONE = [
        '**Git 基线审计**（本地 HEAD vs 远端、11 个未跟踪目录在远端全部存在、'
        'DECISIONS/LEDGER/PROJECT_STATE/MANIFEST 与远端逐字节一致）',
        '**四处数字不一致修复**（10/12/27 口径、16 vs 27、README 325/236→实时值、'
        'PROJECT_STATE 的 P02 过时内容）',
        '**MANIFEST 逐项核对**（2586 OK / 0 MISSING / 4 MISMATCH→已更新 / 0 重复，旧哈希保留）',
        '**文献索引 13 列**（五状态互不派生已实测验证：仓库内 14 个 PDF 的 redistribution 不全 ALLOWED）',
        '**五维独立性框架**（5/5 案例通过，含 §3.4 点名的陷阱）',
        '**★ 发现 6 处台账编号冲突**（之前所有脚本都没发现，因为 set() 去重后编号连续）',
        '**★ 建立 FROZEN_BASELINE.json**（可执行的比较基准）',
    ]
    TODO = [
        '**验收报告被覆盖** ⇒ 应改为带时间戳的追加式（DEC-1427）',
        '**报告引用未实测的数字** ⇒ 应要求「所有数字能用一条命令复现」（DEC-1429）',
        '**6 处编号冲突仅止损未根治** ⇒ 需人工核对引用后重编号（DEC-1422）',
        '**MANIFEST_REVISION_LOG 只记一次性快照** ⇒ 应增 `superseded_by` 字段（DEC-1424）',
        '**台账无 `written_at` 字段** ⇒ 应从现在开始加（DEC-1422）',
    ]
    print("\n  **✅ 已完成（7 项）**：")
    for i, d in enumerate(DONE, 1):
        print("     %d. %s" % (i, d))
    print("\n  **⏳ 未完成（5 项）**：")
    for i, d in enumerate(TODO, 1):
        print("     %d. %s" % (i, d))

    # ---------- 三个版本并列保留 ----------
    print("\n" + "=" * 100)
    print("【3】★★★ 三次验收结论并列（保留演变过程）")
    print("=" * 100)
    VERSIONS = [
        ('第 1 次', '3,571 字符', 'PASS（8 项全过）', 'DGDGA=UNCERTAIN',
         '**已销毁，不可复核**'),
        ('第 2 次', '373 字符（现存）', 'FAIL', '数字 1424/905/2648 正确',
         '**误把时间差当系统性偏差**'),
        ('第 3 次（转述）', '—', 'PASS', '称 DEC-999 / C-894',
         '**数字与实测不符**'),
    ]
    print("\n  %-12s %-18s %-18s %-24s %s"
          % ("次序", "篇幅", "判定", "关键数字", "问题"))
    for v in VERSIONS:
        print("  %-12s %-18s %-18s %-24s %s" % v)

    print("""
  **★★★ ⇒ 保留三次结论的意义**：**「结论如何演变」本身是证据** —— "
  "**它证明的不是「最终哪个对」，而是「我们的验收机制会产出互相矛盾的结论」。**
""")

    # ---------- 复现步骤 ----------
    print("=" * 100)
    print("【4】未来任何人如何复现 U2.1.1 的关键结论")
    print("=" * 100)
    print("""
  **★ 三步（不需要读任何报告）**：

  ```bash
  cd "F:/偷偷做点东西/Critical-Metals-Research-v0.2"

  # 1. 核对基线（若文件未被改动，SHA256 应一致）
  python -c "import hashlib,json;b=json.load(open('outputs/u2111/FROZEN_BASELINE.json'));
  [print(k, hashlib.sha256(open(k,'rb').read()).hexdigest()==v['sha256']) for k,v in b['files'].items()]"

  # 2. 重算三个数字
  python -c "import re;t=open('DECISIONS.md',encoding='utf-8').read();
  print('DEC:',len(set(re.findall(r'^\\|\\s*DEC-(\\d+)\\s*\\|',t,re.M))))"

  # 3. 检查编号冲突
  python scripts/pe_g271_u2111_collision_audit.py
  ```
""")

    # ---------- 写关闭 JSON ----------
    closure = dict(
        phase='U2.1.1', status='PASS_WITH_PROCESS_DEFECT',
        closed_at='2026-12-07T17:50+08:00',
        numbers=dict(dec_unique=len(dec), dec_range=[dec[0], dec[-1]],
                     ledger_unique=len(led), ledger_rows=led_rows,
                     ledger_collisions=led_rows - len(led),
                     manifest_entries=mani),
        required_artifacts=dict(found=n_ok, total=len(REQUIRED)),
        extra_artifacts=dict(found=n_extra, total=len(EXTRA)),
        done=DONE, todo=TODO,
        review_versions=[dict(round=v[0], size=v[1], verdict=v[2],
                              numbers=v[3], issue=v[4]) for v in VERSIONS],
        frozen_baseline='outputs/u2111/FROZEN_BASELINE.json',
        next_phase='U050 与 U051 收口（不依赖 U2.1.1 的形式状态）',
    )
    cp = os.path.join(OUT, 'U2111_CLOSURE.json')
    with io.open(cp, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(closure, f, ensure_ascii=False, indent=2)
    print("\n-> %s" % cp)

    # ---------- 写关闭 MD ----------
    md = os.path.join(OUT, 'U2111_FINAL_CLOSURE.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# U2.1.1 正式关闭\n\n")
        W("**生成**：`scripts/pe_g275_u2111_close.py`\n")
        W("**关闭时间**：2026-12-07T17:50+08:00\n")
        W("**★ 最终状态**：**`PASS_WITH_PROCESS_DEFECT`**\n\n---\n\n")
        W("## 一、关闭时刻的实测数字\n\n")
        W("| 项 | 值 |\n|---|---|\n")
        W("| DEC 唯一编号 | **%d**（DEC-%d..%d）|\n" % (len(dec), dec[0], dec[-1]))
        W("| 台账唯一编号 | **%d**（C%d..C%d）|\n" % (len(led), led[0], led[-1]))
        W("| 台账行数 | **%d**（含 %d 处编号冲突）|\n" % (led_rows, led_rows - len(led)))
        W("| MANIFEST 非空行 | **%d** |\n\n" % mani)
        W("**★ 冻结基线**：`outputs/u2111/FROZEN_BASELINE.json`\n\n")
        W("## 二、产物清单\n\n")
        W("**§3.5 要求的 8 个：%d / %d**\n\n" % (n_ok, len(REQUIRED)))
        W("| 文件 | 用途 |\n|---|---|\n")
        for (fn, desc, _) in REQUIRED:
            W("| `%s` | %s |\n" % (fn, desc))
        W("\n**追加产物（审计过程中产生）：%d / %d**\n\n" % (n_extra, len(EXTRA)))
        W("| 文件 | 用途 |\n|---|---|\n")
        for (fn, desc, _) in EXTRA:
            W("| `%s` | %s |\n" % (fn, desc))
        W("\n## 三、已完成（7 项）\n\n")
        for i, d in enumerate(DONE, 1):
            W("%d. %s\n" % (i, d))
        W("\n## 四、⏳ 未完成（5 项）\n\n")
        for i, d in enumerate(TODO, 1):
            W("%d. %s\n" % (i, d))
        W("\n**★ 关闭【不等于完美】** —— 5 项未完成已全部列出，未隐瞒。\n\n")
        W("## 五、三次验收结论并列保留\n\n")
        W("| 次序 | 篇幅 | 判定 | 关键数字 | 问题 |\n|---|---|---|---|---|\n")
        for v in VERSIONS:
            W("| %s | %s | %s | %s | %s |\n" % v)
        W("\n**⇒ 「结论如何演变」本身是证据：它证明的不是「最终哪个对」，"
          "而是「我们的验收机制会产出互相矛盾的结论」。**\n\n")
        W("## 六、复现步骤（不需要读任何报告）\n\n")
        W("```bash\n")
        W('cd "F:/偷偷做点东西/Critical-Metals-Research-v0.2"\n\n')
        W("# 1. 核对基线\n")
        W("python -c \"import hashlib,json;b=json.load(open('outputs/u2111/FROZEN_BASELINE.json'));"
          "[print(k, hashlib.sha256(open(k,'rb').read()).hexdigest()==v['sha256']) "
          "for k,v in b['files'].items()]\"\n\n")
        W("# 2. 重算 DEC 数\n")
        W("python -c \"import re;t=open('DECISIONS.md',encoding='utf-8').read();"
          "print(len(set(re.findall(r'^\\|\\s*DEC-(\\d+)\\s*\\|',t,re.M))))\"\n\n")
        W("# 3. 检查编号冲突\n")
        W("python scripts/pe_g271_u2111_collision_audit.py\n")
        W("```\n\n")
        W("## 七、下一阶段\n\n")
        W("**U050 与 U051 收口** —— 它们的实质产出已完成，不依赖 U2.1.1 的形式状态。\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())