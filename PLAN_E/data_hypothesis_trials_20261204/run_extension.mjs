import fs from 'node:fs';
function analyze(input){
 const assert=(b,m)=>{if(!b)throw Error(m)},log=Math.log10;
 assert(input.zhao.length===60,"Zhao row count");
 const metal=["La","Pr","Eu","Tb","Er","Yb"],acids=[1,2,3,4,6],alpha=[];
 const get=(p,a,m)=>{let r=input.zhao.filter(r=>r.panel===p&&+r.acid_M===a&&r.element===m);assert(r.length===1,"Zhao unique key");return r[0]};
 const val=(r,k)=>r[k].trim()===""?NaN:+r[k];
 for(const acid of acids)for(let j=1;j<metal.length;j++)for(let k=0;k<j;k++){
 const heavy=metal[j],light=metal[k],r=[get("L1_alpha",acid,heavy),get("L1_alpha",acid,light),get("L2_beta",acid,heavy),get("L2_beta",acid,light)];
 const e=r.map(x=>val(x,"D_extracted")),v=r.map(x=>val(x,"D_visual"));
 const valid=x=>x.every(y=>Number.isFinite(y)&&y>0),contrast=x=>log(x[0])-log(x[1])-log(x[2])+log(x[3]);
 const x=valid(e)?contrast(e):null,y=valid(v)?contrast(v):null;
 // Range across both recorded readings independently; NOT statistical uncertainty.
 const lo=e.map((z,i)=>Math.min(z,v[i])),hi=e.map((z,i)=>Math.max(z,v[i]));
 const bounds=valid(lo)&&valid(hi)?[contrast([lo[0],hi[1],hi[2],lo[3]]),contrast([hi[0],lo[1],lo[2],hi[3]])]:null;
 alpha.push({acid,pair:heavy+"/"+light,extracted_log_SF_ratio:x,visual_log_SF_ratio:y,reading_range:bounds,stable_sign:bounds?bounds[0]>0?"alpha":bounds[1]<0?"beta":"ambiguous":"unresolved"});
 }
 const pairSweep=[];
 for(let j=1;j<metal.length;j++)for(let k=0;k<j;k++){let pair=metal[j]+"/"+metal[k],a=alpha.filter(r=>r.pair===pair),pos=a.filter(r=>r.stable_sign==="alpha").map(r=>r.acid),neg=a.filter(r=>r.stable_sign==="beta").map(r=>r.acid);pairSweep.push({pair,alpha_acids:pos,beta_acids:neg,robust_reading_sign_reversal:pos.length>0&&neg.length>0})}
 const ligands=["TBDGA","THDGA","TODGA","TDDGA"],chain=[4,6,8,12],metals=["La","Nd","Sm","Eu","Gd","Dy","Er","Lu"];
 const D=(l,m)=>{let r=input.mowafy.filter(r=>r.normalized_ligand===l&&r.metal===m);assert(r.length===1,"Mowafy unique");assert(+r[0].D>0,"positive D");return +r[0].D};
 const all=[];for(let j=1;j<metals.length;j++)for(let k=0;k<j;k++){
 const heavy=metals[j],light=metals[k],rows=ligands.map((l,i)=>({chain:chain[i],D_heavy:D(l,heavy),D_light:D(l,light),SF:D(l,heavy)/D(l,light)}));
 const max=(key)=>rows.filter(r=>r[key]===Math.max(...rows.map(x=>x[key]))).map(r=>r.chain);
 const dmax=max("D_heavy"),sfmax=max("SF");
 const pareto=rows.filter(r=>!rows.some(q=>q.D_heavy>=r.D_heavy&&q.SF>=r.SF&&(q.D_heavy>r.D_heavy||q.SF>r.SF))).map(r=>r.chain);
 all.push({pair:heavy+"/"+light,rows,D_peak:dmax,SF_peak:sfmax,same_peak:dmax.some(x=>sfmax.includes(x)),pareto});
 }
 const count=(a,f)=>a.filter(f).length,summary={alpha_total:alpha.length,alpha_positive_both_readings:count(alpha,x=>x.reading_range!==null),alpha_stable_alpha:count(alpha,x=>x.stable_sign==="alpha"),alpha_stable_beta:count(alpha,x=>x.stable_sign==="beta"),alpha_ambiguous:count(alpha,x=>x.stable_sign==="ambiguous"),alpha_unresolved:count(alpha,x=>x.stable_sign==="unresolved"),alpha_robust_reversal_pairs:pairSweep.filter(x=>x.robust_reading_sign_reversal),chain_pair_count:all.length,chain_same_peak:count(all,x=>x.same_peak),chain_SF_peak_counts:Object.fromEntries(chain.map(c=>[c,count(all,r=>r.SF_peak.includes(c))])),chain_pareto_counts:Object.fromEntries(chain.map(c=>[c,count(all,r=>r.pareto.includes(c))]))};
 assert(alpha.length===75&&all.length===28,"output size");return {summary,alpha,pairSweep,chainPairs:all};
}
const input=JSON.parse(fs.readFileSync(new URL('./extension_inputs.json',import.meta.url),'utf8'));
const actual=JSON.stringify(analyze(input),null,2)+'\n';
if(actual!==fs.readFileSync(new URL('./extension_results.json',import.meta.url),'utf8'))throw Error('result mismatch');
console.log('PASS',JSON.parse(actual).summary);
