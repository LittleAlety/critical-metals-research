import fs from "node:fs";
import assert from "node:assert/strict";
const readCSV=p=>{const a=fs.readFileSync(p,"utf8").trim().split(/\r?\n/),h=a.shift().split(",");return a.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[h[i],v])));};
const t1=readCSV("data/transcribed/nobley2025_table1_slopes.csv").map(r=>({...r,D:+r.D_Nd_vs_TODGA_slope,D2:+r.D_Nd_vs_TODGA_2sigma}));
const t2=readCSV("data/transcribed/nobley2025_table2_slopes.csv").map(r=>({...r,D:+r.D_Nd_vs_free_TODGA_overall_slope,D2:+r.overall_2sigma,low:+r.low_TODGA_slope,low2:+r.low_2sigma,high:+r.high_TODGA_slope,high2:+r.high_2sigma}));
const base1=t1.find(r=>r.modifier==="unmodified"),base2=t2.find(r=>r.modifier==="unmodified");
const compare=(rows,base,field,err)=>{
 const b=base[field],be=base[err];
 return rows.filter(r=>r!==base).map(r=>{
  const d=r[field]-b,combined=Math.sqrt(be**2+r[err]**2);
  return {modifier:r.modifier,baseline:b,estimate:r[field],difference:d,relative_change_pct:100*d/b,combined_reported_2sigma:combined,difference_over_combined_2sigma:d/combined};
 });
};
const output={
 status:"INDEPENDENT_SOURCE_SUMMARY_SLOPE_AUDIT",
source:{citation:"Nobley WS, Jensen MP. RSC Advances 2025;15:43941–43954. DOI:10.1039/d5ra06417a",license:"CC BY-NC 3.0",system:"Nd(III), TODGA in n-dodecane; DHOA/TBP phase modifier series",temperature_K:295.15,phase_ratio:"O/A=1:1",metal_initial_M:0.00490},
conditions:{
 DHOA_TODGA_slope_series:"[HNO3]aq=0.50 M; [Nd]init=4.90 mM; [TODGA]org=0.060–0.40 M; DHOA=0, 0.25, 1.0 M",
 TBP_TODGA_slope_series:"[HNO3]aq=0.50 M; [Nd]init=4.90 mM; [TODGA]org=0.060–0.40 M; TBP=0, 0.25, 1.0 M",
 DHOA_acid_dependence:"[TODGA]org=0.10 M; [Nd]init=4.90 mM; [HNO3]aq=0.20–3.0 M; DHOA=0, 0.25, 1.0 M"
},
table1:{
 rows:t1.map(r=>({modifier:r.modifier,D_Nd_vs_TODGA_slope:r.D,D_2sigma:r.D2,k_ao_TODGA_slope:+r.k_ao_vs_TODGA_slope,k_ao_TODGA_2sigma:+r.k_ao_vs_TODGA_2sigma,k_oa_TODGA_slope:+r.k_oa_vs_TODGA_slope,k_oa_TODGA_2sigma:+r.k_oa_vs_TODGA_2sigma,k_ao_nitrate_slope:+r.k_ao_vs_nitrate_activity_slope,k_ao_nitrate_2sigma:+r.k_ao_vs_nitrate_activity_2sigma,k_oa_nitrate_slope:+r.k_oa_vs_nitrate_activity_slope,k_oa_nitrate_2sigma:+r.k_oa_vs_nitrate_activity_2sigma})),
 DHOA_vs_unmodified:compare(t1,base1,"D","D2")
},
table2:{
 rows:t2.map(r=>({modifier:r.modifier,overall_slope:r.D,overall_2sigma:r.D2,low_loading_slope:r.low,low_loading_2sigma:r.low2,high_loading_slope:r.high,high_loading_2sigma:r.high2})),
 TBP_vs_unmodified:compare(t2,base2,"D","D2")
},
evidence_boundary:{
 what_it_adds:"Independent source-conditioned Nd distribution and extraction-order constraints under varied acid and phase-modifier conditions; a useful external constraint on the acid/ligand/outer-sphere part of the model.",
 what_it_does_not_add:"No direct organic water concentration series in the main article's tabulated slope results; it cannot independently validate the water-loading term or the full coupled acid-water-metal model.",
 raw_data_status:"The paper states equilibrium D and rate data are in the SI. SI PDF retrieval was not completed in this audit; only the published summary slope tables and main-text conditions are transcribed here.",
 interpretation:"DHOA leaves the D-vs-TODGA slope close to the unmodified case, while TBP lowers the reported overall and low-loading slopes and is associated with mixed TODGA/TBP coordination. The source supports treating phase modifiers as mechanistically distinct components, not a universal scalar polarity correction."
},
limitations:[
"Summary slopes are not raw row-level D observations.",
"The combined-2sigma difference metric assumes independent reported uncertainties and is descriptive, not a formal hypothesis test.",
"Nd only; no lanthanide-series selectivity data in this slope table.",
"No direct organic water-loading observations in this table set.",
"Do not pool these observations with Baldwin 2018 or Woodhead 2019; their condition blocks and observables differ."
]
};
assert(t1.length===3&&t2.length===3,"expected three modifier conditions per table");
assert(Math.abs(base1.D-3.33)<1e-12&&Math.abs(base2.D-3.25)<1e-12,"baseline transcription");
console.log(JSON.stringify(output,null,2));
