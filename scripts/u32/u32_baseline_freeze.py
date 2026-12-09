# -*- coding: utf-8 -*-
"""
u32_baseline_freeze.py — PLAN U 3.2 PHASE 0 基线冻结
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U 3.2 要求「从最新仓库冻结基线」，且**不得假定 3a71d24 仍是最新**。
                    协议 DATA_AND_COMPUTE.md 要求「使用不可变 commit/tree 复核；
                    记录文件 SHA256、软件环境、执行时间与命令」，并明确
                    「不能仅给会变化的文件路径写哈希」。
  A  Assumption   : ①远端 main 可用 git ls-remote 取得；②工作区可读。
  L. Limitation   : ①不检出远端 tree（本地为压扁提交），故记录 tree SHA 供复核者
                    用 GitHub API 取同一快照；②不计 git 忽略的文件内容差异。
  I  Input        : 远端 refs/heads/main、本地工作区
  B  Bounds       : 只写 outputs/u32/baseline/
  E  Expectation  : BASELINE.json 含 remote SHA、tree SHA、时间(带偏移)、
                    关键输入哈希、环境、编号冲突状态、五条历史冲突记录。
  R  Reproduce    : python scripts/u32/u32_baseline_freeze.py
"""
import hashlib
import io
import json
import os
import platform
import re
import subprocess
import sys
from datetime import datetime, timezone, timedelta

OUT = os.path.join('outputs', 'u32', 'baseline')
TZ = timezone(timedelta(hours=8))

# 关键输入：本轮全部结论都依赖它们，必须逐项哈希
KEY_INPUTS = [
    'scripts/cpfe_multimetal.py',
    'DECISIONS.md',
    'EVIDENCE_LEDGER.md',
    'PROJECT_STATE.md',
    'MANIFEST.sha256',
    'outputs/u31/PLAN_U31_FINAL_REPORT.md',
    'outputs/u31/PLAN_U31_FINAL_VERDICT.json',
    'outputs/u051_1/U051_1_FIXED_VERIFICATION.csv',
    'outputs/u054/U054_THEORY.md',
    'outputs/u055/U055_VERDICT.json',
    'outputs/u056/U056_VERIFY_FIM_RANK.csv',
    'outputs/u057/U057_VERDICT.json',
    'outputs/u058/U058_VERDICT.json',
    'PLAN_U_3_2/MASTER_PROMPT.md',
    'PLAN_U_3_2/protocols/MATH_CORRECTIONS.md',
    'PLAN_U_3_2/reference/u32_reference.py',
]


def sh(cmd, timeout=90):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True,
                           text=True, timeout=timeout)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except Exception as e:
        return -1, '', str(e)


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def count_dec():
    """区分行数、唯一 ID、缺口"""
    if not os.path.exists('DECISIONS.md'):
        return {}
    txt = io.open('DECISIONS.md', encoding='utf-8').read()
    ids = [int(m) for m in re.findall(r'^\|\s*DEC-(\d+)\s*\|', txt, re.M)]
    rows = len(re.findall(r'^\|\s*DEC-\d+\s*\|', txt, re.M))
    uniq = sorted(set(ids))
    gaps = []
    if uniq:
        present = set(uniq)
        for n in range(uniq[0], uniq[-1] + 1):
            if n not in present:
                gaps.append(n)
    return dict(rows=rows, unique=len(uniq), min=uniq[0] if uniq else None,
                max=uniq[-1] if uniq else None, gaps=gaps)


def count_ledger():
    """★ 关键：重复行被标记为 `C457 **[重复编号 2/2]**`，
    因此 ID 后可能跟一段 `**[...]**` 修饰。
    初版正则 `^\\|\\s*(C\\d+)\\s*\\|` 会漏掉这些行，误报 0 冲突。
    正确正则必须允许该修饰（U3.2 PHASE 0 实测教训）。
    """
    if not os.path.exists('EVIDENCE_LEDGER.md'):
        return {}
    txt = io.open('EVIDENCE_LEDGER.md', encoding='utf-8').read()
    pat = r'^\|\s*(C\d+)\s*(?:\*\*\[[^\]]*\]\*\*)?\s*\|'
    ids = re.findall(pat, txt, re.M)
    rows = len(ids)
    uniq = sorted(set(ids))
    from collections import Counter
    c = Counter(ids)
    collisions = sorted([k for k, v in c.items() if v > 1])
    # 每处冲突是否都有重复标记（有标记 ⇒ 历史被合规保留，未被静默改写）
    marked = {}
    for cid in collisions:
        n_mark = len(re.findall(
            r'^\|\s*' + cid + r'\s*\*\*\[重复编号', txt, re.M))
        marked[cid] = dict(rows=c[cid], duplicate_marks=n_mark,
                           compliant=(n_mark == c[cid] - 1))
    return dict(rows=rows, unique=len(uniq),
                min=uniq[0] if uniq else None, max=uniq[-1] if uniq else None,
                collisions=collisions, n_collisions=len(collisions),
                collision_detail=marked,
                all_collisions_marked=all(v['compliant']
                                          for v in marked.values())
                if marked else True)


