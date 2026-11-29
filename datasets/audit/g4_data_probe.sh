#!/usr/bin/env bash
# G4-③ 补充数据源探测（约束内：不绕墙、不下载大文件、不读凭证）
# 目的：G3 只探过 5 个非稀土对的 Zenodo。这里系统探 REE 萃取数据集。
set -u
UA="dsh-research-audit/0.4 (academic metadata probe; no crawler; no paywall bypass)"

probe() {
  local label="$1" url="$2"
  local out
  out=$(curl -sS -o /dev/null -L --max-time 30 \
        -w "%{http_code}|%{content_type}|%{size_download}" \
        -H "User-Agent: $UA" "$url" 2>&1)
  printf "%-52s %s\n" "$label" "$out"
}

echo "=== A. 已知 REE 数据集的补充信息入口 ==="
probe "D03 CatBoost SI (ScienceDirect PII)" "https://www.sciencedirect.com/science/article/pii/S1383586626013559"
probe "D03 Crossref 元数据" "https://api.crossref.org/works?query.bibliographic=Machine-learning-assisted+performance+prediction+rare-earth+solvent+extraction&rows=2&select=DOI,title,publisher"
probe "D04/R09 J. Rare Earths (Elsevier)" "https://doi.org/10.1016/j.jre.2025.09.016"
probe "D04 Crossref 元数据" "https://api.crossref.org/works/10.1016/j.jre.2025.09.016"
probe "D01 Mendeley MARIS API" "https://data.mendeley.com/public-api/datasets/v2ntys72b6"
probe "D16 Europe PMC suppl (R06)" "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC9241157/supplementaryFiles"

echo
echo "=== B. Zenodo：REE 萃取数据集（type=dataset）==="
for q in "rare earth solvent extraction dataset" "lanthanide distribution coefficient dataset" \
         "rare earth separation factor dataset" "lanthanide extraction database"; do
  echo "--- $q"
  curl -sS --max-time 30 -H "User-Agent: $UA" \
    "https://zenodo.org/api/records?q=$(echo "$q" | sed 's/ /+/g')&type=dataset&size=5" \
  | PYTHONIOENCODING=utf-8 python -c "
import sys,json
try:
    d=json.load(sys.stdin); h=d.get('hits',{})
    print('   total(dataset)=',h.get('total'))
    for x in h.get('hits',[])[:5]:
        t=(x.get('metadata',{}).get('title') or '?')[:78]
        print('    -',t)
except Exception as e:
    print('   parse fail',e)
"
done

echo
echo "=== C. figshare API（G3 调用失败过，重试）==="
curl -sS --max-time 30 -H "User-Agent: $UA" "https://api.figshare.com/v2/articles?page_size=5&order=published_date&order_direction=desc" -o /tmp/fs.json -w "  HTTP=%{http_code} bytes=%{size_download}\n" 2>&1 || echo "  curl failed"
head -c 200 /tmp/fs.json 2>/dev/null; echo
echo "--- figshare 搜索（POST）"
curl -sS --max-time 30 -X POST "https://api.figshare.com/v2/articles/search" \
  -H "Content-Type: application/json" -H "User-Agent: $UA" \
  -d '{"search_for":"rare earth solvent extraction","page_size":5}' \
  -o /tmp/fs2.json -w "  HTTP=%{http_code} bytes=%{size_download}\n" 2>&1 || echo "  curl failed"
head -c 400 /tmp/fs2.json 2>/dev/null; echo

echo
echo "=== D. Dryad / Dataverse ==="
probe "Dryad 搜索页" "https://datadryad.org/search?q=rare+earth+solvent+extraction"
probe "Dryad API" "https://datadryad.org/api/v2/search?q=rare%20earth%20extraction&per_page=3"
probe "Harvard Dataverse API" "https://dataverse.harvard.edu/api/search?q=rare+earth+extraction&type=dataset&per_page=3"

echo
echo "=== E. Mendeley Data 搜索（同 D01 的来源）==="
for q in "rare earth extraction" "lanthanide solvent extraction" "rare earth separation"; do
  echo "--- $q"
  curl -sS --max-time 30 -H "User-Agent: $UA" \
    "https://data.mendeley.com/public-api/datasets?query=$(echo "$q" | sed 's/ /%20/g')&limit=5" \
    -o /tmp/md.json -w "   HTTP=%{http_code} bytes=%{size_download}\n" 2>&1 || echo "   curl failed"
  PYTHONIOENCODING=utf-8 python -c "
import json
try:
    d=json.load(open('/tmp/md.json'))
    res=d.get('data',{}).get('results') or d.get('results') or []
    print('   hits=',len(res))
    for x in res[:5]:
        print('    -',(x.get('name') or '?')[:76])
except Exception as e:
    print('   parse fail',e)
" 2>/dev/null
done
