import fs from "node:fs";
const lines=fs.readFileSync("data/transcribed/baldwin2018_table_s4_water_loading.csv","utf8").trim().split(/\r?\n/),header=lines.shift().split(",");
const rows=lines.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[header[i],v]))).filter(r=>!r.element.startsWith("baseline")).map(r=>({element:r.element,M:+r.organic_lanthanide_conc_M,W:+r.water_conc_M}));
const baseline=0.046,light=["La","Pr","Sm"],heavy=["Gd","Dy","Tm"],elements=[...light,...heavy];
const slope=rs=>rs.reduce((s,r)=>s+r.M*(r.W-baseline),0)/rs.reduce((s,r)=>s+r.M*r.M,0);
const rmse=(rs,p)=>Math.sqrt(rs.reduce((s,r)=>s+(r.W-p(r))**2,0)/rs.length);
const pooled=slope(rows),lightSlope=slope(rows.filter(r=>light.includes(r.element))),heavySlope=slope(rows.filter(r=>heavy.includes(r.element)));
const predP=r=>baseline+pooled*r.M,predG=r=>baseline+(light.includes(r.element)?lightSlope:heavySlope)*r.M;
const loeo=kind=>{let ss=0,n=0;for(const el of elements){const train=rows.filter(r=>r.element!==el),test=rows.filter(r=>r.element===el);const b=kind==="pooled"?slope(train):{light:slope(train.filter(r=>light.includes(r.element))),heavy:slope(train.filter(r=>heavy.includes(r.element)))};for(const r of test){const h=kind==="pooled"?b:(light.includes(r.element)?b.light:b.heavy);ss+=(r.W-(baseline+h*r.M))**2;n++;}}return Math.sqrt(ss/n);};
const out={
 source:"Baldwin et al. 2018, DOI 10.1021/acscentsci.8b00223, Supporting Information Table S4",
 n:rows.length,baseline_water_M:baseline,
 group_definition:"Light = La/Pr/Sm; middle-heavy = Gd/Dy/Tm. Split is pre-specified from the article's stated break/plateau at Gd, not selected by optimizing this dataset.",
 slopes:{pooled,light:lightSlope,heavy:heavySlope},
 in_sample_RMSE_M:{pooled:rmse(rows,predP),two_group:rmse(rows,predG)},
 leave_one_element_out_RMSE_M:{pooled:loeo("pooled"),two_group:loeo("group")},
 improvement:{in_sample_fraction:1-rmse(rows,predG)/rmse(rows,predP),LOEO_fraction:1-loeo("group")/loeo("pooled")},
 interpretation:"The two-group slope model is descriptively more predictive than one pooled slope in leave-one-element-out validation, but remains an empirical loading interpolation and not a speciation/coordination model.",
 limitations:["Rounded concentrations; no pointwise uncertainty estimates supplied for Figure 3a.","Only six elements and one solvent/acid/salt condition block.","The split follows the published Gd breakpoint and is not an independent replication.","No water activity or free TODGA activity is measured; h is not a stoichiometric coordination number."]
};
if(rows.length!==29)throw new Error("Baldwin table row count mismatch");
console.log(JSON.stringify(out,null,2));
