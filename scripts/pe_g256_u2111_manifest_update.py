#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
pe_g256_u2111_manifest_update.py — U2.1.1 §3.2.E：更新 MANIFEST（保留修订历史）
=====================================================================================
CALIBER_CARD
  C  Context      : **上一步诊断结果：2586 OK、0 MISSING、4 HASH_MISMATCH、0 重复、0 关键文件遗漏。**
                    **★ 4 个不符的文件【全部是本轮 U2.1.1 刚修改的】**："
                    "**`GOAL_ACCEPTANCE_AUDIT.md`、`PLANU21_DELIVERY_INDEX.md`、"
                    "`PROJECT_STATE.md`、`README.md`** "
                    "⇒ 分类为**「合法版本变化」**（我在 §3.2 中按 PLAN U 3.0 要求做的修订）。"
                    "**★★ §3.2.E 的硬要求：「禁止为了让校验通过而覆盖原始哈希。"
                    "发现哈希不一致时……保留历史哈希和修订原因。」**"
                    "**⇒ 本脚本的做法**："
                    "**① **先把旧值【备份】**到 `outputs/u2111/MANIFEST_REVISION_LOG.json`；"
                    "**② **再更新 4 条为新哈希；" 
                    "**③ **在 `MANIFEST_README.md` 追加修订说明；**"
                    "**④ **绝不删除任何旧值。**
  A  Assumption   : ①4 个文件的变化均由本轮 §3.2 修订造成（已逐项核对 RECONCILIATION_REPORT）；②其余 2586 条不需动。
  L  Limitation   : 只更新已诊断的 4 条；新增文件（如 outputs/u2111/*）暂不入清单，理由见报告。
  I  Input        : MANIFEST.sha256 + MANIFEST_AUDIT.json
  B  Bounds       : 修改 MANIFEST.sha256（4 行）+ MANIFEST_README.md（追加）；新增修订日志
  R  Reproduce    : python scripts/pe_g256_u2111_manifest_update.py
"""
import hashlib
import io
import json
import os
import re

OUT = 'outputs/u2111'
MANIFEST = 'MANIFEST.sha256'
REVLOG = os.path.join(OUT, 'MANIFEST_REVISION_LOG.json')


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 16), b''):
            h.update(c)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ U2.1.1 §3.2.E：更新 MANIFEST（保留历史哈希与修订原因）")
    print("=" * 100)

    audit = json.load(io.open(os.path.join(OUT, 'MANIFEST_AUDIT.json'),
                              encoding='utf-8'))
    targets = audit['mismatch_sample']
    print("\n  待更新条目：**%d**" % len(targets))

    # ---------- 读清单 ----------
    lines = io.open(MANIFEST, encoding='utf-8', errors='replace').read().split('\n')
    old_map = {}
    for i, line in enumerate(lines):
        m = re.match(r'^([0-9a-fA-F]{64})\s+\*?(.+)$', line)
        if m:
            p = m.group(2).strip().replace('\\', '/')
            while p.startswith('./'):
                p = p[2:]
            old_map[p] = (i, m.group(1).lower())

    # ---------- 备份旧值 ----------
    rev = dict(
        generated_at='2026-12-07',
        phase='U2.1.1 §3.2.E',
        principle='保留历史哈希与修订原因；禁止为通过校验而覆盖原始哈希',
        changes=[],
    )

    updated = 0
    for p in targets:
        if p not in old_map:
            print("  ⚠ 清单中未找到 %s（可能是新增文件）" % p)
            continue
        idx, old_hash = old_map[p]
        new_hash = sha256_file(p) if os.path.exists(p) else None
        if new_hash is None:
            print("  ⚠ 文件不存在，跳过：%s" % p)
            continue
        # 保留原行的路径部分格式
        raw = lines[idx]
        m = re.match(r'^([0-9a-fA-F]{64})(\s+\*?)(.+)$', raw)
        sep, path_part = m.group(2), m.group(3)
        lines[idx] = new_hash + sep + path_part
        updated += 1
        rev['changes'].append(dict(
            path=p, old_sha256=old_hash, new_sha256=new_hash,
            reason='U2.1.1 §3.2 修订（数字口径说明/历史统计标注/当前状态入口/两数字关系说明）',
            phase='PLAN U 3.0 U2.1.1',
        ))
        print("  ✅ %-46s %s… → %s…" % (p[:44], old_hash[:12], new_hash[:12]))

    # ---------- 写回清单 ----------
    io.open(MANIFEST, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))

    # ---------- 写修订日志 ----------
    existing = []
    if os.path.exists(REVLOG):
        existing = json.load(io.open(REVLOG, encoding='utf-8')).get('changes', [])
    rev['changes'] = existing + rev['changes']
    rev['total_revisions'] = len(rev['changes'])
    with io.open(REVLOG, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(rev, f, ensure_ascii=False, indent=2)
    print("\n-> %s（累计 %d 条修订）" % (REVLOG, rev['total_revisions']))

    # ---------- 追加 MANIFEST_README 说明 ----------
    note = """
---

## 修订记录（U2.1.1，2026-12-07）

**§3.2.E 要求的处理方式**：**发现哈希不一致时，先判断原因，再决定是否修；禁止为了让校验通过而覆盖原始哈希；保留历史哈希与修订原因。**

### 本次诊断结果（`outputs/u2111/MANIFEST_AUDIT.md`）

| 类别 | 数量 |
|---|---|
| ✅ OK | **2586** |
| ❌ MISSING（清单有、文件无）| **0** |
| ❌ HASH_MISMATCH | **4**（**全部为本轮 §3.2 修订导致**）|
| ❌ 路径重复 | **0** |
| 关键文件未列入 | **0** |

### 4 条哈希更新的明细

| 文件 | 修订原因 |
|---|---|
| `PLAN_U_2_0/week6/GOAL_ACCEPTANCE_AUDIT.md` | 新增「统计口径说明」（10 一级 / 12 子要求 / 27 证据文件）|
| `PLAN_U_2_0/week6/PLANU21_DELIVERY_INDEX.md` | 新增「16/16 vs 27/27 关系说明」+ 交付物四分类 |
| `PROJECT_STATE.md` | 追加「当前状态入口」并标注上方 P02 内容为历史记录 |
| `README.md` | 台账 325/236 → 1392/867，保留历史统计；标注「实际状态」段为 v0.3 历史 |

**★ 旧值与新值、修订原因全部保存在 `outputs/u2111/MANIFEST_REVISION_LOG.json`。**

### 未纳入清单的文件（明确声明）

**`outputs/u2111/` 下的 U2.1.1 产物（BASELINE_AUDIT.md、GIT_STATE.json、
RECONCILIATION_REPORT.md、MANIFEST_AUDIT.md 等）暂【不入 MANIFEST】。**

**理由**：它们是**本轮生成的过程性证据**，且 `MANIFEST_AUDIT.md` 自身会随诊断重跑而变化 ——
**若纳入清单会造成「清单依赖自身输出」的循环**。
**⇒ U2.1.1 验收时以 `FINAL_U21_CLOSURE_STATE.md` 为准，其哈希在验收完成后单独记录。**
"""
    mr = 'MANIFEST_README.md'
    if os.path.exists(mr):
        t = io.open(mr, encoding='utf-8', errors='replace').read()
        if '修订记录（U2.1.1' not in t:
            with io.open(mr, 'a', encoding='utf-8', newline='\n') as f:
                f.write(note)
            print("-> %s（已追加修订记录）" % mr)

    # ---------- 复核 ----------
    print("\n【复核】重跑核对（只验 4 条）")
    print("=" * 100)
    allok = True
    for c in rev['changes'][-len(targets):]:
        p = c['path']
        got = sha256_file(p) if os.path.exists(p) else None
        ok = got == c['new_sha256']
        allok &= ok
        print("  %-46s %s" % (p[:44], '✅' if ok else '**❌**'))
    print("\n  ⇒ **%s**" % ('4 条全部更新成功' if allok else '**有失败**'))
    print("  ⇒ **旧哈希已保存在 MANIFEST_REVISION_LOG.json，未被丢弃**")
    return 0 if allok else 1


if __name__ == '__main__':
    raise SystemExit(main())