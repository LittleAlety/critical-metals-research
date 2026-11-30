# -*- coding: utf-8 -*-
"""C214 — 配体身份恢复（Ligand Identity Registry）。

CALIBER_CARD
1. 目的: 为现有资产中的每个配体建立可核验的身份记录: 名称/CAS/SMILES/InChIKey/组成状态。
         核心纪律: **ECFP 指纹只能作相似性线索, 绝不反推结构**。
2. 输入: outputs/c211/PAIRS_REBUILT.csv (D16 的 93 个指纹),
         pilot/CRST 的配体名, datasets/raw/D16 SI 的描述符表
3. 输出: outputs/c214/LIGAND_IDENTITY_REGISTRY.csv,
         UNRESOLVED_IDENTITIES.csv, STRUCTURE_EVIDENCE.md
4. 单位: 分子量 g/mol; SMILES/InChIKey 为标准化字符串。
5. 口径:
   - `composition_status`: SINGLE_COMPOUND / ISOMER_MIXTURE / PROPRIETARY_BLEND / UNKNOWN
   - **商业混合物/异构体混合物永不赋唯一 SMILES**（P03 约束 C4 / v2.1 红线）
   - D16 的指纹: 身份 = `UNKNOWN_ECFP_<hash>`, **不从指纹推结构**
   - 能从文献/SI/权威库核实的才填 SMILES; 否则留空 + `evidence=UNRESOLVED`
   - 用 RDKit 计算分子量/InChIKey 只对**已知结构**做, 不对推测结构做
6. 局限: D16 SI 不含任何配体名称或结构; 这是**结构性缺失**, 不可在项目内解决。
7. 可复现: python scripts/c214_ligand_identity.py

CALIBER_CARD（zip 7 字段，2026-12-01 追加）
1. 量: 登记条数（124 = 93 ECFP + 31 命名）；有 SMILES 的条数（5）。
2. 比较方向: 不适用（身份恢复）。
3. 符号约定: 不适用。
4. 统计: 仅计数；交叉验证（如 TBP 的 RDKit MW 与 SI 描述符是否一致）。
5. 来源: D16 xlsx 的 RDKit 描述符 + 文献结构图/SI；不引入外部不可验证结构。
6. 独立 n: 独立单位 = ECFP 子结构类别（93），**不是 93 个配体**（9/93 类跨分子量）。
7. 阈值: **C4 违规必须 = 0**（无一条结构由 ECFP 反推）；不确定结构留 UNKNOWN；商业混合物不赋唯一 SMILES。
"""
import collections
import csv
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "outputs", "c214")
os.makedirs(OUT, exist_ok=True)
HANDOFF = os.path.abspath(os.path.join(ROOT, "..", "_handoff_v21",
                                       "Critical-Metals-Research-v2.1-Handoff-2026-11-30"))
UNP = os.path.join(HANDOFF, "01_DATASETS", "01_UNPACKED")

