import io

P3 = 'outputs/CORE_FINDINGS.md'
c = io.open(P3, encoding='utf-8').read()

OLD = ("> —— 二者**不是相反，而是同时发生且方向可分解**。")
NEW = ("> —— 二者**不是相反，而是同时发生且方向可分解**。\n"
       "\n"
       "**★★ ★ 重要限定（2026-12-04 PE-G75 补充）**：上述关系**在同一配体族内成立**。\n"
       "Zhao 2025 的 α/β 对照（同一分子式 Me×2+C8H17×2、仅支化位置不同；"
       "**60 个 D 值全矢量标定**）显示 **SF_α > SF_β 仅 8/35 = 22.9%**\n"
       "⇒ **α（电荷分布更均匀）的配体 SF 普遍更低**，**与本项目方向相反**\n"
       "⇒ **该规律不跨配体族成立**，**必须补上「均衡的实现方式」这一限定**。\n"
       "（并列的第二条解释：**交叉位置不同** —— 本项目 Ce–Pr，Zhao 在 La–Eu 区间即分岔。）")

assert OLD in c, 'anchor not found'
c = c.replace(OLD, NEW, 1)
io.open(P3, 'w', encoding='utf-8', newline='\n').write(c)
chk = io.open(P3, encoding='utf-8').read()
print('H01 限定已加:', '重要限定（2026-12-04 PE-G75 补充）' in chk)
