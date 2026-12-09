import io
import re

p = 'scripts/selfcheck.py'
t = io.open(p, encoding='utf-8').read()

old = '''    # 找判定表里的计数行
    m = re.search(r"SUPPORTED[^\\n]*?(\\d+)[^\\n]*?SUPPORTED_WEAK[^\\n]*?(\\d+)", t_rev)
    if m:
        add("WARN", "汇总报告判定计数行",
            "计数行存在（%s / %s），请人工核对分布 %s" % (m.group(1), m.group(2), dict(cnt)))
    else:
        add("WARN", "汇总报告判定计数行", "未定位到计数行")'''

new = '''    # 核对汇总报告的「一、判定计数」小节与实际条目分布是否一致
    sec = re.search(r"## 一、判定计数(.*?)\\n## ", t_rev, re.S)
    if sec:
        body = sec.group(1)
        rows_ok = True
        detail = []
        for st, n_exp in cnt.items():
            # 该小节里应出现该判定的次数（或一个与计数一致的数字）
            if st not in body:
                rows_ok = False
                detail.append("%s 未出现在计数小节" % st)
        # 逐行核对：表里的数字应等于实际条目数
        for m in re.finditer(r"\\|\\s*([A-Z_]+)\\s*\\|[^|]*?\\|\\s*(\\d+)\\s*\\|", body):
            st, n_txt = m.group(1), int(m.group(2))
            if st in cnt and cnt[st] != n_txt:
                rows_ok = False
                detail.append("%s 计数写 %d，实际 %d" % (st, n_txt, cnt[st]))
        if rows_ok:
            add("PASS", "汇总报告判定计数行",
                "与实际条目分布一致 %s" % dict(cnt))
        else:
            add("WARN", "汇总报告判定计数行", "；".join(detail) or "计数小节格式未识别")
    else:
        add("WARN", "汇总报告判定计数行", "未定位到「## 一、判定计数」小节")'''

assert old in t
t = t.replace(old, new)
io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
