// U388-C20: read-only existing-data audit; no raw data redistributed.
import fs from 'node:fs';
function audit(inputs){
 // CSV parser, supports quoted comma, CRLF, BOM, quoted newline, escaped quote.
 function csv(s){let rows=[],r=[],v="",q=false;s=s.replace(/^\uFEFF/,"");for(let i=0;i<s.length;i++){let c=s[i];if(q){if(c==='"'){if(s[i+1]==='"'){v+='"';i++}else q=false}else v+=c;}else if(c==='"'){if(v!=="")throw Error("malformed CSV quote");q=true;}else if(c===","){r.push(v);v="";}else if(c==="\n"||c==="\r"){if(c==="\r"&&s[i+1]==="\n")i++;r.push(v);if(r.some(x=>x!==""))rows.push(r);r=[];v="";}else v+=c;}if(q)throw Error("unterminated quote");if(v||r.length){r.push(v);rows.push(r)}let h=rows.shift();if(new Set(h).size!==h.length)throw Error("duplicate header");return rows.map((r,i)=>{if(r.length!==h.length)throw Error("ragged CSV line "+(i+2));return Object.fromEntries(h.map((k,j)=>[k,r[j]]))});}
 const [ledger,wide,mow,prior]=inputs.map(csv);
 const out={}, steps=[];const add=(id,task,status,result)=>{steps.push({id,task,status,result});};
 const unique=x=>[...new Set(x)].sort();const group=(a,f)=>{let m=new Map();for(let x of a){let k=f(x);if(!m.has(k))m.set(k,[]);m.get(k).push(x)}return m};
 const num=x=>{if(x===undefined||x.trim()==="")return null;let n=Number(x);return Number.isFinite(n)?n:null};const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;const median=a=>{let s=a.slice().sort((x,y)=>x-y);return (s[Math.floor((s.length-1)/2)]+s[Math.floor(s.length/2)])/2};const rmse=a=>Math.sqrt(mean(a.map(x=>x*x)));
 const key=(l,m)=>l+"|"+m, valid=x=>x!==null&&Number.isFinite(x);
 if(csv('\uFEFFa,b\r\n"x,y","z""q"\r\n')[0].b!=='z"q')throw Error("parser selftest");
 add("01","Strict CSV parsing + parser self-test","PASS",{ledger:ledger.length,wide_rows:wide.length,mow:mow.length,prior:prior.length});
 const by=group(ledger,r=>r.source_id);add("02","Original DOI/source grouping (no external-validation claim)","AUDITED",[...by].map(([s,r])=>({source:s,n:r.length,doi:unique(r.map(x=>x.doi))})));
 const dup=[...group(ledger,r=>[r.doi,r.ligand_id,r.metal,r.acid_identity,r.acid_M,r.ligand_M,r.metal_loading,r.phase_ratio,r.diluent,r.modifier,r.temperature_C,r.contact_min].join("|"))].filter(([k,r])=>r.length>1).length;
 add("03","Duplicate condition-key screen","AUDITED",{duplicate_groups:dup,replicate_identity_unverified:true});
 const metals=wide.map(r=>r.element),ligs=Object.keys(wide[0]).filter(k=>k!=="element");
 if(new Set(metals).size!==metals.length)throw Error("duplicate metal");
 const S=new Map();let negative=0;for(let r of wide)for(let l of ligs){let v=num(r[l]);if(valid(v)){S.set(key(l,r.element),v*Math.LN10);if(v<0)negative++;}}
 add("04","Explicit log10-to-ln conversion and missingness","AUDITED",{metals:metals.length,ligands:ligs.length,observed:S.size,missing:metals.length*ligs.length-S.size,negative_log10:negative});
 const W=new Map(), bad=[];for(let r of mow){let v=num(r.D),k=key(r.normalized_ligand,r.metal);if(!valid(v)||v<=0){bad.push(k);continue;}if(W.has(k))throw Error("duplicate transcription key "+k);W.set(k,Math.log(v));}
 add("05","Positive linear D conversion and transcription uniqueness","AUDITED",{observed:W.size,invalid:bad.length,ligands:unique(mow.map(r=>r.normalized_ligand)).length,metals:unique(mow.map(r=>r.metal)).length});
 let deltaS=[],deltaW=[],missingS=[],missingW=[],cens=[];
 for(let r of ledger){let k=key(r.ligand_id,r.metal);if(r.censoring!=="NONE"){cens.push(r);continue;}if(r.source_id==="S1_stamberga2020"){let m=r.notes.match(/logD=([+-]?\d+(?:\.\d+)?)/);if(!m||!S.has(k)){missingS.push(k);continue;}deltaS.push(S.get(k)-Number(m[1])*Math.LN10);}else if(r.source_id==="S0_mowafy2014"){let m=r.notes.match(/\bD=([+-]?\d+(?:\.\d+)?)/);if(!m||!W.has(k)){missingW.push(k);continue;}deltaW.push(W.get(k)-Math.log(Number(m[1])));}}
 add("06","Ledger vs wide matrix numeric reconciliation","AUDITED",{matched:deltaS.length,max_abs_lnD:deltaS.length?Math.max(...deltaS.map(Math.abs)):null,unmatched:missingS,wide_unaccounted:S.size-deltaS.length});
 add("07","Ledger vs Mowafy transcription numeric reconciliation","AUDITED",{matched:deltaW.length,max_abs_lnD:deltaW.length?Math.max(...deltaW.map(Math.abs)):null,unmatched:missingW,transcription_unaccounted:W.size-deltaW.length});
 add("08","Censoring direction audit; do not impute","AUDITED",{n:cens.length,lower_bound_text:cens.filter(r=>/lower bound/i.test(r.notes)).length,labels:unique(cens.map(r=>r.censoring)),numeric_limits_available:cens.filter(r=>!/(UNKNOWN|not stated)/i.test(r.detection_limit)).length,any_numeric_matrix:cens.filter(r=>S.has(key(r.ligand_id,r.metal))).length});
 const fields=["ligand_M","metal_loading","phase_ratio","temperature_C","acid_loading","water_loading","uncertainty","equilibrium_min"];const unknown=x=>!x||/^UNKNOWN$/i.test(x.trim());
 add("09","Critical condition and uncertainty completeness","AUDITED",[...by].map(([s,r])=>({source:s,missing:Object.fromEntries(fields.map(f=>[f,r.filter(x=>unknown(x[f])).length]))})));
 add("10","Within-source condition variation screen","AUDITED",[...by].map(([s,r])=>({source:s,levels:Object.fromEntries(["ligand_M","metal_loading","phase_ratio","temperature_C","acid_identity","acid_M","diluent","modifier","contact_min"].map(f=>[f,unique(r.map(x=>x[f]))]))})));
 add("11","Rank-one loading Jacobian / tracer curve eligibility","BLOCKED",{reason:"Both audited sources have one nominal feed and LT level per medium; no isolated loading perturbations. Not a test of the theorem.",eligible:0});
 add("12","Acid vs diluent independent attribution gate","BLOCKED",{condition_blocks:[...by].map(([s,r])=>({source:s,acid:unique(r.map(x=>x.acid_identity)),diluent:unique(r.map(x=>x.diluent))})),reason:"Source, acid, diluent and modifier confounded."});
 const censoredNumericKeys=cens.filter(r=>r.source_id==="S1_stamberga2020"&&S.has(key(r.ligand_id,r.metal))).map(r=>key(r.ligand_id,r.metal));
 for(const k of censoredNumericKeys) S.delete(k);
 const aliases=[["DGA_1","TODGA"],["DGA_3","DMDODGA"]]; // only aliases documented in U387 reversal script
 const [a,b]=aliases, pairs=metals.filter(m=>S.has(key(a[0],m))&&S.has(key(b[0],m))&&W.has(key(a[1],m))&&W.has(key(b[1],m)));
 const cs=pairs.map(m=>S.get(key(a[0],m))-S.get(key(b[0],m))),cw=pairs.map(m=>W.get(key(a[1],m))-W.get(key(b[1],m)));
 add("13","Matched ligand identity intersection and common metal coverage","AUDITED",{aliases,common_metals:pairs,n:pairs.length});
 const results=[];for(let i=0;i<pairs.length;i++)for(let j=i+1;j<pairs.length;j++){let s=cs[j]-cs[i],w=cw[j]-cw[i];results.push({pair:[pairs[i],pairs[j]].join("-"),s,w,flip:s*w<0,change:s-w});}
 add("14","All matched double contrasts, shared exponent cancellation diagnostic","DESCRIPTIVE",{n:results.length,opposite_sign:results.filter(r=>r.flip).length,zero:results.filter(r=>r.s===0||r.w===0).length,median_abs_change:median(results.map(r=>Math.abs(r.change))),max_abs_change:Math.max(...results.map(r=>Math.abs(r.change)))});
 const old=prior.map(r=>{let [m,n]=r.metal_pair.split("-"),i=pairs.indexOf(m),j=pairs.indexOf(n);if(i<0||j<0)return {pair:r.metal_pair,missing:true};return {pair:r.metal_pair,s:cs[j]-cs[i],w:cw[j]-cw[i],old_s:num(r.omega_stamberga),old_w:num(r.omega_mowafy)};}); 
 add("15","Recompute five historical double contrasts with fixed orientation","AUDITED",old.map(r=>({...r,abs_error_s:r.missing?null:Math.abs(r.s-r.old_s),abs_error_w:r.missing?null:Math.abs(r.w-r.old_w)})));
 const sensitivity=[.5,1,2].map(phi=>{let lam=.007/(phi*.1);return {phi,lambda:lam,upper_n3_metal_bound_fraction_assuming_all_metals_extracted:3*lam,common_pool_same_n_double_contrast_correction:0}});
 add("16","Phase ratio sensitivity and exact common-exponent cancellation","CONDITIONAL",sensitivity);
 // Held-out prediction: every observed target is removed from all training means.
 function cv(M,ls,ms){let eA=[],eB=[],eC=[],n=0;for(let l of ls)for(let m of ms){let k=key(l,m);if(!M.has(k))continue;let train=new Map(M);let y=train.get(k);train.delete(k);let row=ms.filter(t=>train.has(key(l,t))).map(t=>train.get(key(l,t))),col=ls.filter(t=>train.has(key(t,m))).map(t=>train.get(key(t,m)));if(!row.length||!col.length)continue;
 let rect=[];for(let h of ls)if(h!==l&&train.has(key(h,m)))for(let t of ms)if(t!==m&&train.has(key(l,t))&&train.has(key(h,t)))rect.push(train.get(key(l,t))+train.get(key(h,m))-train.get(key(h,t)));if(!rect.length)continue;
 let add=mean(row)+mean(col)-mean([...train.values()]);eA.push(add-y);eB.push(median(rect)-y);eC.push(mean(row)-y);n++;}
 return {n,ligand_mean_RMSE:rmse(eC),naive_row_col_RMSE:rmse(eA),rectangle_median_RMSE:rmse(eB),rectangle_median_MAE:mean(eB.map(Math.abs))};}
 add("17","Within-source held-out-cell prediction: Stamberga","DESCRIPTIVE",cv(S,ligs,metals));
 add("18","Within-source held-out-cell prediction: Mowafy","DESCRIPTIVE",cv(W,unique(mow.map(r=>r.normalized_ligand)),unique(mow.map(r=>r.metal))));
 function transfer(x,y){let base=[],pred=[],linear=[];for(let i=0;i<x.length;i++){let xx=x.filter((_,j)=>j!==i),yy=y.filter((_,j)=>j!==i),mx=mean(xx),my=mean(yy),den=xx.reduce((s,v,j)=>s+(v-mx)**2,0),slope=xx.reduce((s,v,j)=>s+(v-mx)*(yy[j]-my),0)/den;base.push(my-y[i]);pred.push(x[i]+my-mx-y[i]);linear.push(my+slope*(x[i]-mx)-y[i]);}return {n:x.length,constant_RMSE:rmse(base),unit_slope_transfer_RMSE:rmse(pred),fitted_slope_transfer_RMSE:rmse(linear)};}
 add("19","Cross-medium conditional contrast transfer with held-out metals (not source-independent validation)","DESCRIPTIVE",{stam_to_mow:transfer(cs,cw),mow_to_stam:transfer(cw,cs)});
 add("20","Mechanistic parameter fit gate and external-validation eligibility","BLOCKED",{absolute_k_fit:false,acid_feedback_fit:false,independent_validation:false,reason:"No matched tracer/loading series or absolute acid/free-ligand values in audited panel; two historical sources already used by project."});
 add("21","Quarantine all numeric values conflicting with censoring ledger","CORRECTED",{excluded_keys:censoredNumericKeys,strict_numeric_stamberga:S.size,all_downstream_analyses_after_exclusion:true});
 // Strict unit parser; only the explicit supported tokens accepted; do not infer whether an unspecified feed is per-metal.
 function parseMetal(s){let m=s.trim().match(/^([0-9]+(?:\.[0-9]+)?)\s*(M|mM|uM|μM)(?:\s+each Ln)?$/);if(!m)throw Error("unsupported metal loading "+s);return {M:Number(m[1])*({M:1,mM:.001,uM:.000001,"μM":.000001}[m[2]]),kind:/each Ln$/.test(s.trim())?"PER_METAL":"UNSPECIFIED_TOTAL_OR_SINGLE"};}
 const unitcases=[["1 M",1],["5 mM",.005],["20 uM",.00002],["20 μM",.00002],["0.5 mM each Ln",.0005]];
 for(let [label,v] of unitcases)if(Math.abs(parseMetal(label).M-v)>1e-14)throw Error("unit check");
 add("22","Unit parser correction and five unit regression tests","PASS",{tests:unitcases.length,parsed:unique(ledger.map(r=>r.metal_loading)).map(x=>({input:x,...parseMetal(x)})),legacy_bug:"old parser lowercases M and multiplies by 1e-3 for M and μM; old registry not overwritten"});
 add("23","Historical omega sign/orientation reconciliation","CORRECTED",{definition:"Omega=lnD(M,L2)-lnD(M,L1)-lnD(N,L2)+lnD(N,L1)",eligible:old.filter(r=>!r.missing).length,within_rounding:old.filter(r=>!r.missing&&Math.abs(r.s-r.old_s)<1e-6&&Math.abs(r.w-r.old_w)<1e-6).length,excluded:old.filter(r=>r.missing).map(r=>r.pair),note:"legacy omega docstring verbal explanation of positive sign is reversed relative to formula; formula retained"});
 add("24","Robustness to deleting one metal from all-pairs reversal summary","DESCRIPTIVE",pairs.map(m=>{let r=results.filter(t=>!t.pair.split("-").includes(m));return {removed:m,n:r.length,flips:r.filter(t=>t.flip).length};}));
 if(steps.length!==24||steps.some((s,i)=>s.id!==String(i+1).padStart(2,"0")))throw Error("acceptance ledger");
 return {scope:"EXISTING_REPOSITORY_TRANSCRIPTIONS_ONLY",units:"ln D",steps};
}
const paths=["outputs/u386/U386_CONDITION_LEDGER.csv","outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv","PLAN_C/raw/tables/mowafy2014_table1_D_transcribed.csv","outputs/u387/tables/U387_C_REAL_PAIR_FEASIBILITY.csv"];
console.log(JSON.stringify(audit(paths.map(p=>fs.readFileSync(p,'utf8'))),null,2));
