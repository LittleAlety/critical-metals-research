import io

p = 'scripts/pe_g44_h07_assess.py'
t = io.open(p, encoding='utf-8').read()

old = '''    q20 = quotes(PDF20, [
        ("max_3_to_4M",
         r"[^.]{0,320}increases firstly[^.]{0,400}\\."),
        ("salting_out",
         r"[^.]{0,300}salting out effect[^.]{0,300}\\."),
        ("no_third_phase",
         r"[^.]{0,260}third phase formation was not observed[^.]{0,260}\\."),
    ])
    q22 = quotes(PDF22, [
        ("max_3_to_4M",
         r"[^.]{0,320}maximum value of[^.]{0,400}\\."),
        ("salting_out",
         r"[^.]{0,300}salting out[^.]{0,300}\\."),
        ("no_third_phase",
         r"[^.]{0,260}[Tt]hird phase formation was not observed[^.]{0,260}\\."),
    ])'''

new = '''    q20 = quotes(PDF20, [
        ("shape_first_up_then_down",
         r"[^.]{0,340}firstly[^.]{0,340}\\."),
        ("mechanism",
         r"[^.]{0,340}law of mass action[^.]{0,340}\\."),
        ("saturation",
         r"[^.]{0,260}saturates[^.]{0,260}\\."),
        ("no_third_phase",
         r"[^.]{0,300}third phase formation was not observed[^.]{0,300}\\."),
        ("conditions",
         r"[^.]{0,300}40/60[^.]{0,300}\\."),
    ])
    q22 = quotes(PDF22, [
        ("shape_and_max",
         r"[^.]{0,340}maximum value of D[^.]{0,340}\\."),
        ("mechanism",
         r"[^.]{0,340}competitive effect of H[^.]{0,340}\\."),
        ("no_third_phase",
         r"[^.]{0,300}[Tt]hird phase formation was not observed[^.]{0,300}\\."),
        ("conditions",
         r"[^.]{0,300}40/60[^.]{0,300}\\."),
    ])'''

assert old in t
t = t.replace(old, new)

# 补一段「两条曲线的关系」的准确说明
old2 = '''    print("  【为什么这两个曲线是 matched 的】'''
new2 = '''    print("  【★ 两条曲线的确切来源（必须说准确）】")
    print("     · **Lᴵ 的酸度曲线来自 Liu 2020**（Liu 2022 的 Table 1 中 Lᴵ 列标注"
          "「Literature: 16」，即引用 Liu 2020）；")
    print("     · **Lᴵᴵ 的酸度曲线来自 Liu 2022 的新测**（同课题组、同条件、相邻实验）；")
    print("     ⇒ 二者是**同一课题组、同条件下的两条曲线**，"
          "**但严格说不是同一张实验表的两列** —— 这在口径上已按 DEC-921 记录。")
    print()
    print("  【为什么这两个曲线是 matched 的】'''
assert old2 in t
t = t.replace(old2, new2)

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('fixed')