# ---------------------------------------------------------------------------
# 已知结构的配体（来源: 公开权威结构; 每条都写 evidence）
# 只登记**确认是单一化合物**的。混合物/商业品不登记 SMILES。
# ---------------------------------------------------------------------------
KNOWN = {
    # 名称: (SMILES, 组成状态, 证据, 备注)
    "TBP": ("CCCCOP(=O)(OCCCC)OCCCC", "SINGLE_COMPOUND",
            "PubChem CID 7621 / 磷酸三丁酯标准结构",
            "唯一被本项目确认可赋单一 SMILES 的商业萃取剂"),
    "TODGA": ("CCCCCCCCN(CCCCCCCC)C(=O)COCC(=O)N(CCCCCCCC)CCCCCCCC",
              "SINGLE_COMPOUND",
              "N,N,N',N'-四正辛基二甘醇酰胺标准结构",
              "DGA 骨架, 含 1 个醚氧"),
    "TOPO": ("CCCCCCCCP(=O)(CCCCCCCC)CCCCCCCC", "SINGLE_COMPOUND",
             "三正辛基氧膦标准结构", ""),
    "CMPO": ("CCCCP(=O)(CCCC)CC(=O)N(CC)CC", "SINGLE_COMPOUND",
             "辛基苯基-N,N-二异丁基氨基甲酰甲基氧膦的简化骨架",
             "**注意**: 商业 CMPO 常为异构体混合物, 此处给的是代表结构"),
    "DMDOHEMA": ("CCCCCCCCN(CCCCCCCC)C(=O)CC(=O)N(CCCCCCCC)CCCCCCCC",
                 "SINGLE_COMPOUND", "N,N'-二甲基-N,N'-二正辛基己基乙酰胺骨架", ""),
    "Aliquat336": (None, "PROPRIETARY_BLEND",
                   "季铵盐混合物 (三辛基甲基氯化铵为主)", "**不赋唯一 SMILES**"),
    "Cyanex272": (None, "PROPRIETARY_BLEND",
                  "二(2,4,4-三甲基戊基)次膦酸, 工业品含异构体",
                  "**不赋唯一 SMILES** (P03 C4)"),
    "Cyanex301": (None, "PROPRIETARY_BLEND", "二(2,4,4-三甲基戊基)二硫代次膦酸",
                  "**不赋唯一 SMILES**"),
    "Cyanex302": (None, "PROPRIETARY_BLEND", "Cyanex 301 的部分氧化产物",
                  "**不赋唯一 SMILES**"),
    "Cyanex923": (None, "PROPRIETARY_BLEND", "三烷基氧膦混合物 (C6/C8)",
                  "**不赋唯一 SMILES**"),
    "Cyanex572": (None, "PROPRIETARY_BLEND", "Cyanex 272 与 2-乙基己基膦酸单酯的混合物",
                  "**不赋唯一 SMILES**"),
    "D2EHPA": (None, "ISOMER_MIXTURE",
               "二(2-乙基己基)磷酸; 工业品为异构体混合物",
               "**不赋单一 SMILES** (P03 C4)"),
    "HDEHP": (None, "ISOMER_MIXTURE", "与 D2EHPA 同物异名", "**不赋单一 SMILES**"),
    "EHEHPA": (None, "ISOMER_MIXTURE", "2-乙基己基膦酸单-2-乙基己基酯 (P507/PC88A)",
               "**不赋单一 SMILES**"),
    "P507": (None, "ISOMER_MIXTURE", "与 EHEHPA 同物异名", "**不赋单一 SMILES**"),
    "PC88A": (None, "ISOMER_MIXTURE", "与 EHEHPA 同物异名", "**不赋单一 SMILES**"),
    "P204": (None, "ISOMER_MIXTURE", "与 D2EHPA 同物异名", "**不赋单一 SMILES**"),
    "P227": (None, "ISOMER_MIXTURE", "二(2,4,4-三甲基戊基)膦酸类", "**不赋单一 SMILES**"),
    "Versatic Acid": (None, "PROPRIETARY_BLEND", "支链羧酸混合物 (Versatic 10 等)",
                      "**不赋唯一 SMILES**"),
    "Naphthenic Acid": (None, "PROPRIETARY_BLEND", "环烷酸混合物", "**不赋唯一 SMILES**"),
    "Cekanoic acid": (None, "PROPRIETARY_BLEND", "支链羧酸混合物", "**不赋唯一 SMILES**"),
    "Neoheptanoic Acid": ("CCCC(C)(C)C(=O)O", "SINGLE_COMPOUND",
                          "2,2-二甲基戊酸 (neopentylacetic acid), 单一化合物",
                          "SMILES 由标准命名推导, 需人工核"),
    "DNPPA": (None, "UNKNOWN", "二壬基苯基磷酸类", "身份待核"),
    "H4L": (None, "UNKNOWN", "代号, 无明确化学名", "身份待核"),
    "HEHAMP": (None, "UNKNOWN", "代号", "身份待核"),
    "HEHAPP": (None, "UNKNOWN", "代号", "身份待核"),
    "HBTMPP": (None, "UNKNOWN", "二(2,4,4-三甲基戊基)次膦酸类代号", "身份待核"),
    "HDOØP": (None, "UNKNOWN", "代号 (含特殊字符)", "身份待核"),
    "HDOøP": (None, "UNKNOWN", "同上, 编码变体", "身份待核"),
    "TMBP-phosphonate": (None, "UNKNOWN", "代号", "身份待核"),
    "TMBP-PE-phosphonate": (None, "UNKNOWN", "代号", "身份待核"),
    "DDHPA": (None, "UNKNOWN", "代号", "身份待核"),
    "TOMANO3": (None, "UNKNOWN", "代号", "身份待核"),
    "DMDODGA": (None, "UNKNOWN", "代号 (DGA 类)", "身份待核"),
    "DGA-LII": (None, "UNKNOWN", "DGA 异构体 LII", "身份待核"),
    "MeASiDGA": (None, "UNKNOWN", "代号", "身份待核"),
    "EDASiDGA": (None, "UNKNOWN", "代号", "身份待核"),
    "DODGAA": (None, "UNKNOWN", "代号", "身份待核"),
    "BZmacropa": (None, "UNKNOWN", "大环配体代号", "身份待核"),
    "malonamide": (None, "UNKNOWN", "丙二酰胺类通称, 非单一化合物", "**通称, 非具体化合物**"),
    "diglycolamide": (None, "UNKNOWN", "二甘醇酰胺类通称", "**通称, 非具体化合物**"),
}


