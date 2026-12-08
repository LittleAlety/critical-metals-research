# -*- coding: utf-8 -*-
"""
u062_lead_find_lt_gradient.py — 搜索仓库内是否存在真实的配体浓度梯度数据
=====================================================================================
CALIBER_CARD
  C  Context      : G64-I 现在是 `BLOCKED_BY_DATA`（不是设计问题）。
                    而 Lead 已证明：若有真实 L_T 梯度，可辨识性可改善 6.9e4 倍。
                    ★ 因此**最该做的一件事**是：核实仓库里到底有没有 L_T 梯度。
                    本脚本做**系统性搜索**，而不是凭印象说「没有」。
                    ★ 区分三种容易混淆的情形：
                      ① 真 L_T 梯度（同配体、同条件、只变浓度）
                      ② 换配体被误当梯度
                      ③ 单条件多点重复（不是梯度）
  A  Assumption   : 文件名/列名中的关键词能提示内容。
  L. Limitation   : ①只能扫文本文件与 CSV 头；②PDF 内表格无法自动判读；
                    ③关键词匹配可能漏掉。
  I  Input        : datasets/, PLAN_C/, PLAN_D/, PLAN_E/, PLAN_U_2_0/, outputs/
  B  Bounds       : 只写 outputs/u062/
  E  Expectation  : 给出候选清单，每条标注是否真的是 L_T 梯度。
  R  Reproduce    : python scripts/u062/u062_lead_find_lt_gradient.py
"""
import csv
import io
import os
import re

OUT = os.path.join('outputs', 'u062')

SCAN_ROOTS = ['datasets', 'PLAN_C', 'PLAN_D', 'PLAN_E', 'PLAN_U', 'PLAN_U_2_0',
              'outputs', 'PLAN_U_3_2']
SKIP_DIRS = {'.git', '__pycache__', 'fulltext', 'node_modules'}

# ★ 第一版正则太宽：把 `delta_logD`、`min_across_ligands` 这类【派生统计量】
#   误判成配体浓度。必须收紧：只认【明确的浓度列】。
#   排除：delta_*, min_*, max_*, *_key, ligand（纯名字）, logD, D_ligand
LT_PAT = re.compile(
    r'(^ligand_m$|^ligand_conc|^ligand_concentration|^extractant_conc|'
    r'^extractant_m$|^l_t$|^lt_m$|^ligand_molarity|^conc_m$|'
    r'^concentration_m$|^c_l$|^cl_m$)',
    re.I)
# 明确排除的派生量（即使含 ligand/concentration 字样）
LT_EXCLUDE = re.compile(
    r'(delta_|min_|max_|_key$|^ligand$|^ligand_as_printed$|'
    r'^reported_ligand$|^normalized_ligand$|^ligand_linear$|'
    r'^ligand_branched$|logd|^d_ligand$)',
    re.I)
# 提示「梯度/扫描」的关键词
GRAD_PAT = re.compile(r'(gradient|sweep|scan|series|vs_|versus|titrat|vary|varied)',
                      re.I)
# 提示「换配体」的关键词（不是梯度）
SWAP_PAT = re.compile(r'(compare|comparison|different_ligand|ligand_set|'
                      r'vs_ligand|across_ligand)', re.I)


def sniff_csv(path, max_rows=5):
    """读 CSV 头与几行，返回 (header, n_rows, sample)"""
    try:
        with io.open(path, encoding='utf-8', errors='replace') as f:
            rd = csv.reader(f)
            rows = []
            for i, r in enumerate(rd):
                if i > max_rows:
                    break
                rows.append(r)
        if not rows:
            return None, 0, []
        return rows[0], len(rows) - 1, rows[1:]
    except Exception:
        return None, 0, []


