import glob
import io
import re

p = 'scripts/pe_g30_pool_check.py'
t = io.open(p, encoding='utf-8').read()

# 补齐 RAD：带 n- 前缀的写法，以及缺失的支化基团
old_rad = '''RAD = {
    "methyl": 1, "ethyl": 2, "propyl": 3, "isopropyl": 3, "butyl": 4,
    "hexyl": 6, "octyl": 8, "decyl": 10, "dodecyl": 12,
    "2-ethylhexyl": 8, "4-butyldecyl": 14, "5,9-dimethyldecyl": 12,
    "3,5-trimethylhexyl": 9, "2-methyldec-2a-nyl": 11,
}'''
new_rad = '''RAD = {
    "methyl": 1, "ethyl": 2, "propyl": 3, "isopropyl": 3, "butyl": 4,
    "hexyl": 6, "octyl": 8, "decyl": 10, "dodecyl": 12,
    "2-ethylhexyl": 8, "4-butyldecyl": 14, "5,9-dimethyldecyl": 12,
    "3,5-trimethylhexyl": 9, "2-methyldec-2a-nyl": 11,
    # 带 n- 前缀的写法（Table 1 中同一基团可能有/无前缀）
    "n-octyl": 8, "n-decyl": 10, "n-dodecyl": 12, "n-butyl": 4,
    "n-propyl": 3, "n-hexyl": 6,
}


def _norm(s):
    """归一化基团写法（去 n- 前缀与空白）"""
    s = s.strip()
    if s.startswith("n-"):
        s = s[2:]
    return s'''
assert old_rad in t
t = t.replace(old_rad, new_rad)

old_m = '''def metrics(a1, a2):
    try:
        c1 = sum(RAD[x] for x in a1)
        c2 = sum(RAD[x] for x in a2)
    except KeyError:
        return None
    M = Counter(a1 + a2)
    return c1, c2, abs(c1 - c2) / (c1 + c2), (0 if set(a1) == set(a2) else 1), M'''
new_m = '''def metrics(a1, a2):
    """a1/a2 = 一臂上的取代基列表（每个元素出现次数 = 该臂上的取代基数）"""
    try:
        c1 = sum(RAD[_norm(x)] for x in a1)
        c2 = sum(RAD[_norm(x)] for x in a2)
    except KeyError:
        return None
    M = Counter(_norm(x) for x in a1 + a2)
    return c1, c2, abs(c1 - c2) / (c1 + c2), (0 if set(a1) == set(a2) else 1), M'''
assert old_m in t
t = t.replace(old_m, new_m)

# 修正结论段中关于配体 7/8 的错误推断
old_c = '''    print("     （配体 7 = {乙基,辛基}|{乙基,辛基}? 实为 Table 1 的"
          "「ethyl | n-octyl」，即一臂 2×乙基、另一臂 2×辛基 ⇒ 总组成 Me 无关，是 C16H30）")
    print("     ⇒ **Stamberga 的配体 7/8 与本项目 Lᴵ/Lᴵᴵ **总组成不同**"
          "⇒ **不能并入同一条曲线**")'''
new_c = '''    print("     ★ **关键澄清**：Table 1 的臂写法是「**这一臂上有哪些取代基**」"
          "（每个基团出现次数 = 该臂上的取代基数），"
          "**不是**「这一臂有 1 个取代基」")
    print("     ⇒ 例如配体 7「ethyl | n-octyl」= **一臂 2×乙基、另一臂 2×辛基**"
          "⇒ 总组成 C16H30")
    print("     ⇒ **Stamberga 的配体 7/8 与本项目 Lᴵ/Lᴵᴵ（C18H38）总组成不同**"
          "⇒ **不能并入同一条曲线**")'''
assert old_c in t
t = t.replace(old_c, new_c)

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
