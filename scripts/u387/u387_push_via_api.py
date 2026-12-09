# -*- coding: utf-8 -*-
"""
u387_push_via_api.py — 通过 GitHub API 推送分支并创建 PR
=====================================================================================
★ 为什么用 API 而不是 git push

`git push` / `git fetch` 在本环境持续失败：
  · `RPC failed; curl 56 Recv failure: Connection was reset`
  · `fetch-pack: invalid index-pack output`
而 `api.github.com` 可正常访问（实测 HTTP 200）。
⇒ 改用 GitHub REST API 逐文件提交。

★ 方法
  1. 取 main 的最新 commit SHA 作为 base
  2. 创建 blob（每个文件）
  3. 创建 tree
  4. 创建 commit
  5. 更新/创建 ref `refs/heads/research/u387-...`
  6. 创建 pull request

★ 注意
  这不是"推送本地 git 历史"，而是"用当前工作树内容重建一次提交"。
  因此 **远程分支只有 1 个提交**，本地 16 个提交的细分历史不上去。
  这是网络限制下的折衷，必须记录。

CALIBER_CARD
  C  Context      : 网络限制下完成 PR 创建（U3.87 必需项）
  A  Assumption   : api.github.com 可达；token 有效
  L  Limitation   : 丢失本地提交细分历史；只同步最终工作树
  I  Input        : outputs/u387/**、src/u387/**、scripts/u387/**、tests/u387/**
  B  Bounds       : GitHub 仓库 LittleAlety/critical-metals-research
  E  Expectation  : 分支创建 + PR 创建成功
  R Reproduce     : python scripts/u387/u387_push_via_api.py
"""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

REPO = 'LittleAlety/critical-metals-research'
BRANCH = 'research/u387-nonlinear-thermodynamic-response'
API = 'https://api.github.com'

# 要同步的路径（相对 ROOT）
GLOBS = [
    'outputs/u387',
    'src/u387',
    'scripts/u387',
    'tests/u387',
]


def get_token():
    try:
        t = subprocess.check_output(['gh', 'auth', 'token'], text=True).strip()
        if t:
            return t
    except Exception:
        pass
    return os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')


TOKEN = get_token()


def api(method, path, payload=None, retries=4):
    url = API + path
    data = json.dumps(payload).encode() if payload is not None else None
    for k in range(retries):
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header('Authorization', 'Bearer ' + TOKEN)
        req.add_header('Accept', 'application/vnd.github+json')
        req.add_header('Content-Type', 'application/json')
        req.add_header('User-Agent', 'dsh-u387')
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read().decode()
                return json.loads(body) if body else {}
        except urllib.error.HTTPError as e:
            body = e.read().decode()
            if e.code in (409, 422) and k < retries - 1:
                time.sleep(2 * (k + 1))
                continue
            raise RuntimeError('%s %s -> %d: %s' % (method, path, e.code, body[:400]))
        except Exception as e:
            if k < retries - 1:
                time.sleep(2 * (k + 1))
                continue
            raise RuntimeError('%s %s -> %s' % (method, path, e))
    raise RuntimeError('unreachable')


def collect_files():
    out = []
    for g in GLOBS:
        base = os.path.join(ROOT, g)
        if not os.path.isfile(base) and not os.path.isdir(base):
            continue
        if os.path.isfile(base):
            out.append(os.path.relpath(base, ROOT).replace(os.sep, '/'))
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames
                           if d not in ('__pycache__', '.pytest_cache')]
            for fn in filenames:
                if fn.endswith(('.pyc', '.pyo')):
                    continue
                full = os.path.join(dirpath, fn)
                out.append(os.path.relpath(full, ROOT).replace(os.sep, '/'))
    return sorted(set(out))


