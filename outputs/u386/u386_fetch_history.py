# -*- coding: utf-8 -*-
"""
u386_fetch_history.py — 从 GitHub 拉取 U38/U385/U386 历史文件到本地（只读获取）
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U3.86 要求先阅读 U3.8 / U3.85 历史工作。这些文件在远端研究分支上，
                    本地 main 没有。git fetch 因网络/索引问题失败（invalid index-pack），
                    ⇒ 改用 GitHub contents API 逐个取回，写入工作区供阅读与引用。
                    ★ 只拉取【文本类】历史文档与脚本；不改动 main；不覆盖任何冻结数据。
  A  Assumption   : 这些分支的历史文件是文本（md/py/csv）。
  L. Limitation   : API 取回的是内容副本，不是 git 对象；本地不建立分支。
  I  Input        : GitHub API
  B  Bounds       : 写 outputs/u38/ 与 outputs/u386/literature/
  E  Expectation  : 6+3 个历史文件落地，SHA256 记录。
  R  Reproduce    : python scripts/u386/u386_fetch_history.py
"""
import base64
import hashlib
import io
import json
import os
import subprocess
import time
import urllib.request

OWNER = 'LittleAlety'
REPO = 'critical-metals-research'
OUT38 = os.path.join('outputs', 'u38')
OUT386L = os.path.join('outputs', 'u386', 'literature')

TARGETS = {
    'research/u38-speciation-thermodynamics-20261209': [
        'outputs/u38/U38_RESEARCH_PLAN.md',
        'outputs/u38/U381_REACTION_EQUATION_AUDIT.md',
        'outputs/u38/U382_STOICHIOMETRY_EVIDENCE.csv',
        'outputs/u38/U383_MIXED_SPECIES_MODEL.md',
        'outputs/u38/U384_IDENTIFIABILITY.md',
        'outputs/u38/u383_mixed_species_model.py',
        'outputs/u38/tests/test_u383_mixed_species_model.py',
    ],
    'research/u385-source-conditioned-identifiability-20261209': [
        'outputs/u38/U385_SOURCE_CONDITIONED_IDENTIFIABILITY.md',
        'outputs/u38/u385_validate_u37_cross_pair.py',
    ],
    'research/u386-source-conditioned-cpfe-plan-20261209': [
        'outputs/u38/U386_RESEARCH_PLAN.md',
    ],
}


def tok():
    return subprocess.run(['gh', 'auth', 'token'], capture_output=True,
                          text=True).stdout.strip()


TOK = tok()


def api(p, t=5):
    for a in range(t):
        try:
            r = urllib.request.Request('https://api.github.com' + p)
            r.add_header('Authorization', 'Bearer ' + TOK)
            r.add_header('Accept', 'application/vnd.github+json')
            return json.load(urllib.request.urlopen(r, timeout=120))
        except Exception:
            if a == t - 1:
                raise
            time.sleep(3 * (a + 1))


def main():
    os.makedirs(OUT38, exist_ok=True)
    os.makedirs(OUT386L, exist_ok=True)
    rows = []
    for br, paths in TARGETS.items():
        ref = api('/repos/%s/%s/git/ref/heads/%s' % (OWNER, REPO, br))
        sha = ref['object']['sha']
        c = api('/repos/%s/%s/git/commits/%s' % (OWNER, REPO, sha))
        tree = api('/repos/%s/%s/git/trees/%s?recursive=1'
                   % (OWNER, REPO, c['tree']['sha']))
        blobs = {x['path']: x['sha'] for x in tree['tree'] if x['type'] == 'blob'}
        print("=== %s (%s)" % (br, sha[:10]))
        for p in paths:
            if p not in blobs:
                print("   MISS %s" % p)
                continue
            b = api('/repos/%s/%s/git/blobs/%s' % (OWNER, REPO, blobs[p]))
            raw = base64.b64decode(b['content'])
            local = os.path.join('outputs', 'u38', os.path.basename(p))
            io.open(local, 'wb').write(raw)
            h = hashlib.sha256(raw).hexdigest()
            rows.append((br, sha, p, os.path.basename(p), len(raw), h))
            print("   OK %-52s %6d B" % (os.path.basename(p), len(raw)))
        # 同时把 U385/U386 文档存一份到 literature/
        for p in paths:
            if 'U385' in p or 'U386' in p:
                src = os.path.join('outputs', 'u38', os.path.basename(p))
                if os.path.exists(src):
                    io.open(os.path.join(OUT386L, os.path.basename(p)),
                            'wb').write(io.open(src, 'rb').read())
        print()
    p = os.path.join(OUT386L, 'HISTORY_FILES_SHA256.tsv')
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# branch\tcommit\tremote_path\tlocal_name\tbytes\tsha256\n")
        for r in rows:
            f.write('\t'.join(str(x) for x in r) + '\n')
    print("-> %s (%d 文件)" % (p, len(rows)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())