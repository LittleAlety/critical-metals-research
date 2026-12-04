import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()

BLOCK = [
    '>   - **DEC-1044~1047**：**5 个 NOT_IDENTIFIABLE 假说的重新定位审计 + H12/H17 子命题现算核实** ——',
    '>     **★ 关键成果**：把「不可识别」拆成**三种成因**（数据不存在且需新实验 / 命题是混合的可析出子命题 / '
    '变量在可及化学空间中结构性纠缠）：'
    '**H02 ⇒ ④已被统一结论吸收+③提问需改写**；**H09 ⇒ ①真不可识别**（需重复测量）；'
    '**H11 ⇒ ①真不可识别**（+An 2024 SI 付费墙）；**H12 ⇒ ②可析出子命题**；**H17 ⇒ ③可析出三个子命题**。',
    '>     **★ 只有 H09、H11 是真不可识别，且都指向新实验。**',
    '>     **★ H12 子命题的同体系证据（Swami 2018 IECR, Nd, L2）**：'
    '**自聚集倾向** THDGA<TODGA<TDDGA<TDdDGA 与 **载金属后聚集尺寸** '
    'TDdDGA<TDDGA<TODGA<THDGA **方向相反**；**Nd 装载量**与**三相倾向**同向 '
    '⇒ **聚集与性能的关系在同一体系内即非单调**；原命题因缺同条件配对仍不可判定。',
    '>     **★ H17 子命题**：**① 水相溶解度严格单调**（Sasaki 2015：无限→57→2.3→0.27→0.110→0.042 mM，'
    '跨 4 数量级）**已成立**；**② 聚集随链长/支化已成立**；**③ 同条件配对确认不可达**。',
    '>     **★ 方法学（DEC-1047）**：今后每个 NOT_IDENTIFIABLE 假说都要标注'
    '**属于哪一种不可识别成因**，而不只标注「不可识别」—— 这是 DEC-1007 的细化。',
]

if 'DEC-1044' not in t:
    m = re.search(r'^.*DEC-1043.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')

t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1047**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1044 %d；DEC-1047 %d；版本 %d'
      % (chk.count('DEC-1044'), chk.count('DEC-1047'),
         chk.count('已到 **DEC-1047**')))