def main():
    os.makedirs(OUT, exist_ok=True)
    print("=" * 100)
    print("★ 搜索仓库内真实的配体浓度（L_T）梯度数据")
    print("=" * 100)
    print("""
  **为什么要做这个**：G64-I 是 `BLOCKED_BY_DATA`（不是设计问题）。
  **Lead 已证明：若有真实 L_T 梯度，可辨识性改善 6.9e4 倍。**
  **⇒ 所以「到底有没有」是决定性的问题，必须系统核实，不能凭印象。**
""")

    candidates = []
    scanned = 0
    for root in SCAN_ROOTS:
        if not os.path.isdir(root):
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for fn in filenames:
                p = os.path.join(dirpath, fn).replace('\\', '/')
                scanned += 1
                low = p.lower()

                # 只看 CSV/TSV/MD 文本，跳过 PDF/图片/二进制
                if not low.endswith(('.csv', '.tsv', '.md', '.json', '.txt')):
                    continue

                name_hit = bool(LT_PAT.search(fn))
                grad_hit = bool(GRAD_PAT.search(fn))
                swap_hit = bool(SWAP_PAT.search(fn))

                header, nrow, sample = (None, 0, [])
                if low.endswith(('.csv', '.tsv')):
                    header, nrow, sample = sniff_csv(p)

                # 列名里是否有配体浓度（★ 用收紧后的正则 + 排除派生量）
                col_hit = False
                col_names = []
                if header:
                    col_names = [str(c).strip().lstrip('\ufeff')
                                 for c in header]
                    col_hit = any(
                        LT_PAT.search(c) and not LT_EXCLUDE.search(c)
                        for c in col_names)

                if not (name_hit or col_hit):
                    continue

                candidates.append(dict(
                    path=p, name_hit=name_hit, grad_hit=grad_hit,
                    swap_hit=swap_hit, col_hit=col_hit,
                    n_rows=nrow, columns=col_names[:12],
                ))

    print("  扫描文件: %d" % scanned)
    print("  候选（文件名或列名含配体浓度关键词）: %d" % len(candidates))

    # ---------- 分类 ----------
    print("\n" + "=" * 100)
    print("【分类：哪些是真 L_T 梯度，哪些不是】")
    print("=" * 100)

    true_grad = []
    swap_only = []
    single_cond = []

    for c in candidates:
        # 真梯度需要：列里有配体浓度 AND 行数 >= 3（至少 3 个水平）
        if c['col_hit'] and c['n_rows'] >= 3 and not c['swap_hit']:
            # 进一步：检查该列是否有多个不同值
            true_grad.append(c)
        elif c['swap_hit']:
            swap_only.append(c)
        else:
            single_cond.append(c)

    print("""
  **判据**：
  · **真 L_T 梯度**：列名含配体浓度 AND 行数 ≥ 3 AND 不是「换配体比较」
  · **换配体**：文件名含 compare/comparison/across_ligand
  · **单条件/其他**：其余
""")
    print("  真 L_T 梯度候选: %d" % len(true_grad))
    print("  换配体（不是梯度）: %d" % len(swap_only))
    print("  单条件/其他: %d" % len(single_cond))

    if true_grad:
        print("\n  ★ 真梯度候选明细：")
        print("  %-56s %-8s %s" % ("path", "rows", "ligand-like columns"))
        for c in true_grad[:20]:
            lcols = [x for x in c['columns'] if LT_PAT.search(x)]
            print("  %-56s %-8d %s"
                  % (c['path'][:54], c['n_rows'], lcols[:4]))

    # ---------- 逐个验证真梯度候选 ----------
    print("\n" + "=" * 100)
    print("【验证：真梯度候选的配体浓度列是否真的有多个水平】")
    print("=" * 100)
    verified = []
    for c in true_grad:
        p = c['path']
        try:
            with io.open(p, encoding='utf-8', errors='replace') as f:
                rd = csv.reader(f)
                rows = list(rd)
        except Exception:
            continue
        if len(rows) < 3:
            continue
        header = [str(x).strip().lstrip('\ufeff') for x in rows[0]]
        # 找配体浓度列（★ 排除派生量）
        li = None
        for k, h in enumerate(header):
            if LT_PAT.search(h) and not LT_EXCLUDE.search(h):
                li = k
                break
        if li is None:
            continue
        vals = set()
        for r in rows[1:]:
            if len(r) > li:
                try:
                    vals.add(float(r[li]))
                except (ValueError, TypeError):
                    pass
        n_levels = len(vals)
        verdict = ('REAL_GRADIENT' if n_levels >= 3 else
                   ('TWO_LEVELS' if n_levels == 2 else 'SINGLE_OR_TEXT'))
        verified.append(dict(path=p, col=header[li], n_levels=n_levels,
                             values=sorted(vals)[:8], verdict=verdict))
        print("  %-52s col=%-16s levels=%-3d %s"
              % (p[:50], header[li][:14], n_levels, verdict))
        if vals:
            print("      values: %s" % sorted(vals)[:8])

    # ---------- 结论 ----------
    print("\n" + "=" * 100)
    print("【结论】")
    print("=" * 100)
    real = [v for v in verified if v['verdict'] == 'REAL_GRADIENT']
    two = [v for v in verified if v['verdict'] == 'TWO_LEVELS']

    if real:
        print("  ★ 找到 %d 个真正的多水平 L_T 梯度：" % len(real))
        for v in real:
            print("    %s  列=%s  水平数=%d" % (v['path'], v['col'], v['n_levels']))
        print("""
  **⇒ G64-I 可能不再 `BLOCKED_BY_DATA`。**
  **但还需核实**：这些梯度是否【同一配体、同一温度、同一酸度】下只变 L_T？
  **若同时变了别的变量，就不是干净的单变量梯度。**
""")
    else:
        print("""  **⇒ 未找到真正的多水平 L_T 梯度。**
  **⇒ G64-I = `BLOCKED_BY_DATA` 维持。**
""")
        if two:
            print("  （有 %d 个两水平的数据，但两水平不足以稳定估计谱比）" % len(two))

    # ---------- 写 CSV ----------
    p = os.path.join(OUT, 'LT_GRADIENT_SEARCH.csv')
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['path', 'ligand_column', 'n_levels', 'values',
                    'verdict', 'note'])
        for v in verified:
            w.writerow([v['path'], v['col'], v['n_levels'],
                        ' '.join('%.6g' % x for x in v['values']),
                        v['verdict'], ''])
        # 也记录被排除的
        for c in swap_only[:50]:
            w.writerow([c['path'], '', 0, '', 'LIGAND_SWAP_NOT_GRADIENT',
                        'filename suggests ligand comparison, not a concentration gradient'])
    print("\n-> %s" % p)

    # 写 Markdown
    md = os.path.join(OUT, 'LT_GRADIENT_SEARCH.md')
    with io.open(md, 'w', encoding='utf-8', newline='\n') as f:
        W = f.write
        W("# 仓库内 L_T 梯度数据搜索\n\n")
        W("**生成**：`scripts/u062/u062_lead_find_lt_gradient.py`\n\n")
        W("**目的**：G64-I 是 `BLOCKED_BY_DATA`。核实「到底有没有真实的 L_T 梯度」。\n\n---\n\n")
        W("## 一、扫描结果\n\n")
        W("| 项 | 数量 |\n|---|---|\n")
        W("| 扫描文件 | %d |\n" % scanned)
        W("| 候选（含配体浓度关键词）| %d |\n" % len(candidates))
        W("| 真梯度候选 | %d |\n" % len(true_grad))
        W("| 换配体（非梯度）| %d |\n" % len(swap_only))
        W("| 单条件/其他 | %d |\n\n" % len(single_cond))
        W("## 二、逐个验证结果\n\n")
        if verified:
            W("| 文件 | 配体浓度列 | 水平数 | 判定 |\n|---|---|---|---|\n")
            for v in verified:
                W("| `%s` | `%s` | %d | **%s** |\n"
                  % (v['path'], v['col'], v['n_levels'], v['verdict']))
        else:
            W("**无候选。**\n")
        W("\n## 三、结论\n\n")
        if real:
            W("**找到 %d 个多水平 L_T 梯度。**\n\n" % len(real))
            W("**⇒ G64-I 可能不再 `BLOCKED_BY_DATA`，但需核实是否单变量。**\n")
        else:
            W("**未找到真正的多水平 L_T 梯度。**\n\n")
            W("**⇒ G64-I = `BLOCKED_BY_DATA` 维持。**\n\n")
            W("**★ 注意区分**：仓库里有大量「换配体比较」（如 TODGA vs D2EHPA），\n")
            W("**那不是浓度梯度**——按协议不得把换配体拼成梯度。**\n")
    print("-> %s" % md)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
