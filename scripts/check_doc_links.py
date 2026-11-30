# -*- coding: utf-8 -*-
"""检查 markdown 文档中引用的仓库内文件路径是否仍存在（找断链）。

CALIBER_CARD（zip 7 字段）
1. 量: 被引用的仓库内路径数 / 失效数（整数）。
2. 比较方向: 不适用。
3. 符号约定: 不适用。
4. 统计: 仅计数；不推断。
5. 来源: 本仓库 outputs/*.md 与根目录 *.md 中的反引号路径与 markdown 链接。
6. 独立 n: 独立单位 = 被引用的文件路径（去重后）。
7. 阈值: 合格线 = 失效数 = 0；否则列出全部失效项。

可复现: python scripts/check_doc_links.py
"""
import glob
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAT_BACKTICK = re.compile(r'`((?:outputs|scripts|datasets|docs)/[^`\n]+?\.(?:md|csv|json|py|xlsx|pdf))`')
PAT_MDLINK = re.compile(r'\]\(((?:\.{0,2}/)?(?:outputs|scripts|datasets)/[^)\n]+?)\)')
PAT_ROOT = re.compile(r'`((?:MANIFEST\.sha256|DECISIONS\.md|PROJECT_STATE\.md|STATUS_VOCABULARY\.md|EVIDENCE_LEDGER\.md|LICENSE|README\.md))`')


def main():
    docs = sorted(glob.glob(os.path.join(ROOT, "outputs", "**", "*.md"), recursive=True))
    docs += sorted(glob.glob(os.path.join(ROOT, "*.md")))
    docs = [d for d in docs if "_deprecated" not in d]

    refs = set()
    for d in docs:
        try:
            t = io.open(d, encoding="utf-8", errors="ignore").read()
        except Exception:
            continue
        for pat in (PAT_BACKTICK, PAT_MDLINK, PAT_ROOT):
            for m in pat.finditer(t):
                p = m.group(1).strip()
                p = p.lstrip("./")
                if p.startswith("outputs") or p.startswith("scripts") or \
                   p.startswith("datasets") or p in (
                       "MANIFEST.sha256", "DECISIONS.md", "PROJECT_STATE.md",
                       "STATUS_VOCABULARY.md", "EVIDENCE_LEDGER.md", "LICENSE", "README.md"):
                    refs.add(p)

    GLOBCH = set("*{}<>")
    real_refs = {r for r in refs if not (set(r) & GLOBCH)}
    pattern_refs = refs - real_refs

    broken = []
    for r in sorted(real_refs):
        full = os.path.join(ROOT, r)
        if not os.path.exists(full):
            broken.append(r)

    print(f"扫描 {len(docs)} 份文档")
    print(f"被引用的仓库内路径（去重）: {len(refs)}  （其中 glob/占位模式 {len(pattern_refs)} 个, 实际路径 {len(real_refs)} 个）")
    print(f"**失效引用: {len(broken)}**")
    if broken:
        print("\n失效清单（前 30）:")
        for b in broken[:30]:
            print(f"  ❌ {b}")
        if len(broken) > 30:
            print(f"  ...（共 {len(broken)} 项）")
    return 0 if not broken else 1


if __name__ == "__main__":
    sys.exit(main())
