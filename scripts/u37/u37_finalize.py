# -*- coding: utf-8 -*-
"""u37_finalize.py — U37 交付物清单与 SHA256SUMS"""
import hashlib
import io
import os

OUT = os.path.join('outputs', 'u37')
REQUIRED = [
    'U37_RESEARCH_PLAN.md', 'U37_SOURCE_REGISTER.csv',
    'U37_LIGAND_IDENTITY_AUDIT.csv', 'U37_EXPERIMENTAL_CONDITIONS.csv',
    'U37_DISTRIBUTION_MATRIX.csv', 'U37_DATA_PROVENANCE.json',
    'U37_MATRIX_RECONSTRUCTION.py', 'U37_DOUBLE_DIFFERENCE.py',
    'U37_LOW_RANK_VALIDATION.py', 'U37_VALIDATION_REPORT.md',
    'U37_FINAL_VERDICT.md',
]


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def main():
    print("=" * 80)
    print("★ U37 交付物检查")
    print("=" * 80)
    miss = 0
    for f in REQUIRED:
        p = os.path.join(OUT, f)
        ok = os.path.exists(p)
        if not ok:
            miss += 1
        print("  %s %-42s %s" % ('OK ' if ok else 'MISS', f,
                                 (str(os.path.getsize(p)) + ' B') if ok else ''))
    print("\n  缺失 %d / %d" % (miss, len(REQUIRED)))

    # 额外产出
    extra = [f for f in sorted(os.listdir(OUT))
             if f not in REQUIRED and not f.endswith('SHA256SUMS')]
    print("\n  附加产出:")
    for f in extra:
        print("    %-42s %d B" % (f, os.path.getsize(os.path.join(OUT, f))))

    # 写 SHA256SUMS（最后，避免自指）
    p = os.path.join(OUT, 'U37_SHA256SUMS')
    files = sorted(f for f in os.listdir(OUT)
                   if f != 'U37_SHA256SUMS' and os.path.isfile(os.path.join(OUT, f)))
    with io.open(p, 'w', encoding='ascii', newline='\n') as fh:
        fh.write("# U3.7 outputs SHA256\n")
        for f in files:
            fh.write("%s  %s\n" % (sha(os.path.join(OUT, f)), f))
    print("\n-> %s (%d 文件)" % (p, len(files)))
    return 0 if miss == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())