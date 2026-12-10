// U389: retrospective nested prediction benchmark; run from repository root.
import fs from 'node:fs';
function csv(s){let rows=[],r=[],v="",q=false;s=s.replace(/^\uFEFF/,"");for(let i=0;i<s.length;i++){let c=s[i];if(q){if(c==='"'){if(s[i+1]==='"'){v+='"';i++}else q=false}else v+=c;}else if(c==='"'){if(v!=="")throw Error("malformed CSV quote");q=true;}else if(c===","){r.push(v);v="";}else if(c==="\n"||c==="\r"){if(c==="\r"&&s[i+1]==="\n")i++;r.push(v);if(r.some(x=>x!==""))rows.push(r);r=[];v="";}else v+=c;}if(q)throw Error("unterminated quote");if(v||r.length){r.push(v);rows.push(r)}let h=rows.shift();if(new Set(h).size!==h.length)throw Error("duplicate header");return rows.map((r,i)=>{if(r.length!==h.length)throw Error("ragged CSV line "+(i+2));return Object.fromEntries(h.map((k,j)=>[k,r[j]]))});}
function analyze(wide,mow,ledger){
 const steps=[];const add=(task,status,result)=>steps.push({id:String(steps.length+1).padStart(2,"0"),task,status,result});
 const z={La:57,Ce:58,Pr:59,Nd:60,Sm:62,Eu:63,Gd:64,Tb:65,Dy:66,Ho:67,Er:68,Tm:69,Yb:70,Lu:71};
 const uniq=a=>[...new Set(a)]; const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
 const stats=e=>({n:e.length,rmse:Math.sqrt(mean(e.map(x=>x*x))),mae:mean(e.map(Math.abs)),bias:mean(e)});
 const cens=new Set(ledger.filter(r=>r.source_id==="S1_stamberga2020"&&r.censoring!=="NONE").map(r=>r.ligand_id+"|"+r.metal));
 const S=[],W=[];
 for(const r of wide)for(const [l,v] of Object.entries(r))if(l!=="element"&&v.trim()&&!cens.has(l+"|"+r.element)){let y=Number(v)*Math.LN10;if(!Number.isFinite(y))throw Error("bad logD");S.push({l,m:r.element,y});}
 for(const r of mow){let v=Number(r.D);if(!(v>0))throw Error("bad D");W.push({l:r.normalized_ligand,m:r.metal,y:Math.log(v)});}
 const packs=[["Stamberga",S],["Mowafy",W]].map(([name,data])=>{let ls=uniq(data.map(r=>r.l)).sort(),ms=uniq(data.map(r=>r.m)).sort((a,b)=>z[a]-z[b]);if(data.some(r=>!z[r.m])||new Set(data.map(r=>r.l+"|"+r.m)).size!==data.length)throw Error("bad keys");return {name,ls,ms,rows:data.map(r=>({i:ls.indexOf(r.l),j:ms.indexOf(r.m),y:r.y}))};});
 if(S.length!==185||W.length!==80)throw Error("source changed");
 add("Frozen censor-aware numeric panel reconciliation","PASS",packs.map(p=>({name:p.name,n:p.rows.length,ligands:p.ls.length,metals:p.ms.length})));
 add("Observation graph and missing-cell inventory","AUDITED",packs.map(p=>({name:p.name,missing:p.ls.length*p.ms.length-p.rows.length,min_ligand_degree:Math.min(...p.ls.map((_,i)=>p.rows.filter(r=>r.i===i).length)),min_metal_degree:Math.min(...p.ms.map((_,j)=>p.rows.filter(r=>r.j===j).length))})));
 function solve(A,b){let n=b.length,M=A.map((r,i)=>[...r,b[i]]);for(let k=0;k<n;k++){let p=k;for(let i=k+1;i<n;i++)if(Math.abs(M[i][k])>Math.abs(M[p][k]))p=i;[M[k],M[p]]=[M[p],M[k]];if(Math.abs(M[k][k])<1e-12)throw Error("singular");let a=M[k][k];for(let j=k;j<=n;j++)M[k][j]/=a;for(let i=0;i<n;i++)if(i!==k){let q=M[i][k];for(let j=k;j<=n;j++)M[i][j]-=q*M[k][j];}}return M.map(r=>r[n]);}
 function reg(X,y,pen){let d=pen.length,A=Array.from({length:d},(_,i)=>Array.from({length:d},(_,j)=>i===j?pen[i]:0)),b=Array(d).fill(0);for(let k=0;k<X.length;k++)for(let i=0;i<d;i++){b[i]+=X[k][i]*y[k];for(let j=0;j<d;j++)A[i][j]+=X[k][i]*X[k][j];}return solve(A,b);}
 const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
 const sol=reg([[1,0],[1,1],[1,2]],[2,5,8],[0,0]);if(Math.abs(sol[0]-2)>1e-10||Math.abs(sol[1]-3)>1e-10)throw Error("ridge selftest");
 add("Linear system / regression unit check","PASS",{intercept:sol[0],slope:sol[1]});
 // Alternating ridge regression, fixed training-only global mean. Identifiable predictions rather than unique latent coordinates.
 function fit(p,train,q,lambda){
  const mu=mean(train.map(r=>r.y)),d=q+1, groupsI=p.ls.map((_,i)=>train.filter(r=>r.i===i)),groupsJ=p.ms.map((_,j)=>train.filter(r=>r.j===j));
  let best=null;
  for(let seed=0;seed<(q?2:1);seed++){
   let U=p.ls.map((_,i)=>[0,...Array.from({length:q},(_,k)=>.1*Math.sin((i+1)*(k+2)*(seed+1)))]),V=p.ms.map((_,j)=>[0,...Array.from({length:q},(_,k)=>.1*Math.cos((j+1)*(k+2)*(seed+1)))]);
   const pred=r=>mu+U[r.i][0]+V[r.j][0]+dot(U[r.i].slice(1),V[r.j].slice(1));
   const obj=()=>train.reduce((s,r)=>s+(pred(r)-r.y)**2,0)+lambda*[...U,...V].reduce((s,v)=>s+dot(v,v),0);
   let prev=obj(),converged=false,iterations=0;
   for(let t=0;t<800;t++){iterations=t+1;
    U=groupsI.map(rs=>rs.length?reg(rs.map(r=>[1,...V[r.j].slice(1)]),rs.map(r=>r.y-mu-V[r.j][0]),Array(d).fill(lambda)):Array(d).fill(0));
    V=groupsJ.map(rs=>rs.length?reg(rs.map(r=>[1,...U[r.i].slice(1)]),rs.map(r=>r.y-mu-U[r.i][0]),Array(d).fill(lambda)):Array(d).fill(0));
    let next=obj();if(next>prev+1e-8*Math.max(1,prev))throw Error("ALS objective increased");if(prev-next<=1e-7*Math.max(1,prev)){converged=true;prev=next;break;}prev=next;
   }
   const candidate={predict:pred,objective:prev,converged,iterations};
   if(!best||candidate.objective<best.objective)best=candidate;
  }
  return best;
 }
 function split(p,folds,offset){return p.rows.map(r=>({ ...r,fold:(r.i+2*r.j+offset)%folds }));}
 function checkSplit(p,rows,k){for(let f=0;f<k;f++){const tr=rows.filter(r=>r.fold!==f),te=rows.filter(r=>r.fold===f);if(!te.length||te.some(r=>!tr.some(t=>t.i===r.i)||!tr.some(t=>t.j===r.j)))throw Error("cold start in cell folds");}}
 packs.forEach(p=>checkSplit(p,split(p,5,0),5));
 add("Deterministic five-fold cell split, coverage and target isolation","PASS",packs.map(p=>({name:p.name,folds:Array.from({length:5},(_,f)=>split(p,5,0).filter(r=>r.fold===f).length)})));
 const grid=[.03,.3,3], ranks=[0,1,2], cvResults=[];
 for(const p of packs){
  let foldRows=split(p,5,0),err=Object.fromEntries(ranks.map(q=>[q,[]])),chosen=[],baseline=[],rectangle=[],selected=[],outerNonconv=0,nonconv=0,fitCount=0,innerCoverage=0;
  for(let f=0;f<5;f++){let tr=foldRows.filter(r=>r.fold!==f),te=foldRows.filter(r=>r.fold===f);
   const candidatePred=[]; const tm=new Map(tr.map(t=>[t.i+'|'+t.j,t.y]));
   for(const r of te){baseline.push(mean(tr.filter(t=>t.i===r.i).map(t=>t.y))-r.y);let rect=[];for(let i=0;i<p.ls.length;i++)if(i!==r.i&&tm.has(i+'|'+r.j))for(let j=0;j<p.ms.length;j++)if(j!==r.j&&tm.has(r.i+'|'+j)&&tm.has(i+'|'+j))rect.push(tm.get(r.i+'|'+j)+tm.get(i+'|'+r.j)-tm.get(i+'|'+j));if(!rect.length)throw Error('rectangle empty');rect.sort((a,b)=>a-b);rectangle.push((rect[Math.floor((rect.length-1)/2)]+rect[Math.floor(rect.length/2)])/2-r.y);}
   for(let q of ranks){let scores=[];
    for(let lam of grid){let e=[];
     for(let g=0;g<3;g++){let train=tr.filter(r=>(2*r.i+r.j)%3!==g),val=tr.filter(r=>(2*r.i+r.j)%3===g);if(!val.length||val.some(r=>!train.some(t=>t.i===r.i)||!train.some(t=>t.j===r.j))){ // Cold entities get zero residual coordinates, explicitly track rather than drop.
       innerCoverage++;
      }
      let a=fit(p,train,q,lam);fitCount++;nonconv+=+!a.converged;e.push(...val.map(r=>a.predict(r)-r.y));}
     scores.push({lam,rmse:stats(e).rmse});
    }
    scores.sort((a,b)=>a.rmse-b.rmse||a.lam-b.lam);let a=fit(p,tr,q,scores[0].lam);fitCount++;nonconv+=+!a.converged;
    const errors=te.map(r=>a.predict(r)-r.y);err[q].push(...errors);outerNonconv+=+!a.converged;candidatePred.push({q,errors,innerRMSE:scores[0].rmse});chosen.push({outer:f,rank:q,lambda:scores[0].lam,outer_converged:a.converged,outer_iterations:a.iterations});
   }
   candidatePred.sort((a,b)=>a.innerRMSE-b.innerRMSE||a.q-b.q);selected.push(...candidatePred[0].errors);
  }
  if(ranks.some(q=>err[q].length!==p.rows.length))throw Error("outer denominator");
  cvResults.push({name:p.name,baseline:stats(baseline),rectangle:stats(rectangle),nested_rank_selection:stats(selected),models:ranks.map(q=>({rank:q,...stats(err[q])})),chosen,fitCount,outer_nonconverged:outerNonconv,nonconverged_best_starts:nonconv,inner_folds_with_cold_or_empty_validation:innerCoverage});
 }
 add("Nested tuning: ridge rank 0 (additive)","DESCRIPTIVE",cvResults.map(x=>({name:x.name,...x.models[0],baseline:x.baseline,rectangle:x.rectangle,nested_rank_selection:x.nested_rank_selection,lambda:x.chosen.filter(y=>y.rank===0).map(y=>y.lambda)})));
 add("Nested tuning: rank 1 interaction","DESCRIPTIVE",cvResults.map(x=>({name:x.name,...x.models[1],lambda:x.chosen.filter(y=>y.rank===1).map(y=>y.lambda)})));
 add("Nested tuning: rank 2 interaction","DESCRIPTIVE",cvResults.map(x=>({name:x.name,...x.models[2],lambda:x.chosen.filter(y=>y.rank===2).map(y=>y.lambda)})));
 add("ALS convergence and inner-fold coverage audit","AUDITED",cvResults.map(({name,fitCount,outer_nonconverged,nonconverged_best_starts,inner_folds_with_cold_or_empty_validation})=>({name,fitCount,outer_nonconverged,nonconverged_best_starts,inner_folds_with_cold_or_empty_validation})));
 add("Interaction gain relative to fitted additive null","DESCRIPTIVE",cvResults.map(x=>({name:x.name,rank1_relative_rmse_change:x.models[1].rmse/x.models[0].rmse-1,rank2_relative_rmse_change:x.models[2].rmse/x.models[0].rmse-1})));
 // Cold metal: use known Z as fixed external covariate. Per-ligand trend with regularization; no test-metal values.
 function cold(p,axis){let errors={mean:[],linear:[],quadratic:[]},edge={mean:[],linear:[],quadratic:[]},mid={mean:[],linear:[],quadratic:[]};
  let hold=axis==="metal"?p.ms:p.ls;
  for(let f=0;f<hold.length;f++){let tr=p.rows.filter(r=>(axis==="metal"?r.j:r.i)!==f),te=p.rows.filter(r=>(axis==="metal"?r.j:r.i)===f);
   for(let r of te){let rs=tr.filter(t=>axis==="metal"?t.i===r.i:t.j===r.j);if(!rs.length)throw Error("empty training group");
    if(axis==="ligand"){errors.mean.push(mean(rs.map(t=>t.y))-r.y);continue;}
    const x=j=>(z[p.ms[j]]-64)/7, yy=rs.map(t=>t.y),deg=[["mean",0],["linear",1],["quadratic",2]];
    for(let [label,d] of deg){let pred;if(d===0)pred=mean(yy);else {let X=rs.map(t=>Array.from({length:d+1},(_,k)=>x(t.j)**k)),w=reg(X,yy,[0,...Array(d).fill(.1)]);pred=dot(w,Array.from({length:d+1},(_,k)=>x(r.j)**k));}
     let e=pred-r.y;errors[label].push(e);(r.j===0||r.j===p.ms.length-1?edge:mid)[label].push(e);}
   }
  }
  return {name:p.name,axis,models:Object.fromEntries(Object.entries(errors).filter(([k,e])=>e.length).map(([k,e])=>[k,stats(e)])),...(axis==="metal"?{edge:Object.fromEntries(Object.entries(edge).map(([k,e])=>[k,stats(e)])),interior:Object.fromEntries(Object.entries(mid).map(([k,e])=>[k,stats(e)]))}:{})};
 }
 const cm=packs.map(p=>cold(p,"metal")),cl=packs.map(p=>cold(p,"ligand"));
 add("Leave-entire-metal-out: ligand mean baseline","DESCRIPTIVE",cm.map(x=>({name:x.name,...x.models.mean})));
 add("Leave-entire-metal-out: regularized atomic-number linear trend","DESCRIPTIVE",cm.map(x=>({name:x.name,...x.models.linear})));
 add("Leave-entire-metal-out: regularized atomic-number quadratic trend","DESCRIPTIVE",cm.map(x=>({name:x.name,...x.models.quadratic})));
 add("Separate terminal-metal extrapolation from interior prediction","DESCRIPTIVE",cm.map(x=>({name:x.name,edge:x.edge,interior:x.interior})));
 add("Leave-entire-ligand-out: metal mean cold-start baseline","DESCRIPTIVE",cl);
 const A=new Map(S.map(r=>[r.l+"|"+r.m,r.y])),B=new Map(W.map(r=>[r.l+"|"+r.m,r.y]));
 const common=Object.keys(z).filter(m=>["DGA_1","DGA_3"].every(l=>A.has(l+"|"+m))&&["TODGA","DMDODGA"].every(l=>B.has(l+"|"+m)));
 let a=common.map(m=>A.get("DGA_3|"+m)-A.get("DGA_1|"+m)),b=common.map(m=>B.get("DMDODGA|"+m)-B.get("TODGA|"+m));
 if(common.length!==7)throw Error("match changed");
 // Hold two metals out; calibrate on remaining five. Not a source-independent test.
 function xfer(x,y){let errs={mean:[],unit:[],ridgeSlope:[]},folds=0;for(let i=0;i<x.length;i++)for(let j=i+1;j<x.length;j++){let idx=x.map((_,k)=>k).filter(k=>k!==i&&k!==j),xx=idx.map(k=>x[k]),yy=idx.map(k=>y[k]),mx=mean(xx),my=mean(yy),den=xx.reduce((s,v)=>s+(v-mx)**2,0),slope=xx.reduce((s,v,k)=>s+(v-mx)*(yy[k]-my),0)/(den+.3);for(let k of [i,j]){errs.mean.push(my-y[k]);errs.unit.push(my+x[k]-mx-y[k]);errs.ridgeSlope.push(my+slope*(x[k]-mx)-y[k]);}folds++;}return {folds,models:Object.fromEntries(Object.entries(errs).map(([k,e])=>[k,stats(e)]))};}
 add("Two-metal held-out cross-medium transfer, both directions","DESCRIPTIVE",{common_metals:common,stam_to_mow:xfer(a,b),mow_to_stam:xfer(b,a)});
 const d=a.map((v,i)=>v-b[i]);const center=d.map(v=>v-mean(d));
 add("Medium-dependent contrast: residual after removing common offset","DESCRIPTIVE",{n:d.length,centered_RMS:Math.sqrt(mean(center.map(v=>v*v))),range:Math.max(...d)-Math.min(...d)});
 // Independent deterministic perturbation bound for rounded source values, not experimental uncertainty.
 let margins=[];for(let i=0;i<a.length;i++)for(let j=i+1;j<a.length;j++){let s=a[i]-a[j],w=b[i]-b[j];if(s*w<0)margins.push(Math.min(Math.abs(s),Math.abs(w))/4);}
 add("Flip robustness under bounded per-cell logD perturbation","CONDITIONAL",{flips:margins.length,bounds_lnD:[.001,.01,.05,.1,.2].map(e=>({epsilon:e,certified_sign_flips:margins.filter(m=>m>e).length})),note:"Four cells per contrast per source, independent adversarial bound; not measured noise"});
 add("Mechanistic term aliasing at fixed ligand level","PROVEN_CONDITIONAL",{reason:"With one scalar x per ligand-medium block and unconstrained intercept, n*ln(x) is absorbed into that intercept. With arbitrary metal-specific n it is absorbed into unconstrained interaction. No separate stoichiometric identification."});
 add("Independent DOI lockbox and matched loading-series gate","BLOCKED",{source_groups:2,already_used:true,eligible_loading_series:0,unseen_source_prediction:false,reason:"No matched concentration/load variation in these two panels; no independent new source."});
 add("Acceptance: denominators, missingness, no target leakage and evidence boundary","AUDITED",{outer_predictions:packs.reduce((s,p)=>s+p.rows.length,0),all_rank_models_same_outer_denominator:true,all_cold_metal_models_same_denominator:true,third_party_raw_data_redistributed:false,full_training_inventory:false});
 if(steps.length!==20)throw Error("task count "+steps.length);
 return {scope:"RETROSPECTIVE_EXISTING_DATA",units:"ln D",steps};
}
const paths=["outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv","PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv","outputs/u386/U386_CONDITION_LEDGER.csv"];
console.log(JSON.stringify(analyze(...paths.map(p=>csv(fs.readFileSync(p,'utf8')))),null,2));
