#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
_append_dec980.py — 记录四路全文获取器的建立与实测（DEC-980/981）
============================================================
CALIBER_CARD
  C  Context      : 把本项目多轮里验证过的四条取全文路径整合为一条可复现的命令。
  A  Assumption   : 纯文本插入。
  L  Limitation   : 纯文本。
  I  Input        : DECISIONS.md
  B  Bounds       : 就地修改
  E  Expectation  : 两条 DEC 插入，编号连续
  R  Reproduce    : python scripts/_append_dec980.py
"""
import re

DECS = [
    ("DEC-980",
     "【★★★★ 建立四路全文获取器 `scripts/fetch_fulltext.py`，并实测通过】 "
     "把本项目多轮里分散验证过的四条取全文路径整合为**一条可复现、带日志**的命令："
     "**① Elsevier 开放获取**（`api.elsevier.com/content/article/doi/<DOI>` 返回 "
     "`openaccessArticle=true` + PII + 标题）→ **② Koreascience**（用 PII/标题关键词/"
     "DOI 尾段三段式搜 JAKO id，再取 `JAKO<id>.pdf`）→ **③ Europe PMC**"
     "（`PMC<id>/fullTextXML`）→ **④ scihub**（由工具 `scihub_pdf` 提供，脚本只登记状态）。"
     "**★ 实测结果**：`10.1016/j.net.2025.103927` **成功**（koreascience:JAKO198203042497809）、"
     "`10.1016/j.net.2024.103379` **成功**（koreascience:JAKO200302727230838）；"
     "ACS / Taylor&Francis 期刊因不被 Elsevier 索引而走不通（**预期行为**）。"
     "**★ 关键技术点**："
     "**① Elsevier API 无 key 时会瞬时 429/失败 ⇒ 必须带重试与指数退避**（本轮实测到瞬时失败）；"
     "**② Koreascience 的搜索必须用多组关键词**——最初只用 DOI 尾段搜不到，"
     "改用「PII → 标题前 4 词 → 标题前 2 词 → DOI 尾段」四段式后才命中；"
     "**③ 每个下载件都用 `%PDF` 魔数校验**，非 PDF 一律丢弃（避免把验证页存成 .pdf）。"
     "**★ 合规边界**：脚本**只走已声明开放获取的路径**"
     "（Elsevier 的 `openaccessArticle=true`、PMC 的 OA 记录），**不绕过付费墙**",
     "scripts/fetch_fulltext.py",
     "★★★★ 已记录（2026-12-04）"),
    ("DEC-981",
     "【★★★ scihub 镜像可用性是动态的：必须重测而不是沿用旧列表】 "
     "本轮 `scihub_pdf` 对 ACS 那篇连续失败（两个镜像均返回 Cloudflare 人机验证）。"
     "调用 `scihub_refresh_mirrors` 后："
     "**原列表 4 个镜像（sci-hub.in / sci-hub.ren / sci-hub.usualwant.com / sci-hub.al）"
     "重测后仅 2 个可用（sci-hub.usualwant.com、sci-hub.ren）**，"
     "而**这两个随后仍被人机验证拦截** ⇒ 对 ACS 仍不可得。"
     "**★ 结论**：**镜像可用性随时间变化，且「可用」不等于「能通过人机验证」**。"
     "**⇒ 本项目的取全文策略必须是多路并行**（scihub 工具 + fetch_fulltext.py 的开放获取路径），"
     "**不能依赖单一通道**——这正是本轮建立 `fetch_fulltext.py` 的实际动因。"
     "**★ 另一条独立验证**：ACS 官方 PDF 直链（`pubs.acs.org/doi/pdf/...`）与 figshare "
     "在纯 HTTP 客户端下均被拒（连接失败，非 403）⇒ **该刊在本环境无自动获取路径**，"
     "只能走 scihub 的人工/浏览器路径",
     "scripts/fetch_fulltext.py",
     "★★★ 已记录（2026-12-04）"),
]


def main():
    path = "DECISIONS.md"
    txt = open(path, encoding="utf-8").read()
    marker = "模板：日期 / 决策 / 候选方案 / 证据 / 反证 / 风险 / 谁批准 / 复查条件。"
    assert marker in txt
    add = ""
    for dec, body, src, status in DECS:
        add += "| %s | %s | `%s` | %s |\n\n" % (dec, body, src, status)
    txt = txt.replace(marker, add + marker)
    open(path, "w", encoding="utf-8", newline="\n").write(txt)
    ids = sorted(set(int(i) for i in re.findall(r"DEC-(\d{3})", txt)))
    gaps = [n for n in range(ids[0], ids[-1] + 1) if n not in ids]
    print("DEC 总数:", len(ids), "范围: DEC-%03d - DEC-%03d" % (ids[0], ids[-1]),
          "缺口:", gaps if gaps else "无")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