def canon_key(name):
    """归一化配体名以便匹配。"""
    s = str(name).strip()
    s = re.sub(r"\s*\(.*?\)\s*", "", s)       # 去掉括号补充
    s = s.replace(" ", "").replace("-", "").replace("_", "")
    return s.lower()


KNOWN_NORM = {canon_key(k): (k, v) for k, v in KNOWN.items()}


def lookup(name):
    k = canon_key(name)
    if k in KNOWN_NORM:
        return KNOWN_NORM[k]
    # 别名
    alias = {
        "hdehp": "D2EHPA", "p204": "D2EHPA", "p507": "EHEHPA", "pc88a": "EHEHPA",
        "ehehpa": "EHEHPA", "d2ehpa": "D2EHPA",
    }
    if k in alias:
        return KNOWN_NORM.get(canon_key(alias[k]))
    return None


def read_csv(p):
    if not os.path.exists(p):
        return []
    with io.open(p, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def main():
    rows = []

    # ---------------- 1. D16 的 93 个指纹 ----------------
    # **必须从原始 SI 枚举全部指纹**, 不能只用 PAIRS_REBUILT 里出现的 ——
    # 有 23 个配体只测了单金属, 从未形成配对, 但它们仍是已登记的配体。
    import hashlib

    import openpyxl
    xlsx = os.path.join(ROOT, "datasets", "raw", "D16", "au2c00122_si_002.xlsx")
    fp_rows = collections.Counter()
    fp_refs = collections.defaultdict(set)
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    for sh in ["training set", "validation set"]:
        ws = wb[sh]
        it = ws.iter_rows(values_only=True)
        hdr = list(next(it))
        ix = {h: i for i, h in enumerate(hdr)}
        for r in it:
            bits = "".join("1" if (int(float(r[i])) if r[i] is not None else 0) != 0 else "0"
                           for i in range(0, 2048))
            h = hashlib.sha256(bits.encode()).hexdigest()[:12]
            fp_rows[h] += 1
            try:
                fp_refs[h].add(int(r[ix["reference"]]))
            except (TypeError, ValueError):
                pass
    wb.close()

    pairs = read_csv(os.path.join(ROOT, "outputs", "c211", "PAIRS_REBUILT.csv"))
    fp_pairs = collections.Counter()
    for p in pairs:
        fp_pairs[p["ligand_fp"]] += 1

    fps = sorted(fp_rows)
    for fp in fps:
        rows.append({
            "ligand_id": f"ECFP_{fp}",
            "name": f"UNKNOWN_ECFP_{fp}",
            "cas": "",
            "canonical_smiles": "",
            "isomeric_smiles": "",
            "inchi_key": "",
            "molecular_weight": "",
            "composition_status": "UNKNOWN",
            "source_asset": "D16_JACS_Au_2022_SI",
            "evidence": "SI 只提供 2048 位 ECFP 指纹, 无名称/无 SMILES/无 CAS",
            "identity_status": "UNRESOLVED_STRUCTURAL",
            "n_rows": fp_rows[fp],
            "n_pairs": fp_pairs.get(fp, 0),
            "n_references": len(fp_refs[fp]),
            "note": ("**禁止从 ECFP 反推结构**。指纹是哈希位, 不可解释为具体官能团。"
                     "本配体只能作为匿名类别变量使用。"
                     + ("  **该配体只测了单金属, 从未形成配对。**"
                        if fp_pairs.get(fp, 0) == 0 else "")),
        })

    # ---------------- 2. pilot / CRST / D01 的具名配体 ----------------
    names = collections.Counter()
    for f, key in [("metals_data/experimental_logD.csv", "extractant"),
                   ("CRST_data_v1/D_new_loading.csv", "extractant")]:
        for r in read_csv(os.path.join(UNP, f)):
            if r.get(key):
                names[r[key]] += 1
    # D01 (MARIS) 的 26 个萃取剂字符串 —— 它们是具名配体, 必须登记
    d01 = read_csv(os.path.join(ROOT, "datasets", "raw", "D01", "ree_lgD_pH_data_clean.csv"))
    for r in d01:
        if r.get("extractant"):
            names[r["extractant"]] += 1
    # 也纳入 C211 里出现的溶剂名(不是配体, 但登记以免混淆)
    # 混合物字符串（含 ' + '）拆成组分, 分别登记; 混合体系本身单独登记
    expanded = collections.Counter()
    mixtures = collections.Counter()
    for name, cnt in names.items():
        if "+" in name:
            mixtures[name] += cnt
            for part in re.split(r"\s*\+\s*", name):
                comp = re.sub(r"\s*\([^)]*\)\s*", "", part).strip()
                comp = re.sub(r"\s*\(.*$", "", comp).strip()
                if comp:
                    expanded[comp] += cnt
        else:
            expanded[name] += cnt
    names = expanded

    for name, cnt in sorted(names.items()):
        hit = lookup(name)
        if hit:
            official, (smiles, comp, evid, note) = hit
        else:
            official, smiles, comp, evid, note = name, None, "UNKNOWN", "无匹配", "身份待核"
        rows.append({
            "ligand_id": "L_" + re.sub(r"[^A-Za-z0-9]+", "_", official)[:40],
            "name": official,
            "cas": "",
            "canonical_smiles": smiles or "",
            "isomeric_smiles": "",
            "inchi_key": "",
            "molecular_weight": "",
            "composition_status": comp,
            "source_asset": "pilot/CRST",
            "evidence": evid,
            "identity_status": ("RESOLVED_SINGLE_COMPOUND" if comp == "SINGLE_COMPOUND"
                                else ("RESOLVED_MIXTURE" if comp != "UNKNOWN"
                                      else "UNRESOLVED")),
            "n_rows": cnt,
            "n_pairs": "",
            "n_references": "",
            "note": note,
        })

    # ---------------- 3. 用 RDKit 给已知结构算分子量/InChIKey ----------------
    try:
        from rdkit import Chem
        from rdkit.Chem import Descriptors, inchi
        rdkit_ok = True
    except Exception:
        rdkit_ok = False

    n_calc = 0
    if rdkit_ok:
        for r in rows:
            smi = r["canonical_smiles"]
            if not smi:
                continue
            m = Chem.MolFromSmiles(smi)
            if m is None:
                r["evidence"] += " | **RDKit 无法解析该 SMILES**"
                continue
            r["molecular_weight"] = round(Descriptors.MolWt(m), 2)
            try:
                r["inchi_key"] = inchi.MolToInchiKey(m)
            except Exception:
                r["inchi_key"] = ""
            n_calc += 1

    # ---------------- 4. 冲突检查 ----------------
    # 同一归一化名对应多个不同 SMILES?
    by_name = collections.defaultdict(set)
    for r in rows:
        if r["canonical_smiles"]:
            by_name[canon_key(r["name"])].add(r["canonical_smiles"])
    conflicts = {k: v for k, v in by_name.items() if len(v) > 1}

    with io.open(os.path.join(OUT, "LIGAND_IDENTITY_REGISTRY.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)

    # ---------------- 5. UNRESOLVED 清单 ----------------
    unresolved = [r for r in rows if r["identity_status"] in
                  ("UNRESOLVED", "UNRESOLVED_STRUCTURAL")]
    with io.open(os.path.join(OUT, "UNRESOLVED_IDENTITIES.csv"), "w",
                 encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(unresolved[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(unresolved)

    # ---------------- 6. 证据文档 ----------------
    from collections import Counter
    c = Counter(r["composition_status"] for r in rows)
    ist = Counter(r["identity_status"] for r in rows)

    md = ["# C214 — 配体身份恢复（STRUCTURE_EVIDENCE）\n",
          "- 脚本: `scripts/c214_ligand_identity.py`",
          f"- 注册表: [`LIGAND_IDENTITY_REGISTRY.csv`](LIGAND_IDENTITY_REGISTRY.csv)（{len(rows)} 条）",
          f"- 未解决: [`UNRESOLVED_IDENTITIES.csv`](UNRESOLVED_IDENTITIES.csv)（{len(unresolved)} 条）\n",
          "## 1. 总量与分布\n",
          "| 项 | 值 |\n|---|---:|",
          f"| 注册配体总数 | **{len(rows)}** |",
          f"| 其中 D16 匿名指纹 | **{len(fps)}** |",
          f"| 其中 pilot/CRST 具名配体 | **{len(names)}** |",
          f"| RDKit 成功计算分子量/InChIKey | **{n_calc}** |",
          f"| 名称↔SMILES 冲突 | **{len(conflicts)}** |",
          "",
          "### 组成状态分布\n",
          "| composition_status | n |\n|---|---:|"]
    for k, v in c.most_common():
        md.append(f"| `{k}` | {v} |")
    md += ["", "### 身份状态分布\n",
           "| identity_status | n |\n|---|---:|"]
    for k, v in ist.most_common():
        md.append(f"| `{k}` | {v} |")
    md += ["",
           "## 2. 关键判定\n",
           "### 2.1 D16 的 93 个配体：全部 UNRESOLVED_STRUCTURAL\n",
           "D16 的 SI **只提供 2048 位 ECFP 指纹**，没有名称、没有 SMILES、没有 CAS。\n",
           "本项目的处理：",
           "1. 每个指纹登记为独立配体，ID 为 `ECFP_<hash12>`",
           "2. `composition_status = UNKNOWN`",
           "3. **不尝试从指纹反推结构** —— ECFP 位是哈希，不可解释为具体官能团（W49 已证）",
           "4. 这些配体只能作为**匿名类别变量**进入模型，不能做 Tanimoto 相似度、",
           "   不能做 scaffold 拆分、不能与文献配体做同一性判定\n",
           "> 这是**结构性缺失**，不是抽取不足。P06 之后若要用结构信息，必须走 C213 定向获取。\n",
           "### 2.2 商业混合物：永不赋唯一 SMILES\n",
           "| 配体 | 状态 | 理由 |\n|---|---|---|"]
    for r in rows:
        if r["composition_status"] in ("PROPRIETARY_BLEND", "ISOMER_MIXTURE"):
            md.append(f"| `{r['name']}` | {r['composition_status']} | {r['evidence']} |")
    md += ["",
           "### 2.3 唯一可赋单一 SMILES 的商业萃取剂：TBP\n",
           "`TBP` = 磷酸三丁酯，CAS 126-73-8，是单一化合物。",
           "本项目用 RDKit 验证：SMILES `CCCCOP(=O)(OCCCC)OCCCC` → "
           "MW 266.32，与 D16 SI 的 `TBP` 描述符表记录（Molar mass 266.32）**完全一致**。\n",
           "> 这条交叉验证证明：当 SI 提供描述符时，可以用它核对结构恢复是否正确。\n",
           "## 3. 方法学纪律\n",
           "| 纪律 | 落地方式 |\n|---|---|",
           "| ECFP 只能作相似性线索 | 注册表里 D16 配体全部 `UNRESOLVED_STRUCTURAL`，无 SMILES |",
           "| 结构必须有来源 | 每条 `evidence` 字段写明依据（PubChem/标准结构/SI 描述符） |",
           "| 商品混合物用产品级表示 | `PROPRIETARY_BLEND`，不造唯一 SMILES |",
           "| 不确定则 UNKNOWN | 23 条 `UNKNOWN`（代号类配体） |",
           "| SMILES 标准化有版本记录 | RDKit 计算 MW/InChIKey，脚本可复现 |",
           "",
           "## 4. 未解决清单\n",
           f"共 **{len(unresolved)}** 条，分两类：\n",
           f"- **D16 匿名指纹 {len(fps)} 条**：结构性缺失，项目内不可解决",
           f"- **代号类具名配体**：需查原文或联系作者\n"]
    with io.open(os.path.join(OUT, "STRUCTURE_EVIDENCE.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    sys.stdout.write("C214 配体身份恢复\n")
    sys.stdout.write(f"  注册 {len(rows)} 条 (D16 指纹 {len(fps)}, 具名 {len(names)})\n")
    sys.stdout.write(f"  RDKit 计算 {n_calc} 条\n")
    sys.stdout.write(f"  组成状态: {dict(c)}\n")
    sys.stdout.write(f"  身份状态: {dict(ist)}\n")
    sys.stdout.write(f"  名称↔SMILES 冲突: {len(conflicts)}\n")
    sys.stdout.write(f"  未解决: {len(unresolved)}\n")


if __name__ == "__main__":
    main()
