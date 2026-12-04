import fs from 'node:fs';
function analyze(i){
 const assert=(b,m)=>{if(!b)throw Error(m)},lg=Math.log10,mean=a=>a.reduce((s,v)=>s+v,0)/a.length,rmse=a=>Math.sqrt(mean(a.map(x=>x*x))),round=x=>+x.toFixed(10);
 assert(Object.keys(i.radii).length===15&&Object.keys(i.old).length===15&&i.liu.length===14,"radius input counts");
 const audit=Object.entries(i.old).map(([metal,value])=>({metal,old:value,...i.radii[metal],exact_CN:Object.entries(i.radii[metal]).filter(([k,v])=>Math.abs(v-value)<1e-8).map(([k])=>k)}));
 const data=i.liu.map(r=>({m:r.metal,Z:+r.atomic_number,y:lg(+r.D_LI)}));
 const features={old:r=>1/i.old[r.m],cn6:r=>1/i.radii[r.m].cn6,cn8:r=>1/i.radii[r.m].cn8,cn9:r=>1/i.radii[r.m].cn9,Z:r=>r.Z};
 const lag=(a,x,f)=>a.reduce((s,r,j)=>s+r.y*a.reduce((p,q,k)=>j===k?p:p*(x-f(q))/(f(r)-f(q)),1),0);
 const models=Object.entries(features).map(([name,f])=>{const train=data.filter(r=>["La","Eu","Yb"].includes(r.m)),test=data.filter(r=>!["La","Eu","Yb"].includes(r.m));return {name,rmse:rmse(test.map(r=>r.y-lag(train,f(r),f))),n:test.length}});
 const c=i.chen,tri=[],lookup=(a,b)=>c.rows[a][b-a-1];let n=c.metals.length;
 for(let a=0;a<n;a++)for(let b=a+1;b<n;b++)for(let d=b+1;d<n;d++){
 const [ab,u]=lookup(a,b),[bc,v]=lookup(b,d),[ac,w]=lookup(a,d);assert(ab>u&&bc>v&&ac>w,"positive");
 const ratio=ab*bc/ac,lo=(ab-u)*(bc-v)/(ac+w),hi=(ab+u)*(bc+v)/(ac-w);tri.push({triple:[c.metals[a],c.metals[b],c.metals[d]],ratio,log_residual:lg(ratio),range:[lo,hi],covers1:lo<=1&&hi>=1});
 }
 const T14={pair_count:28,triples:tri,n:tri.length,cover_count:tri.filter(t=>t.covers1).length,max_deviation:Math.max(...tri.map(t=>Math.abs(t.ratio-1))),worst:tri.reduce((a,b)=>Math.abs(a.ratio-1)>Math.abs(b.ratio-1)?a:b)};
 const sh=i.shimojo,ph=Object.fromEntries(sh.metals.map((m,j)=>[m,sh.pH50[j]])),sp=[];
 for(let a=0;a<sh.metals.length;a++)for(let b=a+1;b<sh.metals.length;b++){let l=sh.metals[a],h=sh.metals[b],d=3*(ph[l]-ph[h]);sp.push({pair:h+"/"+l,logSF_model:d,SF_model:10**d})}
 const T15={pH_min:Math.min(...sh.pH50),pH_max:Math.max(...sh.pH50),pKa_difference:sh.pKa_short_chain.S[0]-sh.pKa_short_chain.O[0],pKa_endpoint_range:[sh.pKa_short_chain.S[0]-sh.pKa_short_chain.S[1]-sh.pKa_short_chain.O[0]-sh.pKa_short_chain.O[1],sh.pKa_short_chain.S[0]+sh.pKa_short_chain.S[1]-sh.pKa_short_chain.O[0]+sh.pKa_short_chain.O[1]],pairs:sp,max_SF:sp.reduce((a,b)=>a.SF_model>b.SF_model?a:b),min_SF:sp.reduce((a,b)=>a.SF_model<b.SF_model?a:b),Lu_La:sp.find(x=>x.pair==="Lu/La"),Pr_Lu:10**(3*(ph.Lu-ph.Pr))};
 const odds=p=>p/(100-p),gains=Object.entries(i.an.E_pct).map(([m,[cl,no]])=>({metal:m,odds_fold:odds(no)/odds(cl),rounding_range:[odds(no-.5)/odds(cl+.5),odds(no+.5)/odds(cl-.5)]}));
 const anPairs=[];for(let a=0;a<gains.length;a++)for(let b=a+1;b<gains.length;b++){let A=gains[a],B=gains[b],ea=i.an.E_pct[A.metal],eb=i.an.E_pct[B.metal];anPairs.push({pair:B.metal+"/"+A.metal,SF_Cl:odds(eb[0])/odds(ea[0]),SF_NO3:odds(eb[1])/odds(ea[1]),ratio:B.odds_fold/A.odds_fold,rounding_range:[B.rounding_range[0]/A.rounding_range[1],B.rounding_range[1]/A.rounding_range[0]]})}
 const nm=i.nomizu,nd=Object.fromEntries(nm.metals.map((m,j)=>[m,nm.D[j]])),adj=nm.metals.slice(1).map((m,j)=>({pair:m+"/"+nm.metals[j],SF:nd[m]/nd[nm.metals[j]]}));
 const T17={Gd_La:nd.Gd/nd.La,mask_fold:(nd.Gd/nd.La)/nm.baseline_Gd_La,Sm_Nd:nd.Sm/nd.Nd,Lu_La:nd.Lu/nd.La,Dy_Nd:nd.Dy/nd.Nd,adjacent_observed:adj,nonmonotone:adj.filter(x=>x.SF<1),TMDGA_fold:nm.TMDGA_Gd_Lu.map(x=>x/nm.baseline_Gd_Lu),TEDGA_fold:nm.TEDGA_Gd_Lu.map(x=>x/nm.baseline_Gd_Lu),shaking_cv:Object.fromEntries(Object.entries(nm.shaking).map(([m,rows])=>[m,rows.map(([v,u])=>u/v)]))};
 const T18=[];for(let j=0;j<3;j++)for(let [h,l] of [["Nd","La"],["Eu","La"],["Eu","Nd"]]){let delta=i.mowafy.n[h][j]-i.mowafy.n[l][j];T18.push({acid:i.mowafy.acid[j],pair:h+"/"+l,delta_n:delta,SF_factor_for_10x_L:10**delta})}
 assert(tri.length===56&&sp.length===91&&T18.length===9,"output counts");
 return {T13:{audit,models,wrong_CN8:audit.filter(x=>!x.exact_CN.includes("cn8")).length},T14,T15,T16:{gains,pairs:anPairs},T17,T18};
}
const i=JSON.parse(fs.readFileSync(new URL('./round3_inputs.json',import.meta.url),'utf8'));const got=analyze(i),expected=JSON.parse(fs.readFileSync(new URL('./round3_results.json',import.meta.url),'utf8'));function eq(a,b){if(typeof a==='number'&&typeof b==='number')return Math.abs(a-b)<1e-10*Math.max(1,Math.abs(a),Math.abs(b));if(a===null||b===null||typeof a!=='object'||typeof b!=='object')return a===b;return Object.keys(a).length===Object.keys(b).length&&Object.keys(a).every(k=>Object.hasOwn(b,k)&&eq(a[k],b[k]));}if(!eq(got,expected))throw Error('replay mismatch');console.log('PASS T13–T18');
