#!/usr/bin/env node
'use strict';
const fs = require('node:fs');

// CALIBER_CARD (7 fields)
const CALIBER_CARD = {
  question: 'Does an independently published DGA positional-isomer comparison show a metal-dependent ligand effect consistent with non-separable extraction response?',
  data: 'Published Table 1 from Liu et al., RSC Advances 2022, DOI 10.1039/D1RA07020G; values must be manually transcribed into a local CSV from the article.',
  denominator: '14 lanthanides (La-Lu excluding Pm), two DGA isomers; one matched comparison table at 3 M HNO3.',
  unit: 'log10(D_LI)-log10(D_LII); D is dimensionless.',
  method: 'Compute per-metal logD contrast, locate sign crossover and maximum contrast, summarize predeclared light/middle/heavy blocks; propagate tabulated ± values only as a diagnostic assuming independence.',
  exclusions: 'Do not pool with Mowafy2014 matrix; the L(I) curve is cited as prior work in the article, and source-level independence of both columns is not established.',
  decision: 'External qualitative stress test only. No causal claim, no pooled PCA, no formal significance from the printed ± values.'
};

function parseCsv(s) {
  const lines = s.trim().split(/\r?\n/);
  const headers = lines.shift().split(',').map(x => x.trim());
  return lines.filter(Boolean).map(line => {
    const cells = line.split(',').map(x => x.trim());
    return Object.fromEntries(headers.map((h, i) => [h, cells[i]]));
  });
}
function analyze(rows) {
  const expected = ['La','Ce','Pr','Nd','Sm','Eu','Gd','Tb','Dy','Ho','Er','Tm','Yb','Lu'];
  if (rows.length !== 14 || rows.map(x => x.metal).join('|') !== expected.join('|')) {
    throw new Error('BLOCKED_DENOMINATOR_OR_ORDER_MISMATCH');
  }
  const out = rows.map(r => {
    const a=+r.LI_D, sa=+r.LI_err, b=+r.LII_D, sb=+r.LII_err;
    if (![a,sa,b,sb].every(Number.isFinite) || a<=0 || b<=0 || sa<0 || sb<0) throw new Error('BLOCKED_INVALID_CELL');
    const delta=Math.log10(a)-Math.log10(b);
    const propagated=Math.sqrt((sa/a)**2+(sb/b)**2)/Math.LN10;
    return {metal:r.metal, delta_log10D:delta, nominal_propagated_reported_error:propagated, LI_over_LII:a/b};
  });
  const groups = [
    {name:'light_La_Nd', start:0, end:4},
    {name:'middle_Sm_Gd', start:4, end:7},
    {name:'heavy_Tb_Lu', start:7, end:14}
  ].map(g => {
    const v=out.slice(g.start,g.end).map(x=>x.delta_log10D);
    return {name:g.name,n:v.length,mean:v.reduce((s,x)=>s+x,0)/v.length,min:Math.min(...v),max:Math.max(...v)};
  });
  const max=out.reduce((a,b)=>Math.abs(b.delta_log10D)>Math.abs(a.delta_log10D)?b:a);
  return {
    caliber_card:CALIBER_CARD,
    source:{doi:'10.1039/D1RA07020G',url:'https://pmc.ncbi.nlm.nih.gov/articles/PMC8978646/',table:'Table 1'},
    denominator:{nMetals:14,nLigands:2,condition:'3 M HNO3; aqueous Ln initial concentration 3 mM; organic diluent 40/60 (v/v) n-octanol/kerosene; O:A=1:1; 30 min; 25 C not assumed unless source explicitly confirms'},
    contrast_definition:'delta = log10(D_LI)-log10(D_LII)',
    rows:out,
    sign:{positive:out.filter(x=>x.delta_log10D>0).length,negative:out.filter(x=>x.delta_log10D<0).length,first_positive:out.find(x=>x.delta_log10D>0)?.metal},
    max_absolute_contrast:max,
    blocks:groups,
    local_Gd_excess_vs_Eu_Tb_midpoint:out[6].delta_log10D-(out[5].delta_log10D+out[7].delta_log10D)/2,
    interpretation:'Both extractants contain the DGA ether bridge; the comparison changes the distribution of methyl/octyl substituents across the two amide nitrogens. A strong metal-dependent contrast therefore shows that the ether bridge alone cannot specify extraction response. The crossover and large middle/heavy contrasts are compatible with ligand-geometry/coordination effects, but do not identify a unique mechanism.',
    limitations:[
      'L(I) extraction data are described by the paper as obtained in previous studies; the two columns are presented under a common comparison condition but their independent experimental provenance must be traced.',
      'The printed ± values are not assumed to be standard deviations or standard errors; propagated values are diagnostic only.',
      'One ligand pair and one condition block do not establish a general DGA law.',
      'Do not merge these 14-metal data with Mowafy2014 matrix or treat as a second fully independent replicate.',
      'The source reports 1:2 or 1:3 complexes; composition may vary and is not resolved here.'
    ]
  };
}
const input=process.argv[2]||'datasets/raw/DGA_isomer_2022_table1.csv';
const output=process.argv[3]||'outputs/u33/u36_isomer_external_check_result.json';
if(!fs.existsSync(input)){console.log(JSON.stringify({status:'BLOCKED_MISSING_INPUT',required:input,required_columns:['metal','LI_D','LI_err','LII_D','LII_err'],caliber_card:CALIBER_CARD},null,2));process.exitCode=2;}
else {const result=analyze(parseCsv(fs.readFileSync(input,'utf8')));fs.writeFileSync(output,JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify(result,null,2));}
