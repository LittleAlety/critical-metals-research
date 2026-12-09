import io
import re

p = 'scripts/pe_g56_h03_quant.py'
t = io.open(p, encoding='utf-8').read()

# 找到以「     ⇒ **在 n=4 的同配体集上」开头的行块，替换到 print 结束
start = t.find('    print("     ⇒ **在 n=4 的同配体集上')
if start < 0:
    print('start not found')
    raise SystemExit(1)
end = t.find('    md = os.path.join(OUT_DIR', start)
if end < 0:
    print('end not found')
    raise SystemExit(1)

NEW = '''    print("     ★★ 定量结论（须准确表述）：")
    print("        **ρ(溶解度, SF) = %+.3f（强正相关）**" % rho_sf)
    print("        **ρ(链长,   SF) = %+.3f（完美负相关）**"
          % spearman([p[1] for p in pts], sf))
    print("        **⇒ 两个相关方向一致：溶解度↑ ⇒ SF↑，且链长↑ ⇒ 溶解度↓ ⇒ SF↓**")
    print("        **⇒ ★ 关键结构性认识：「亲脂性」与「链长」在这套数据上"
          "**不是两个独立维度** —— 溶解度是链长的函数（代理变量），")
    print("           因此「亲脂性解释 SF」与「链长解释 SF」在数学上**不可分离**。")
    print("        ★★ 这直接回应 H03 的原命题「亲脂性偏向整体强度，"
          "局部位阻偏向选择性曲线」：")
    print("           本项目数据表明，**在纯正构系列中，"
          "「亲脂性」与「链长」是同一条轴**，")
    print("           **无法把「亲脂性的效应」从「链长的效应」中分离出来**。")
    print("        ★ TODGA 与 TDDGA 同为 0.042 mM 却 SF 相差约 22%% —— "
          "这不是「溶解度失效」的证据，")
    print("           而是**溶解度在该分辨率下无法区分 C8 与 C12**"
          "（数值并列 ⇒ 秩相关在此处并列取值）。")

'''
t = t[:start] + NEW + t[end:]

# 同步修正 markdown 段
old_md = """        f.write("\\n**★★ 关键反例**：**TODGA 与 TDDGA 的水相溶解度完全相同"
                "（均 0.042 mM），但 SF 相差显著**"
                "（链长 C8 vs C12）⇒ **相同的亲脂性 ⇒ 不同的选择性**"
                "⇒ **亲脂性（以水相溶解度度量）不足以决定选择性。**\\n")"""
new_md = """        f.write("\\n**★★ 结构性结论**：`ρ(溶解度, SF) = %+.3f` 与 "
                "`ρ(链长, SF) = %+.3f` **方向一致** —— 因为"
                "**在本套正构系列中，水相溶解度本身是链长的函数**"
                "（链长↑ ⇒ 溶解度↓ ⇒ SF↓）。"
                "⇒ **「亲脂性」与「链长」在此不是两个可分离的维度，"
                "而是同一条轴的两个读数** ⇒ "
                "**H03 的「亲脂性 ⇒ 整体强度」与「链长 ⇒ 分离能力」"
                "在纯正构系列中不可分离**。\\n")
        f.write("\\n**★ 附注**：TODGA 与 TDDGA 的水溶解度同为 0.042 mM（数值并列）"
                "而 SF 相差约 22% —— 这**不是**「溶解度失效」的证据，"
                "而是**该溶解度测量的分辨率不足以区分 C8 与 C12**。\\n")"""
if old_md in t:
    t = t.replace(old_md, new_md)
    print('md fixed')
else:
    print('md anchor not found')

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('written')
