# -*- coding: utf-8 -*-
"""把 DECISIONS.md 中「一个反引号包多个路径」拆成「每个路径单独反引号」"""
import io
import re

P = 'DECISIONS.md'
src = io.open(P, encoding='utf-8').read()

# 匹配 `path1; path2; ...` 这种形式（反引号内以分号分隔的多个路径）
pat = re.compile(r'`([^`\n]*?\.(?:md|json|csv|py|sh|txt|sha256)[^`\n]*?)`')


def split_one(m):
    inner = m.group(1)
    # 只在「分号 + 看起来像路径」处切分
    parts = re.split(r';\s*(?=(?:outputs|scripts|docs|PLAN_|scihub|data|external)[/A-Za-z0-9_])',
                     inner)
    parts = [p.strip() for p in parts if p.strip()]
    if len(parts) <= 1:
        return m.group(0)
    return ' ; '.join('`%s`' % p for p in parts)


new = pat.sub(split_one, src)
n_changes = sum(1 for a, b in zip(src.split('\n'), new.split('\n')) if a != b)

if new != src:
    io.open(P, 'w', encoding='utf-8', newline='\n').write(new)
    print("rewrote %s ; changed lines: %d" % (P, n_changes))
else:
    print("no change needed")
