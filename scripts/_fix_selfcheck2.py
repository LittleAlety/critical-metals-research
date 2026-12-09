import io

p = 'scripts/selfcheck.py'
t = io.open(p, encoding='utf-8').read()

old = '''    paths = sorted({path_key(x) for x in raw_paths})
    missing_paths = []
    for p in paths:
        if not p or p.startswith("PLAN_") is False and p.startswith(("outputs/", "scripts/")) is False:
            continue
        if not os.path.exists(p):
            missing_paths.append(p)'''

new = '''    paths = sorted({path_key(x) for x in raw_paths})
    missing_paths = []
    skipped = 0
    for p in paths:
        if not p:
            continue
        if not (p.startswith("PLAN_") or p.startswith("outputs/")
                or p.startswith("scripts/")):
            continue
        # 含 glob 通配符、多路径分隔、中文说明 ⇒ 无法机械判定 ⇒ 跳过（不计入 FAIL）
        if any(ch in p for ch in "*?;、，" + chr(0x3001) + chr(0xFF08)):
            skipped += 1
            continue
        if not os.path.exists(p):
            missing_paths.append(p)
    COUNTS["DEC_paths_skipped_undecidable"] = skipped'''

assert old in t
t = t.replace(old, new)

old2 = '''        add("PASS", "DEC 引用的路径存在",
            "%d 条路径（由 %d 条引用规约）全部存在 ✓" % (len(paths), len(raw_paths)))'''
new2 = '''        add("PASS", "DEC 引用的路径存在",
            "%d 条可机械判定的路径全部存在 ✓（另有 %d 条含通配符/多路径/说明文字，跳过）"
            % (len(paths) - skipped, skipped))'''
assert old2 in t
t = t.replace(old2, new2)

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
