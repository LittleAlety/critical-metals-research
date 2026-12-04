import fs from 'node:fs';
function analyze(i){
const d=i.data,log=Math.log10,assert=(x,m)=>{if(!x)throw Error(m)};assert(d.matrix.length===30&&d.eq.length===28&&d.table.length===14,"shape");
function get(l,L,a){let r=d.matrix.filter(x=>x.ligand===l&&+x.L_M===L&&+x.acid_M===a);assert(r.length===1,"matrix unique");return +r[0].D_Nd}
const Ls=[.024,.072,.12],as=[1,2,3,4,6],matrix=[],peaks=[],interaction=[];
for(let L of Ls)for(let a of as){let A=get("LI",L,a),B=get("LII",L,a);assert(A>0&&B>0,"positive D");matrix.push({L,acid:a,D_LI:A,D_LII:B,ratio:A/B,log_ratio:log(A/B)})}
for(let l of ["LI","LII"])for(let L of Ls){let a=as.reduce((x,y)=>get(l,L,x)>get(l,L,y)?x:y);peaks.push({ligand:l,L,peak_acid:a,D:get(l,L,a)})}
for(let a of as)interaction.push({acid:a,I:log(get("LI",.12,a)/get("LII",.12,a))-log(get("LI",.024,a)/get("LII",.024,a))});
let sf=d.pm.filter(r=>r.metric==="reported_SF"),mod=[];assert(sf.length===35,"SF count");for(let pair of new Set(sf.map(r=>r.metal_or_pair))){let rows=sf.filter(r=>r.metal_or_pair===pair),b=rows.find(r=>r.modifier==="none"),v=+b.value,u=+b.reported_uncertainty;assert(rows.length===7&&v>u,"baseline");for(let r of rows.filter(r=>r!==b)){let x=+r.value,w=+r.reported_uncertainty;assert(x>w,"positive interval");mod.push({pair,id:r.record_id,modifier:r.modifier,pct:+r.modifier_vol_pct,SF:x,u:w,base:v,base_u:u,ratio:x/v,lower:(x-w)/(v+u),upper:(x+w)/(v-u),disjoint:x+w<v-u||x-w>v+u})}}
let pe=d.eq.map(r=>{let l=r.source==="Liu2020"?"LI":"LII",t=d.table.find(t=>t.metal===r.metal),n=+r.slope_n,b=+r.intercept_b,D=+t["D_"+l],u=+t["unc_"+l];assert(n>0&&D>u,"positive");let f=10**((log(D)-b)/n)/.024,lo=10**((log(D-u)-b)/n)/.024;return {ligand:l,metal:r.metal,n,b,D,u,required_over_total:f,lower_over_total:lo,impossible:f>1,impossible_lower:lo>1}});
let temp=[];for(let L of [.1,.2])for(let initial of [1.02,3.05]){let a=d.woodTemp.filter(r=>r.L===L&&r.initial===initial).sort((a,b)=>a.T-b.T);assert(a.length===5,"temp shape");temp.push({L,initial,start:a[0].org,end:a[4].org,decline_pct:100*(1-a[4].org/a[0].org),monotone:a.every((r,j)=>!j||r.org<a[j-1].org)})}
let spec=d.woodSpec.map(r=>({...r,free_M:r.L*r.free_pct/100}));return {matrix,peaks,interaction,mod,pe,temp,spec,summary:{ratio_range:[Math.min(...matrix.map(r=>r.ratio)),Math.max(...matrix.map(r=>r.ratio))],LI_wins:matrix.filter(r=>r.ratio>1).length,disjoint:Object.fromEntries([...new Set(mod.map(r=>r.pair))].map(p=>[p,mod.filter(r=>r.pair===p&&r.disjoint).length])),PE00_impossible:pe.filter(r=>r.impossible).length,PE00_lower:pe.filter(r=>r.impossible_lower).length,PE00_LI:pe.filter(r=>r.ligand==="LI"&&r.impossible).length,PE00_LII:pe.filter(r=>r.ligand==="LII"&&r.impossible).length,acid_free_fold:spec.find(r=>r.id.endsWith("04")).free_M/spec.find(r=>r.id.endsWith("06")).free_M,octanol_free_fold:spec.find(r=>r.id.endsWith("02")).free_M/spec.find(r=>r.id.endsWith("08")).free_M}}
}
const i=JSON.parse(fs.readFileSync(new URL('./inputs.json',import.meta.url),'utf8'));
const a=analyze(i);
const expected=fs.readFileSync(new URL('./results.json',import.meta.url),'utf8');
if(JSON.stringify(a,null,2)+'\n'!==expected) throw Error('mismatch');
console.log('PASS',a.summary);