def main():
    if not TOKEN:
        print('NO TOKEN')
        return 1
    print('=' * 90)
    print('★ 通过 GitHub API 推送 U387')
    print('=' * 90)

    # 1. base
    ref = api('GET', '/repos/%s/git/ref/heads/main' % REPO)
    base_sha = ref['object']['sha']
    base_commit = api('GET', '/repos/%s/git/commits/%s' % (REPO, base_sha))
    base_tree = base_commit['tree']['sha']
    print('  base main = %s' % base_sha[:12])

    files = collect_files()
    print('  待上传文件: %d' % len(files))

    # 2. blobs
    tree_items = []
    n_img = 0
    for i, rel in enumerate(files):
        full = os.path.join(ROOT, rel)
        try:
            with open(full, 'rb') as fh:
                content = fh.read()
        except OSError as e:
            print('    skip %s (%s)' % (rel, e))
            continue
        # 只上传文本类；其余跳过（本仓库 U387 交付物均为文本）
        try:
            content.decode('utf-8')
        except UnicodeDecodeError:
            n_img += 1
            continue
        blob = api('POST', '/repos/%s/git/blobs' % REPO, {
            'content': content.decode('utf-8'),
            'encoding': 'utf-8',
        })
        tree_items.append({'path': rel, 'mode': '100644',
                           'type': 'blob', 'sha': blob['sha']})
        if (i + 1) % 20 == 0:
            print('    blobs %d/%d' % (i + 1, len(files)))
    print('  blobs 完成: %d（跳过非文本 %d）' % (len(tree_items), n_img))

    # 3. tree
    tree = api('POST', '/repos/%s/git/trees' % REPO,
               {'base_tree': base_tree, 'tree': tree_items})
    print('  tree = %s' % tree['sha'][:12])

    # 4. commit
    msg = (
        'U387: nonlinear thermodynamic response, low-rank emergence, '
        'and rare-earth extraction unified theory\n\n'
        'Deliverables: 10/10 required files under outputs/u387/.\n'
        'Final verdict: PARTIALLY_SUPPORTED.\n\n'
        'Key results:\n'
        '- Pre-registered criterion sigma2/sigma1 > 0.05 REFUTED: pure iid noise\n'
        '  gives 0.79-0.94 (false positive 100%); real Rank2 mean 0.617 +- 0.157.\n'
        '- Rank cap is min(m-1,n-1), not 2 (T4). Stamberga 14x15 => cap 13, so\n'
        '  Rank3/Rank4 need no extra mechanism.\n'
        '- "nonlinear => rank rises" is FALSE: f(t)=t^3 preserves rank 1 exactly.\n'
        '  Correct criterion (T3): rank = number of non-zero exponents.\n'
        '- Loading bound fixed twice: correct form 2n*[-ln(1 - n*lambda)]\n'
        '  (generations 0 and 1 were both only 56% valid).\n'
        '- Naive masked centring fabricates rank on ragged-missing data\n'
        '  (10% missing => 0.65); ALS fixes it.\n'
        '- Conservation residual silently failed at 1.5e-2 in extreme regime;\n'
        '  now 1e-14 after switching to normalised bisection.\n\n'
        'New finding (this round): Stamberga phase_ratio is UNKNOWN in the\n'
        'condition ledger, so phi=1 was an assumption. Sensitivity: phi=0.5\n'
        '=> 5/5 POSSIBLE, phi=1.0 => 2/5, phi=1.5 => 0/5. The per-pair verdict\n'
        'is therefore DESCRIPTIVE_ONLY, not SUPPORTED.\n\n'
        'Blocked: U387-F partial (M0-M2, M6-M8 not analysed; no activity data).\n\n'
        'Note: pushed via GitHub API because git push fails (RPC curl 56).\n'
        'Remote branch has one squashed commit; local history has 16.\n'
    )
    commit = api('POST', '/repos/%s/git/commits' % REPO, {
        'message': msg, 'tree': tree['sha'], 'parents': [base_sha]})
    print('  commit = %s' % commit['sha'][:12])

    # 5. ref
    try:
        api('POST', '/repos/%s/git/refs' % REPO, {
            'ref': 'refs/heads/' + BRANCH, 'sha': commit['sha']})
        print('  branch created: %s' % BRANCH)
    except RuntimeError as e:
        if 'already exists' in str(e) or '422' in str(e):
            api('PATCH', '/repos/%s/git/refs/heads/%s' % (REPO, BRANCH),
                {'sha': commit['sha'], 'force': True})
            print('  branch updated: %s' % BRANCH)
        else:
            raise

    # 6. PR
    pr_body = (
        '## PLAN U3.87 — 非线性热力学响应、低秩涌现与稀土萃取统一理论\n\n'
        '**最终判定**：`PARTIALLY_SUPPORTED`\n\n'
        '### 核心问题\n'
        '观测到的 Rank2/3 与交互符号翻转，是多个内禀机制造成的，\n'
        '还是单一低维内禀响应经质量守恒非线性映射造成的？\n\n'
        '**答案：在当前证据下不可判定**，但可排除两条错误推理。\n\n'
        '### 本 PR 的主要结果\n\n'
        '**被推翻的**\n'
        '1. 预注册判据 `σ₂/σ₁ > 0.05` —— 纯 iid 噪声 0.79–0.94，假阳性 100%\n'
        '2. 「非线性 ⇒ 秩升高」—— `f(t)=t³` 严格单调非仿射却精确保持秩 1\n'
        '3. 「秩就是 2」—— 上限是 `min(m−1,n−1)`；14×15 可达 13\n'
        '4. 「单参数塌缩」—— 同 λ 下跨 5.7 个数量级\n'
        '5. 负载上界公式的**两代**错误（各 56% 有效 → 第 2 代 100%）\n\n'
        '**被修正的**\n'
        '- 守恒残差在极端参数下静默失效（1.5e-2 → 1e-14）\n'
        '- 朴素掩码中心化在参差缺失下伪造秩（10% 缺失 ⇒ 0.65）\n'
        '- `capacity_limit_D` 丢 φ（φ=10 时高估 566.7%）\n\n'
        '**新增发现**\n'
        '- Stamberga 的 `phase_ratio` 在条件台账中为 **UNKNOWN**，\n'
        '  U387-C 的 φ=1 是**假设**。敏感性：φ=0.5 → 5/5 POSSIBLE；\n'
        '  φ=1.0 → 2/5；φ=1.5 → 0/5。⇒ 逐对判定降级为 `DESCRIPTIVE_ONLY`。\n\n'
        '### 交付物\n'
        '`outputs/u387/` 下 10 项必需交付物齐备，SHA256SUMS 覆盖 115 文件。\n'
        '证据矩阵 42 条，验收清单 44 项（42 PASS / 2 FAIL）。\n\n'
        '### ★ 未合并说明\n'
        '按 PLAN 要求：**创建 PR 但未经授权与独立复审不合并 main**。\n'
        '两次独立审查（含盲态）已完成，但均为同一团队内成员，\n'
        '不构成外部独立复审。\n\n'
        '### ★ 技术限制说明\n'
        '`git push` 在本环境持续失败（`RPC failed; curl 56`），\n'
        '改用 GitHub API 重建提交。**远程只有 1 个压缩提交，本地有 16 个细分提交**，\n'
        '本地完整历史保留在 `research/u387-nonlinear-thermodynamic-response` 分支。\n'
    )
    try:
        pr = api('POST', '/repos/%s/pulls' % REPO, {
            'title': 'U387: 非线性热力学响应与低秩涌现（PARTIALLY_SUPPORTED）',
            'head': BRANCH, 'base': 'main', 'body': pr_body})
        print('  PR #%d created: %s' % (pr['number'], pr['html_url']))
        return 0
    except RuntimeError as e:
        if 'already exists' in str(e):
            print('  PR 已存在，跳过创建')
            return 0
        raise


if __name__ == '__main__':
    sys.exit(main())