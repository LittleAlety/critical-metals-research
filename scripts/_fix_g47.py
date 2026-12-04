import io
import re

p = 'scripts/pe_g47_terminal_table.py'
t = io.open(p, encoding='utf-8').read()

# 1) 补导入
t = t.replace('import csv\nimport os\nimport re',
              'import csv\nimport os\nimport re\nfrom collections import defaultdict, Counter')

# 2) 修正 6 个假说的定义（以冻结登记表为准）
FIX = {
    "H07": ("配体结构决定镧系选择性曲线的交叉位置",
            "取代基移动选择性平台位置"),
    "H08": ("1:2/1:3物种竞争导致浓度依赖选择性",
            "1:2/1:3 物种竞争导致浓度依赖选择性"),
    "H09": ("Eu/Gd局部方向反转与配位构型或物种变化有关",
            "Eu/Gd 局部方向反转与配位构型或物种变化有关"),
    "H13": ("水相竞争与进料依赖：改变水相络合剂/金属进料可改变相对选择性；结构效应必须分相解释",
            "水相竞争与进料依赖"),
    "H14": ("检测限和第三相造成表观高选择性：异常高D或平台可能部分来自检测限/第三相而非本征平衡",
            "检测限和第三相造成表观高选择性"),
    "H15": ("取代基效应依赖改变类型：支化距离、分布不均衡和链长不是同一结构变量，效应可能非单调",
            "取代基效应依赖改变类型：支化距离、分布不均衡和链长不是同一结构变量"),
}
for hid, (wrong, right) in FIX.items():
    old = '"%s",\n     "' % wrong
    new = '"%s",\n     "' % right
    if old in t:
        t = t.replace(old, new, 1)
        print('%s 定义已修正' % hid)
    else:
        print('%s 未找到锚点' % hid)

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('written')
