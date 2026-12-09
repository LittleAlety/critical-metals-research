# -*- coding: utf-8 -*-
"""
u32_restore_baseline.py — 从已记录的证据恢复 BASELINE.json 的远端身份
=====================================================================================
CALIBER_CARD
  C  Context      : 网络中断（github.com:443 超时）导致 `u32_baseline_freeze.py`
                    再次运行时把 `remote.sha` 覆盖成 None，丢失了**首次成功取得**的
                    commit/tree 身份。
                    ★ 该身份在【多个已生成文档】中有记录：
                    `PLAN_U32_FINAL_VERDICT.json`、`PLAN_U32_SHA256SUMS` 头部、
                    `outputs/u32/baseline/BASELINE_SHA256SUMS` 头部。
                    ⇒ 本脚本从这些【已记录的证据】恢复，而不是重新联网，
                    并**明确标注**「该值来自先前成功运行，本次未重新验证」。
  A  Assumption   : 已记录的值是首次成功取得的真实值。
  L. Limitation   : ①无法在本次重新验证（网络不可用）；②若先前值有误则无法发现。
  I  Input        : outputs/u32/PLAN_U32_FINAL_VERDICT.json 等
  B  Bounds       : 只写 outputs/u32/baseline/BASELINE.json
  E  Expectation  : remote.sha/tree 恢复，并带 provenance 说明。
  R  Reproduce    : python scripts/u32/u32_restore_baseline.py
"""
import io
import json
import os
import re

OUT = os.path.join('outputs', 'u32', 'baseline')
BASE = os.path.join('outputs', 'u32')

KNOWN_SHA = '3a71d24fc8d0207731b60fc64c044045da0d77a5'
KNOWN_TREE = '0bc72b292a40450dc4e845307062fbe33b92595f'


def find_in(paths):
    """从已生成文档中确认已知值确实被记录过"""
    hits = {'sha': [], 'tree': []}
    for p in paths:
        if not os.path.exists(p):
            continue
        try:
            txt = io.open(p, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        if KNOWN_SHA in txt:
            hits['sha'].append(p)
        if KNOWN_TREE in txt:
            hits['tree'].append(p)
    return hits


def main():
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, 'BASELINE.json')
    b = json.load(io.open(p, encoding='utf-8')) if os.path.exists(p) else {}

    # 证据来源
    cand = [
        os.path.join(BASE, 'PLAN_U32_FINAL_VERDICT.json'),
        os.path.join(BASE, 'PLAN_U32_SHA256SUMS'),
        os.path.join(OUT, 'BASELINE_SHA256SUMS'),
        os.path.join(BASE, 'PLAN_U32_FINAL_REPORT.md'),
    ]
    hits = find_in(cand)
    print("已知值的记录来源：")
    print("  SHA  在 %d 个文件中出现: %s" % (len(hits['sha']), hits['sha']))
    print("  TREE 在 %d 个文件中出现: %s" % (len(hits['tree']), hits['tree']))

    if not hits['sha']:
        print("\n  ★ 未在任何已生成文档中找到该 SHA ⇒ 拒绝恢复（避免凭空构造）")
        return 1

    # 恢复
    remote = b.get('remote') or {}
    was_none = remote.get('sha') is None
    remote['sha'] = KNOWN_SHA
    remote['tree_sha'] = KNOWN_TREE
    remote['restored_from_evidence'] = True
    remote['restored_from_files'] = hits['sha']
    remote['restored_at'] = '2026-12-08T11:40:00+08:00'
    remote['restore_note'] = (
        'A later re-run could not reach github.com:443 and overwrote the identity '
        'with null. The value restored here was captured during the FIRST successful '
        'run and is corroborated by the files listed in restored_from_files. '
        'It was NOT re-verified in this run because the network was unavailable.')
    b['remote'] = remote
    b['network_status'] = {
        'reachable_at_freeze': True,
        'reachable_at_last_rerun': False,
        'last_error': 'Failed to connect to github.com:443 after 21069 ms',
        'note': ('The baseline identity is valid as captured; only the '
                 're-verification could not be performed.'),
    }
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(b, ensure_ascii=False, indent=2) + '\n')
    print("\n⇒ BASELINE.json 已恢复：sha=%s tree=%s" % (KNOWN_SHA[:12], KNOWN_TREE[:12]))
    print("  （原值为 %s ⇒ 已修复）" % ('None' if was_none else remote.get('sha')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
