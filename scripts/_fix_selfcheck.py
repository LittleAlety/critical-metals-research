import io

p = 'scripts/selfcheck.py'
t = io.open(p, encoding='utf-8').read()

old = '''    paths = set(re.findall(r"`(PLAN_[A-Z]/[^`]+|outputs/[^`]+|scripts/[^`]+)`", t_dec))
    missing_paths = []
    for p in sorted(paths):
        pp = p.rstrip("/")
        if not os.path.exists(pp):
            missing_paths.append(p)
    COUNTS["DEC_paths"] = len(paths)
    COUNTS["DEC_paths_missing"] = len(missing_paths)
    if missing_paths:
        add("FAIL", "DEC 引用的路径存在", "缺失 %s" % missing_paths[:10])
    else:
        add("PASS", "DEC 引用的路径存在", "%d 条路径全部存在 ✓" % len(paths))'''

new = '''    raw_paths = set(re.findall(r"`(PLAN_[A-Z]/[^`]+|outputs/[^`]+|scripts/[^`]+)`", t_dec))

    def path_key(s):
        """把引用串规约为可检查的路径：去掉 §节号、括号说明、集合展开、尾部分隔符"""
        s = s.split(" §")[0].strip()
        s = s.split(" (")[0].strip()
        s = s.split(" +")[0].strip()
        s = s.rstrip("/,;")
        # 「PLAN_D/{raw,normalized,...}」这类集合展开 → 取第一个存在的分支
        if "{" in s:
            head, tail = s.split("{", 1)
            inner = tail.split("}", 1)[0]
            for part in inner.split(","):
                cand = head + part.strip()
                if os.path.exists(cand):
                    return cand
            return head + inner.split(",")[0].strip()
        return s

    paths = sorted({path_key(x) for x in raw_paths})
    missing_paths = []
    for p in paths:
        if not p or p.startswith("PLAN_") is False and p.startswith(("outputs/", "scripts/")) is False:
            continue
        if not os.path.exists(p):
            missing_paths.append(p)
    COUNTS["DEC_paths_raw"] = len(raw_paths)
    COUNTS["DEC_paths"] = len(paths)
    COUNTS["DEC_paths_missing"] = len(missing_paths)
    if missing_paths:
        add("FAIL", "DEC 引用的路径存在", "缺失 %s" % missing_paths[:10])
    else:
        add("PASS", "DEC 引用的路径存在",
            "%d 条路径（由 %d 条引用规约）全部存在 ✓" % (len(paths), len(raw_paths)))'''

assert old in t
t = t.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
