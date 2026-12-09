# -*- coding: utf-8 -*-
"""
u386_sha256sums.py — U386 输入/产出哈希清单
=====================================================================================
CALIBER_CARD
  C  Context      : PLAN U3.86 要求「每个数据文件必须具有来源信息和 SHA256」。
                    ★ 本脚本对 outputs/u386/ 与关键输入做哈希，并分别登记：
                      · INPUT   （冻结的 U37 数据）
                      · OUTPUT  （本轮产出）
                      · HISTORY （从远端拉取的 U38/U385 文档）
  A  Assumption   : 只对文件做 SHA256，不解释内容。
  L. Limitation   : 不含 research/ 下的渲染图（体积大且非结论依据）。
  I  Input        : outputs/u37/, PLAN_C/raw/tables/, outputs/u386/, outputs/u38/
  B  Bounds       : 写 outputs/u386/U386_INPUT_SHA256SUMS 与 U386_SHA256SUMS
  E  Expectation  : 三类清单，路径+哈希+字节数。
  R  Reproduce    : python scripts/u386/u386_sha256sums.py
"""
import hashlib
import io
import os

OUT = os.path.join('outputs', 'u386')

INPUTS = [
    ('outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv', 'frozen U37 matrix (wide)'),
    ('outputs/u37/U37_DISTRIBUTION_MATRIX.csv', 'frozen U37 matrix (long)'),
    ('outputs/u37/U37_CROSS_LIGANDPAIR_CHECK.csv', 'frozen U37 common-pair result'),
    ('outputs/u37/U37_CROSS_SOURCE_CHECK.csv', 'frozen U37 aggregate check'),
    ('outputs/u37/U37_STATS.json', 'frozen U37 stats'),
    ('PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv',
     'frozen Mowafy transcription'),
    ('outputs/u38/U38_RESEARCH_PLAN.md', 'history U38'),
    ('outputs/u38/U381_REACTION_EQUATION_AUDIT.md', 'history U381'),
    ('outputs/u38/U382_STOICHIOMETRY_EVIDENCE.csv', 'history U382'),
    ('outputs/u38/U383_MIXED_SPECIES_MODEL.md', 'history U383'),
    ('outputs/u38/U384_IDENTIFIABILITY.md', 'history U384'),
    ('outputs/u38/U385_SOURCE_CONDITIONED_IDENTIFIABILITY.md', 'history U385'),
    ('outputs/u38/u383_mixed_species_model.py', 'history U383 code'),
    ('outputs/u38/u385_validate_u37_cross_pair.py', 'history U385 code'),
]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def main():
    os.makedirs(OUT, exist_ok=True)

    # ---- INPUT ----
    p = os.path.join(OUT, 'U386_INPUT_SHA256SUMS')
    n = 0
    with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# PLAN U3.86 冻结输入（U37/U38/U385）SHA256\n")
        f.write("# 生成: 2026-12-09\n")
        f.write("# 格式: sha256  bytes  path  # role\n\n")
        for path, role in INPUTS:
            if not os.path.exists(path):
                f.write("# MISSING %s (%s)\n" % (path, role))
                continue
            f.write("%s  %d  %s  # %s\n"
                    % (sha(path), os.path.getsize(path), path, role))
            n += 1
    print("-> %s (%d 输入)" % (p, n))

    # ---- OUTPUT ----
    p2 = os.path.join(OUT, 'U386_SHA256SUMS')
    files = []
    for dp, dn, fns in os.walk(OUT):
        dn[:] = [d for d in dn if d != '__pycache__']
        for fn in fns:
            if fn in ('U386_SHA256SUMS', 'U386_INPUT_SHA256SUMS'):
                continue
            files.append(os.path.join(dp, fn))
    files.sort()
    with io.open(p2, 'w', encoding='utf-8', newline='\n') as f:
        f.write("# PLAN U3.86 outputs SHA256\n")
        for fp in files:
            rel = os.path.relpath(fp, OUT).replace('\\', '/')
            f.write("%s  %8d  %s\n" % (sha(fp), os.path.getsize(fp), rel))
    print("-> %s (%d 文件)" % (p2, len(files)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())