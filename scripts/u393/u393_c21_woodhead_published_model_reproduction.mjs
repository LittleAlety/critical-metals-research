import fs from "node:fs";

const file="data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv";
const lines=fs.readFileSync(file,"utf8").trim().split(/\r?\n/);
const header=lines.shift().split(",");
const rows=lines.map(line=>Object.fromEntries(line.split(",").map((v,i)=>[header[i],v])));
const fit=rows.filter(r=>r.used_in_fitting==="true");
const beta=[
  {i:4,j:1,b:9.056e-7},
  {i:3,j:1,b:9.009e-5},
  {i:2,j:1,b:0.02193},
  {i:1,j:1,b:0.4482},
  {i:2,j:2,b:0.4987}
];
const gamma=H=>0.108/((0.5962+H)**2)+0.6100+0.1131*H-0.002716*H*H;
function predictOrganicAcid(H,Ttotal){
  const g=gamma(H);
  const terms=beta.map(s=>({...s,c:s.b*g**(2*s.i)*H**(2*s.i)}));
  let lo=0,hi=Ttotal;
  for(let k=0;k<120;k++){
    const mid=(lo+hi)/2;
    const used=mid+terms.reduce((sum,s)=>sum+s.j*s.c*mid**s.j,0);
    if(used>Ttotal)hi=mid;else lo=mid;
  }
  const free=(lo+hi)/2;
  return terms.reduce((sum,s)=>sum+s.i*s.c*free**s.j,0);
}
const scored=fit.map(r=>{
  const H=Number(r.hno3_aq_equilibrium_M),T=Number(r.todga_M),obs=Number(r.hno3_org_equilibrium_M);
  const pred=predictOrganicAcid(H,T);
  return {series:Number(r.series),H,T,obs,pred,relative_error:(pred-obs)/obs};
});
const metrics=a=>({
  n:a.length,
  rmse_relative:Math.sqrt(a.reduce((s,r)=>s+r.relative_error**2,0)/a.length),
  mean_absolute_relative_error:a.reduce((s,r)=>s+Math.abs(r.relative_error),0)/a.length
});
const result={
  source:"Woodhead et al. 2019, DOI 10.1080/07366299.2019.1625201, Table SI 2; Table 3 published constants",
  rows_total:rows.length,rows_marked_for_fit:fit.length,
  published_beta:beta,
  gamma_s:{A:0.108,B:0.5962,C:0.6100,D:0.1131,E:-0.002716},
  reproduction_all:metrics(scored),
  reproduction_by_series:Object.fromEntries([1,2,4].map(s=>[String(s),metrics(scored.filter(r=>r.series===s))])),
  reproduction_by_equilibrium_acidity:{
    below_1_5:metrics(scored.filter(r=>r.H<1.5)),
    at_or_above_1_5:metrics(scored.filter(r=>r.H>=1.5))
  },
  interpretation:"Reproduction of the published conditional acid-adduct model using published constants; not a new fit and not a lanthanide D or separation-factor prediction."
};
if(rows.length!==74 || fit.length!==58)throw new Error("Table SI 2 row count mismatch");
if(Math.abs(result.reproduction_all.rmse_relative-0.099)<0.002) {
  console.log(JSON.stringify(result,null,2));
} else {
  throw new Error("Published-model reproduction outside 0.2 percentage-point tolerance");
}
