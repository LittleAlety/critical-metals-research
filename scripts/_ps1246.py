import io
import re

P = 'PROJECT_STATE.md'
t = io.open(P, encoding='utf-8').read()
BLOCK = [
    '>   - **DEC-1246~1248**：**★★★★★ PLAN U 收尾：一致性审计通过 + 最终报告生成 + 边界处停止** —— '
    '**★ 审计**：DECISIONS 1245 条（缺口 0）、台账 720 条（缺口 0）、版本声明一致；'
    '**806 个引用路径中 344 个「缺失」经三分类为 305 个路径写法问题 + 39 个历史归档目录** ⇒ '
    '**★ PLAN_U 相关缺失 = 0**；21 个关键交付物 20 个存在（第 21 个实际在 outputs/U035/）=> '
    '**交付物完整性无问题**；',
    '>     **★★ 最终报告（PLAN_U/FINAL_REPORT.md，277 行、8 章、37 表）** —— '
    '**含「被撤回的结论清单」6 条**：①多状态「不可辨识」（配置退化）②「0.51/decade 漂移」（单一标定+图例）'
    '③「SF 无峰」（用不可靠 0.01M 段）④「标记重叠」（判据误报）⑤「logK 完全复现文献顺序」（只在共享约束下成立）'
    '⑥「Pr 反对 P2」（脚本整列丢数据）；**#3/#6 是【假的反向证据】**；'
    '**#6 的发现纯属偶然（若三金属都因同一 bug 丢数据而一致，永远不会查）**；',
    '>     **★★★ PLAN U 最终判定：核心命题 E2、E4/E5 边界明确、在证据可达边界处收尾** —— '
    '**①P2 真实平台 ✅E2（领先 46.7/50.4、四子集稳健、放开约束 Δ24.6、三金属 3/3、饱和点跨 26.7 倍）'
    '②n 随稀释剂变化 ⚠E1→E2（0.92 vs Kajan 0.96、族趋势一致但概念/金属/点数三重不同）'
    '③UT06 ⚠E1 ④UT03 ⏸PENDING ⑤UT02 ❌NOT_IDENTIFIABLE**；'
    '**收尾理由：核心命题已达该数据最高级别；E4 需结构表征（EXAFS/斜率分析/ESI-MS，本项目无）；'
    'E5 结构性不可达（Narita 2013 配体固定、OSTI 横轴金属序数、Kajan 的 n 是斜率 ⇒ 三篇全不满足）** ⇒ '
    '**继续工作边际价值 < 引入新错误的风险** ⇒ **判据已尽、数据已尽时【停止并声明边界】是正确的动作**。',
]
if 'DEC-1246' not in t:
    m = re.search(r'^.*DEC-1245.*$', t, re.M)
    if m:
        t = t[:m.end()] + "\n" + "\n".join(BLOCK) + t[m.end():]
        print('inserted')
    else:
        print('NO ANCHOR')
        raise SystemExit(1)
else:
    print('already present')
t = re.sub(r'已到 \*\*DEC-\d+\*\*', '已到 **DEC-1248**', t)
io.open(P, 'w', encoding='utf-8', newline='\n').write(t)
chk = io.open(P, encoding='utf-8').read()
print('DEC-1246 %d; version %d' % (chk.count('DEC-1246'), chk.count('已到 **DEC-1248**')))