#!/usr/bin/env bash
# W1-b 对命中 PMC 检查 supplementaryFiles
#
# 用 EPMC 开放接口（DEC-019）：/europepmc/webservices/rest/PMC<id>/supplementaryFiles
# 只取响应头判断是否存在与大小，不下载全量（超大文件跳过）。
set -u
UA="dsh-research-audit/0.5 (academic metadata probe; EPMC open API only)"

check() {
  local pmc="$1" title="$2"
  local hdr
  hdr=$(curl -sS -o /dev/null -L --max-time 40 -w "%{http_code}|%{content_type}|%{size_download}" \
        -r 0-0 -H "User-Agent: $UA" \
        "https://www.ebi.ac.uk/europepmc/webservices/rest/${pmc}/supplementaryFiles" 2>&1)
  printf "%-14s %-58s %s\n" "$pmc" "$title" "$hdr"
}

echo "=========================================================================================================="
echo "W1-b 检查 supplementaryFiles（HTTP|content-type|前1字节响应）"
echo "=========================================================================================================="
check PMC13776602 "Ligand Design for REE Recovery Using AI"
check PMC13733266 "Ligand Local Rigidity as Descriptor of Ln Size Selectivity"
check PMC13491890 "Objective-Dependent Active Learning (sample-efficient)"
check PMC12943212 "Green Solvent Extraction & Selectivity of 4f-Ions"
check PMC13326659 "Selectivity source of D2EHPA for trivalent Ln"
check PMC11862928 "Configuration Search & Predictivity of Ln Selectivity"
check PMC12327835 "Yttrium separation by phosphorylcarboxylic acid (tetrad)"
check PMC12624388 "Kinetic interpretation: extractant & acid on Nd(III)"
check PMC13608097 "Nd/Ho Separation from Real NdFeB Leach"
check PMC13629374 "Kinetic Control of REE Separation (interfacial)"
check PMC13013227 "Ligand alkyl chain length / liposomes"
check PMC11444240 "Metadynamics Ln solvation free energy"
check PMC12300411 "Third-Phase Formation D2EHPA"
check PMC13573170 "Choline chloride-hexanoic acid DES"
check PMC12766893 "Monothiophosphinic acid impurities"
