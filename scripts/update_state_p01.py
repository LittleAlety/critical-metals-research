import pathlib
p = pathlib.Path(r"F:/偷偷做点东西/Critical-Metals-Research-v0.2/PROJECT_STATE.md")
s = p.read_text(encoding="utf-8")
s = s.replace(
    "- Status: **P00 完成（COMPLETE_WITH_CAVEAT）；P01 进行中（3/8 文件）**",
    "- Status: **P00 完成（COMPLETE_WITH_CAVEAT）；P01 完成（PASS-WITH-CAVEAT）；下一步 P02**",
)
idx = s.find("## 下一步")
if idx > 0:
    s = s[:idx] + """## 下一步：P02 金属与萃取剂体系选择

P02 的第一步（关键）：从 `outputs/p01/DEEP_REVIEW_EXTRACT.csv` 的
`metal_mentions` 与 `extractant_mentions` 两列，统计「同条件配对数据」的实际可得量。

这是 P02 评分表里权重 20% 的那一项，也是 P02 PROMPT 特别警告「不得虚高」的那一项。

P02 硬要求：

- 至少 6 个权重变体的敏感性分析
- Nd/Pr 仅为候选，不得默认冻结
- 商业萃取剂不得虚构 SMILES
- 若达不到冻结标准，必须报 frozen=false 并写清具体缺什么
"""
p.write_text(s, encoding="utf-8")
print("PROJECT_STATE 已更新")
print(s[:400])
