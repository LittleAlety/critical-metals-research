#!/usr/bin/env bash
# G2-③ 非稀土对（Co/Ni、Li/Mg、Cu/Ni、Ga/In、Pd/Pt）公开数据入口探测
# 目的：逐对判定「有公开入口 / 无公开入口 / 被墙(附状态码)」
# 只发 HTTP HEAD/GET，不下载大文件，不绕任何墙。
set -u
UA="dsh-research-audit/0.2 (academic metadata probe; no crawler)"

probe() {
  local label="$1" url="$2"
  local out
  out=$(curl -sS -o /dev/null -L --max-time 25 \
        -w "%{http_code}|%{content_type}|%{size_download}" \
        -H "User-Agent: $UA" "$url" 2>&1)
  printf "%-46s %s  %s\n" "$label" "$out" "$url"
}

echo "=== A. 通用可检索数据源（含金属萃取/配体数据） ==="
probe "NIST SRD46 (formation constants)" "https://www.nist.gov/srd/nist46"
probe "IUPAC SC-Database 说明页" "https://media.iupac.org/publications/scdb/index.html"
probe "PHREEQC v3 (USGS)" "https://www.usgs.gov/software/phreeqc-version-3"
probe "PubChem PUG REST (Co)" "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/cobalt/property/MolecularFormula/JSON"
probe "EPA CompTox dashboard" "https://www.epa.gov/comptox-tools/comptox-chemicals-dashboard"
probe "AqSolDB (Harvard Dataverse)" "https://doi.org/10.7910/DVN/OVHAW8"

echo
echo "=== B. Co/Ni 专门：电池回收/湿法冶金萃取数据 ==="
probe "Crossref: Co Ni solvent extraction data" "https://api.crossref.org/works?query.bibliographic=cobalt+nickel+solvent+extraction+distribution+coefficient&rows=3&select=DOI,title"
probe "Crossref: Cyanex 272 Co Ni separation" "https://api.crossref.org/works?query.bibliographic=Cyanex+272+cobalt+nickel+separation+coefficient&rows=3&select=DOI,title"
probe "OpenAlex: Co Ni extraction dataset" "https://api.openalex.org/works?search=cobalt%20nickel%20solvent%20extraction%20distribution&per-page=3&select=id,doi,title"

echo
echo "=== C. Li/Mg 专门：盐湖/卤水分离 ==="
probe "Crossref: lithium magnesium separation brine" "https://api.crossref.org/works?query.bibliographic=lithium+magnesium+separation+brine+extraction&rows=3&select=DOI,title"
probe "OpenAlex: Li Mg separation" "https://api.openalex.org/works?search=lithium%20magnesium%20separation%20brine&per-page=3&select=id,doi,title"

echo
echo "=== D. Cu/Ni、Ga/In、Pd/Pt 专门 ==="
probe "Crossref: copper nickel solvent extraction" "https://api.crossref.org/works?query.bibliographic=copper+nickel+solvent+extraction+separation+coefficient&rows=3&select=DOI,title"
probe "Crossref: gallium indium separation chloride" "https://api.crossref.org/works?query.bibliographic=gallium+indium+separation+chloride+extraction&rows=3&select=DOI,title"
probe "Crossref: palladium platinum separation extraction" "https://api.crossref.org/works?query.bibliographic=palladium+platinum+separation+solvent+extraction&rows=3&select=DOI,title"

echo
echo "=== E. 已知可能被墙的（验证不绕行） ==="
probe "pubs.acs.org 首页" "https://pubs.acs.org/"
probe "sciencedirect 文章示例" "https://www.sciencedirect.com/science/article/pii/S1383586626013559"
