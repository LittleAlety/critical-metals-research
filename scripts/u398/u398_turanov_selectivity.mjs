import fs from "node:fs";
const [h,...lines]=fs.readFileSync("data/transcribed/turanov2023_main_text_selectivity.csv","utf8").trim().split(/\r?\n/);
const rows=lines.map(l=>Object.fromEntries(l.split(",").map((x,i)=>[h.split(",")[i],x])));
const a=rows.filter(r=>r.condition==="fig7"),ratio=+a[1].alpha_Lu_La/+a[0].alpha_Lu_La,RT=8.314462618*294.15/1000;
if(a.length!==2||rows.length!==5||a[0].aqueous_feed!==a[1].aqueous_feed||a[0].TODGA_M!==a[1].TODGA_M)throw Error("conditions");
const out={n_published_selectivities:rows.length,matched_fig7:{base:+a[0].alpha_Lu_La,modified:+a[1].alpha_Lu_La,ratio,log_double_difference:Math.log(ratio),conditional_selectivity_free_energy_change_kJmol:-RT*Math.log(ratio),temperature_K_nominal:294.15,synergy_ratio_reported_endpoints:52.5/9.5,relative_discrepancy_vs_synergy_ratio:(ratio/(52.5/9.5)-1)},fig10_and_neat:{DCE_to_neat:2630/144,nonane_TBP_to_neat:320/144,scope:"cross-medium descriptive only; distinct mechanisms, no identical-species transfer energy"},scope:"published main-text summaries, no raw D or uncertainty; matched nominal feed and total TODGA only; different organic compositions/activities; conditional -RT ln alpha not standard-state species transfer energy; synergy comparison is internal arithmetic consistency, not independent validation"};
console.log(JSON.stringify(out,null,2));