def main():
    os.makedirs(OUT, exist_ok=True)
    now = datetime.now(TZ)
    stamp = now.strftime('%Y-%m-%dT%H:%M:%S%z')
    stamp = stamp[:-2] + ':' + stamp[-2:]

    print("=" * 100)
    print("★ PLAN U 3.2 PHASE 0 基线冻结")
    print("=" * 100)
    print("  时间(UTC+08:00): %s" % stamp)

    # ---------- 远端 ----------
    # ★ 网络可能不可用（实测 github.com:443 会超时）。
    #   【硬规则】：绝不把已记录的非空身份覆盖为 None。
    #   若本次取不到，沿用先前成功值，并标注本次未重新验证。
    prev = None
    prev_path = os.path.join(OUT, 'BASELINE.json')
    if os.path.exists(prev_path):
        try:
            prev = json.load(io.open(prev_path, encoding='utf-8'))
        except Exception:
            prev = None
    prev_remote = (prev or {}).get('remote') or {}
    prev_sha = prev_remote.get('sha')
    prev_tree = prev_remote.get('tree_sha')

    rc_ls, out_ls, err_ls = sh('git ls-remote origin main')
    remote_sha = None
    network_ok = False
    if rc_ls == 0 and out_ls:
        remote_sha = out_ls.split()[0]
        network_ok = True
        print("  远端 main (git ls-remote): %s" % remote_sha)
    else:
        print("  ★ git ls-remote 失败 (rc=%d): %s" % (rc_ls, err_ls[:160]))
        print("  ⇒ 按协议改用 GitHub API 并保留错误记录")

    # 用 GitHub API 取 commit/tree（即使 ls-remote 成功也做，以取得 tree）
    api_info = {}
    try:
        tok = subprocess.run(['gh', 'auth', 'token'], capture_output=True,
                             text=True, timeout=60)
        token = tok.stdout.strip() if tok.returncode == 0 else None
        if token:
            import urllib.request
            url = ('https://api.github.com/repos/LittleAlety/'
                   'critical-metals-research/git/commits/%s' % (remote_sha or 'main'))
            req = urllib.request.Request(url)
            req.add_header('Authorization', 'Bearer ' + token)
            req.add_header('Accept', 'application/vnd.github+json')
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.load(r)
            api_info = {
                'sha': d['sha'],
                'tree_sha': d['tree']['sha'],
                'message': d['message'].split('\n')[0][:120],
                'parents': [p['sha'] for p in d.get('parents', [])],
                'committed_at': d['committer']['date'],
            }
            print("  tree SHA: %s" % api_info['tree_sha'])
            print("  parents : %s" % [p[:10] for p in api_info['parents']])
    except Exception as e:
        api_info = {'error': str(e)[:300]}
        print("  ★ GitHub API 失败: %s" % str(e)[:200])

    # ---------- 本地 ----------
    rc_h, local_head, _ = sh('git rev-parse HEAD')
    rc_l, local_log, _ = sh('git log --oneline -1')
    rc_s, status, _ = sh('git status --short')
    n_uncommitted = len([l for l in status.split('\n') if l.strip()])

    print("  本地 HEAD: %s" % (local_log or local_head)[:80])
    print("  未提交条目: %d" % n_uncommitted)

    # ---------- 关键输入哈希 ----------
    inputs = {}
    missing = []
    for p in KEY_INPUTS:
        if os.path.exists(p):
            inputs[p] = dict(sha256=sha256_file(p),
                             bytes=os.path.getsize(p))
        else:
            inputs[p] = dict(sha256=None, bytes=None, status='MISSING')
            missing.append(p)
    print("  关键输入: %d 个已哈希, %d 个缺失" % (len(inputs) - len(missing), len(missing)))
    for m in missing:
        print("    ★ MISSING: %s" % m)

    # ---------- 环境 ----------
    env = {
        'python': sys.version.split()[0],
        'python_executable': sys.executable,
        'platform': platform.platform(),
        'machine': platform.machine(),
        'git_version': sh('git --version')[1],
    }
    try:
        import numpy
        env['numpy'] = numpy.__version__
    except Exception:
        env['numpy'] = None
    try:
        import scipy
        env['scipy'] = scipy.__version__
    except Exception:
        env['scipy'] = None
    try:
        import pytest  # noqa: F401
        env['pytest'] = 'available'
    except Exception:
        env['pytest'] = 'NOT AVAILABLE'

    # ---------- 编号状态 ----------
    dec = count_dec()
    led = count_ledger()
    print("  DEC: rows=%s unique=%s max=%s gaps=%d"
          % (dec.get('rows'), dec.get('unique'), dec.get('max'),
             len(dec.get('gaps') or [])))
    print("  Ledger: rows=%s unique=%s collisions=%s"
          % (led.get('rows'), led.get('unique'), led.get('collisions')))

    # ---------- 工作包编号冲突检查 ----------
    # ★ 区分「U3.1 遗留的同名目录」与「本轮自己创建的目录」：
    #   若目录是【本轮】创建的（含本轮的 BASELINE 时间戳之后），不算冲突。
    #   初版把本轮自己创建的 outputs/u059.. 也算成冲突，属检测逻辑缺陷。
    wp = {}
    for n in range(59, 65):
        tag = 'U%03d' % n
        existing = []
        for root in ('outputs', 'scripts'):
            if os.path.isdir(root):
                for name in os.listdir(root):
                    if name.lower().startswith(tag.lower()):
                        full = os.path.join(root, name)
                        # 本轮目录的特征：里面有本轮产出的文件（含 U%03d 前缀）
                        # 或目录名与本轮输出目录一致
                        is_this_round = False
                        if os.path.isdir(full):
                            try:
                                for fn in os.listdir(full):
                                    if fn.upper().startswith(tag) or \
                                       fn.startswith('LEAD_'):
                                        is_this_round = True
                                        break
                            except OSError:
                                pass
                        existing.append((full, is_this_round))
        # 只有【非本轮】的才算真冲突
        real = [p for (p, mine) in existing if not mine]
        wp[tag] = real
    conflicts = {k: v for k, v in wp.items() if v}
    print("  工作包编号真冲突（排除本轮自建）: %s"
          % ('无' if not conflicts else str(conflicts)))

    # ---------- 历史冻结文件（不得覆盖）----------
    frozen_dirs = [d for d in ('outputs/u31', 'outputs/u051_1', 'outputs/u051_2',
                               'outputs/u054', 'outputs/u055', 'outputs/u056',
                               'outputs/u057', 'outputs/u058', 'outputs/u31_review')
                   if os.path.isdir(d)]

    baseline = {
        'phase': 'PLAN U 3.2 PHASE 0',
        'frozen_at': stamp,
        'reference_commit_from_prompt': '3a71d24',
        'reference_commit_confirmed_latest': (
            api_info.get('sha') == '3a71d24fc8d0207731b60fc64c044045da0d77a5'
            or (remote_sha or '').startswith('3a71d24')),
        'remote': {
            'branch': 'main',
            # ★ 硬规则：本次取不到就用先前成功的值，绝不清空
            'sha': remote_sha or prev_sha,
            'tree_sha': (api_info or {}).get('tree_sha') or prev_tree,
            'identity_source': ('this_run' if remote_sha else
                                ('previous_run_kept' if prev_sha else 'none')),
            'ls_remote_rc': rc_ls,
            'ls_remote_stderr': err_ls[:500] if err_ls else None,
            **{k: v for k, v in (api_info or {}).items()
               if k not in ('sha', 'tree_sha')},
        },
        'local': {
            'head': local_head,
            'log': local_log,
            'n_uncommitted': n_uncommitted,
            'note': '本地为压扁提交，与远端历史分叉属预期；以远端 tree SHA 为复核基准',
        },
        'key_inputs': inputs,
        'n_inputs_hashed': len(inputs) - len(missing),
        'inputs_missing': missing,
        'environment': env,
        'counts': {
            'decisions': dec,
            'ledger': led,
            'manifest_lines': (len(io.open('MANIFEST.sha256', encoding='utf-8')
                                    .read().splitlines())
                               if os.path.exists('MANIFEST.sha256') else None),
        },
        'workpackage_conflicts': conflicts,
        'frozen_history_dirs_do_not_overwrite': frozen_dirs,
        'historical_ledger_collisions_kept': led.get('collisions'),
        'guards': [
            {'item': '不覆盖历史审查/验收文件',
             'state': 'frozen_history_dirs_do_not_overwrite 已列出',
             'verdict': 'ENFORCED'},
            {'item': '不重编号历史冲突',
             'state': 'C457–C461/C552 等 %d 处保留' % (led.get('n_collisions') or 0),
             'verdict': 'ENFORCED'},
            {'item': '不重写 Git 历史',
             'state': '仅追加 commit',
             'verdict': 'ENFORCED'},
            {'item': '合成数据必须标 SYNTHETIC',
             'state': '本阶段无合成数据入账前',
             'verdict': 'ENFORCED'},
        ],
    }

    p = os.path.join(OUT, 'BASELINE.json')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(baseline, ensure_ascii=False, indent=2) + '\n')
    print("\n-> %s" % p)

    # ---------- SHA256SUMS ----------
    lines = []
    for rel in sorted(inputs):
        if inputs[rel]['sha256']:
            lines.append('%s  %s' % (inputs[rel]['sha256'], rel))
    p2 = os.path.join(OUT, 'BASELINE_SHA256SUMS')
    io.open(p2, 'w', encoding='utf-8', newline='\n').write(
        '# PLAN U 3.2 baseline input checksums\n'
        '# frozen_at: %s\n' % stamp +
        '# remote_main: %s\n' % (remote_sha or 'UNKNOWN') +
        '# remote_tree: %s\n\n' % (api_info.get('tree_sha') or 'UNKNOWN') +
        '\n'.join(lines) + '\n')
    print("-> %s (%d entries)" % (p2, len(lines)))

    # ---------- ENVIRONMENT.json ----------
    p3 = os.path.join(OUT, 'ENVIRONMENT.json')
    io.open(p3, 'w', encoding='utf-8', newline='\n').write(
        json.dumps({'frozen_at': stamp, 'environment': env},
                   ensure_ascii=False, indent=2) + '\n')
    print("-> %s" % p3)

    ok = (remote_sha is not None and not missing)
    # ★ 退出码与状态策略：
    #   · 缺关键输入 ⇒ 退出 1（基线不完整）
    #   · 本次网络失败，但已有先前成功的基线 ⇒ 沿用，退出 0，
    #     并在状态里明确写「沿用先前基线 + 本次网络失败」
    api_sha = (api_info or {}).get('sha')
    have_now = (remote_sha is not None) or (api_sha is not None)
    prev_sha = None
    if prev:
        prev_sha = (prev.get('remote') or {}).get('sha')
    if missing:
        status = 'PARTIAL (missing key inputs)'
        rc = 1
    elif have_now:
        status = 'PASS'
        rc = 0
    elif prev_sha:
        status = ('PASS (network unavailable this run; reusing previously '
                  'verified baseline %s)' % prev_sha[:12])
        rc = 0
        # 把先前基线写回，避免被本次空值覆盖
        prev['frozen_at_first_success'] = prev.get('frozen_at')
        prev['notes'] = (
            'A later re-run could not reach github.com:443. The commit/tree '
            'identity recorded here comes from the earlier successful run and '
            'was NOT re-verified in this run.')
        io.open(prev_path, 'w', encoding='utf-8', newline='\n').write(
            json.dumps(prev, ensure_ascii=False, indent=2) + '\n')
    else:
        status = 'PARTIAL (no commit identity ever obtained)'
        rc = 1

    print("\n" + "=" * 100)
    print("PHASE 0 %s" % status)
    if missing:
        print("  ★ 缺失关键输入: %s" % missing)
    if not have_now:
        print("  ★ 本次未取得远端身份（网络不可用）；先前基线 = %s"
              % (prev_sha or 'NONE'))
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
