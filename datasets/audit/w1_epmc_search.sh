#!/usr/bin/env bash
# W1-a Europe PMC 数据搜寻
#
# 为什么先做这个：R06 的原始 SI 就是通过 Europe PMC 的开放接口拿到的
# （DEC-019：/europepmc/webservices/rest/PMC<id>/supplementaryFiles 是 EPMC
#  自己提供的合法开放接口，不是绕墙）。
# 本脚本用同一渠道系统搜寻其他「稀土萃取 + 条件 + 多金属」论文的 SI。
#
# 只做元数据探测：不下载大文件，只记录命中与 SI 是否存在及其文件清单。
set -u
UA="dsh-research-audit/0.5 (academic metadata probe; EPMC open API only)"

# EPMC 搜索
epmc_search() {
  local q="$1" label="$2"
  echo "--- [$label] $q"
  curl -sS --max-time 40 -H "User-Agent: $UA" \
    --get "https://www.ebi.ac.uk/europepmc/webservices/rest/search" \
    --data-urlencode "query=$q" \
    --data-urlencode "format=json" \
    --data-urlencode "pageSize=25" \
    --data-urlencode "resultType=lite" \
  | PYTHONIOENCODING=utf-8 python -c "
import sys, json
try:
    d = json.load(sys.stdin)
except Exception as e:
    print('   parse fail', e); sys.exit()
r = d.get('resultList', {}).get('result', [])
print(f'   hitCount={d.get(\"hitCount\")}  返回={len(r)}')
for x in r:
    if not x.get('pmcid'): continue
    t = (x.get('title') or '?')[:78]
    print(f\"   {x.get('pmcid'):14} {x.get('pubYear','?'):5} {t}\")
"
}

echo "=================================================================="
echo "W1-a Europe PMC 搜寻：稀土萃取 + 条件 + 多金属"
echo "=================================================================="

epmc_search '("rare earth" OR lanthanide) AND "solvent extraction" AND (separation OR selectivity)' "稀土萃取-分离"
epmc_search '("rare earth" OR lanthanide) AND extraction AND "separation factor"' "分离因子"
epmc_search '(lanthanide OR "rare earth") AND extraction AND "distribution ratio"' "分配比"
epmc_search '(lanthanide OR "rare earth") AND "solvent extraction" AND (mechanism OR speciation)' "机理"
epmc_search '"rare earth" AND "solvent extraction" AND (machine learning OR QSAR OR prediction)' "ML/QSAR"
epmc_search '(neodymium OR dysprosium OR terbium) AND extraction AND separation' "Nd/Dy/Tb 专搜"

echo
echo "=================================================================="
echo "注：以上只列有 PMCID 的命中。下一步对每个 PMCID 检查 supplementaryFiles。"
echo "=================================================================="
