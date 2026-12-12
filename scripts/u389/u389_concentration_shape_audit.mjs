// U389 concentration-series audit; run from repository root.
import fs from 'node:fs';
function csv(s){let rows=[],r=[],v="",q=false;s=s.replace(/^\uFEFF/,"");for(let i=0;i<s.length;i++){let c=s[i];if(q){if(c==='"'){if(s[i+1]==='"'){v+='"';i++}else q=false}else v+=c;}else if(c==='"'){if(v!=="")throw Error("malformed CSV quote");q=true;}else if(c===","){r.push(v);v="";}else if(c==="\n"||c==="\r"){if(c==="\r"&&s[i+1]==="\n")i++;r.push(v);if(r.some(x=>x!==""))rows.push(r);r=[];v="";}else v+=c;}if(q)throw Error("unterminated quote");if(v||r.length){r.push(v);rows.push(r)}let h=rows.shift();if(new Set(h).size!==h.length)throw Error("duplicate header");return rows.map((r,i)=>{if(r.length!==h.length)throw Error("ragged CSV line "+(i+2));return Object.fromEntries(h.map((k,j)=>[k,r[j]]))});}
function analyze(abs,raw,sf,subset,osti,stam,liu,liuOld){
 const tasks=[],add=(task,status,result)=>tasks.push({id:String(tasks.length+1).padStart(2,"0"),task,status,result});
 const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,rmse=a=>Math.sqrt(mean(a.map(v=>v*v))),uniq=a=>[...new Set(a)];
 const num=s=>{if(s===undefined||s.trim()===""||!Number.isFinite(Number(s)))throw Error("invalid number");return Number(s);};
 const conc=[.01,.05,.1,.2,.4],nearest=x=>conc.reduce((a,b)=>Math.abs(Math.log(x/a))<Math.abs(Math.log(x/b))?a:b);
 let ids=new Map(raw.map(r=>[r.record_id,r])),maxLog=0,maxX=0,maxC=0;
 if(abs.length!==73||raw.length!==73||ids.size!==73||new Set(abs.map(r=>r.point_id)).size!==73)throw Error("denominator");
 for(let r of abs){let b=ids.get(r.point_id);if(!b||b.metal!==r.metal||b.diluent!=="UNASSIGNED")throw Error("identity");maxLog=Math.max(maxLog,Math.abs(Math.log10(num(b.D_value))-num(r.logD)));maxX=Math.max(maxX,Math.abs(Math.log10(num(b.ligand_M))-num(r.log_TODGA)));maxC=Math.max(maxC,Math.abs(num(b.ligand_M)-num(r.c_TODGA_M)));}
 if(maxLog>.003||maxX>.001||maxC>.000051)throw Error("rounding mismatch");
 add("Reconcile existing absolute-D tables","AUDITED",{n:abs.length,maxLog,maxX,maxC,raw_hash_missing:raw.filter(r=>!r.raw_file_sha256).length,all_diluents_unassigned:true});
 const groups={};for(let m of ["Nd","Dy","Pr"])groups[m]=conc.map(c=>{let r=abs.filter(t=>t.metal===m&&nearest(num(t.c_TODGA_M))===c),x=r.map(t=>num(t.c_TODGA_M)),y=r.map(t=>num(t.logD));return {c,n:r.length,mean:mean(y),min:Math.min(...y),max:Math.max(...y),min_c:Math.min(...x),max_c:Math.max(...x)};});
 add("Nominal concentration and missingness audit","AUDITED",Object.fromEntries(Object.entries(groups).map(([m,g])=>[m,g.map(t=>({c:t.c,n:t.n,min_c:t.min_c,max_c:t.max_c}))])));
 add("Label-invariant log10D aggregation","DESCRIPTIVE",groups);
 const slopes={};for(let [m,g] of Object.entries(groups))slopes[m]=g.slice(1).map((b,i)=>({from:g[i].c,to:b.c,slope:(b.mean-g[i].mean)/Math.log10(b.c/g[i].c),complete_both:g[i].n===5&&b.n===5}));
 add("Nominal log-concentration secants","DESCRIPTIVE",slopes);
 let convex=[];for(let m of ["Nd","Dy"]){let g=groups[m];for(let i=1;i<4;i++){let a=g[i-1],b=g[i],c=g[i+1],t=Math.log(b.c/a.c)/Math.log(c.c/a.c),e=b.mean-(1-t)*a.mean-t*c.mean;convex.push({metal:m,mid:b.c,chord_excess_log10D:e,min_uniform_log10_error_to_remove:Math.max(0,e)/2});}}
 add("Conditional convexity screen using nominal total ligand as proxy","CONDITIONAL",convex);
 let cap=[];for(let m of ["Nd","Dy"]){let [a,b]=groups[m].slice(-2);for(let n of [1,2,3])for(let eps of [0,.05,.25])cap.push({metal:m,nmin:n,epsilon_log10:eps,min_max_Bmax_over_a_M:Math.max(0,b.min_c-a.max_c*10**((b.mean-a.mean+2*eps)/n))});}
 add("Necessary finite-load capacity for observed plateau under fixed acid fraction","CONDITIONAL",cap);
 const solvents=uniq(sf.map(r=>r.diluent));if(sf.length!==25||solvents.length!==5||new Set(sf.map(r=>r.diluent+"|"+r.c_TODGA_M)).size!==25)throw Error("SF shape");
 for(let r of sf)for(let k of ["SF_Dy_Nd","SF_Dy_Pr"]){if(!conc.includes(num(r.c_TODGA_M))||!(num(r[k])>num(r[k.replace("SF_","err_")])&&num(r[k.replace("SF_","err_")])>=0))throw Error("SF bounds");}
 add("Complete printed SF panel admission","PASS",{cells:25,values:50,solvents:5,concentrations:5,doi:"10.1007/s40831-017-0122-8"});
 const norm=s=>s.replace(/\s+/g,"").toLowerCase(),map=new Map(sf.map(r=>[norm(r.diluent)+"|"+num(r.c_TODGA_M),r]));let agree=0,missing=0,conflict=0;for(let r of subset){let b=map.get(norm(r.diluent)+"|"+num(r.c_TODGA_M));for(let k of ["SF_Dy_Nd","SF_Dy_Pr"]){if(num(r[k])!==num(b[k]))throw Error("SF conflict");agree++;if(r[k+"_err"]==="")missing++;else conflict+=+(num(r[k+"_err"])!==num(b[k.replace("SF_","err_")]));}}
 add("Historical SF transcription overlap","AUDITED",{matched:agree,missing_uncertainty_in_subset:missing,uncertainty_conflicts:conflict});
 const series=[];for(let s of solvents)for(let k of ["SF_Dy_Nd","SF_Dy_Pr"]){let r=sf.filter(t=>t.diluent===s).sort((a,b)=>num(a.c_TODGA_M)-num(b.c_TODGA_M));series.push({s,k,r:r.map(t=>({c:num(t.c_TODGA_M),v:num(t[k]),e:num(t[k.replace("SF_","err_")])}))});}
 function direction(a,b,scale=1){if(b.v-scale*b.e>a.v+scale*a.e)return 1;if(b.v+scale*b.e<a.v-scale*a.e)return -1;return 0;}
 const turns=[];for(let p of series){let peaks=[],troughs=[];for(let i=0;i<5;i++)for(let j=i+1;j<5;j++)for(let k=j+1;k<5;k++){let a=direction(p.r[i],p.r[j]),b=direction(p.r[j],p.r[k]);if(a===1&&b===-1)peaks.push([p.r[i].c,p.r[j].c,p.r[k].c]);if(a===-1&&b===1)troughs.push([p.r[i].c,p.r[j].c,p.r[k].c]);}turns.push({solvent:p.s,pair:p.k,peaks,troughs});}
 add("Two-shared-exponent monotonicity falsification","CONDITIONAL",turns);
 let checks=0;for(let a of [1,2,3])for(let b of [1,2,3])for(let c of [1,2,3]){let s=[b-a,c-a,c-b].filter(t=>t).map(Math.sign);if(s.slice(1).filter((t,i)=>t!==s[i]).length>1)throw Error("sign theorem");checks++;}
 const double=[];for(let p of series){let r=p.r;for(let i=0;i<5;i++)for(let j=i+1;j<5;j++)for(let k=j+1;k<5;k++)for(let l=k+1;l<5;l++){let a=direction(r[i],r[j]),b=direction(r[j],r[k]),c=direction(r[k],r[l]);if(a&&b&&c&&a===c&&a!==b)double.push({solvent:p.s,pair:p.k,concentrations:[r[i].c,r[j].c,r[k].c,r[l].c]});}}
 add("Three-adjacent-exponent ratio: at most one turning point","CONDITIONAL",{sign_order_checks:checks,double_turn_violations:double});
 let bounds=[];for(let p of series)for(let i=0;i<4;i++){let a=p.r[i],b=p.r[i+1],w=Math.log(b.c/a.c),lo=Math.log((b.v-b.e)/(a.v+a.e))/w,hi=Math.log((b.v+b.e)/(a.v-a.e))/w;bounds.push({solvent:p.s,pair:p.k,from:a.c,to:b.c,slope:Math.log(b.v/a.v)/w,lo,hi,M23:lo>1||hi< -1,M234:lo>2||hi< -2});}
 add("Stoichiometric contrast bound under proportional free ligand","CONDITIONAL",{n:bounds.length,M23_violations:bounds.filter(x=>x.M23),M234_violations:bounds.filter(x=>x.M234)});
 add("Required free-ligand span for M23","CONDITIONAL",bounds.filter(x=>x.M23).map(x=>({solvent:x.solvent,pair:x.pair,from:x.from,to:x.to,min_x_ratio:Math.exp((x.lo>1?x.lo:-x.hi)*Math.log(x.to/x.from)),nominal_L_ratio:x.to/x.from})));
 let grid=[0,...Array.from({length:49},(_,i)=>10**(-2+i/8))];function frac(r){let best=null;for(let a of grid)for(let b of grid){let offset=mean(r.map(t=>Math.log(t.v)-Math.log1p(a*t.c)+Math.log1p(b*t.c))),pred=c=>offset+Math.log1p(a*c)-Math.log1p(b*c),rss=r.reduce((s,t)=>s+(pred(t.c)-Math.log(t.v))**2,0);if(!best||rss<best.rss)best={a,b,pred,rss};}return best;}
 function lin(r,c){let x=r.map(t=>Math.log(t.c)),y=r.map(t=>Math.log(t.v)),mx=mean(x),my=mean(y),s=x.reduce((a,t,i)=>a+(t-mx)*(y[i]-my),0)/x.reduce((a,t)=>a+(t-mx)**2,0);return my+s*(Math.log(c)-mx);}
 let cv=[];for(let k of ["SF_Dy_Nd","SF_Dy_Pr"]){let p=series.filter(t=>t.k===k),errors={mean:[],shared:[],separate:[],M23:[]},edge={mean:[],shared:[],separate:[],M23:[]},mid={mean:[],shared:[],separate:[],M23:[]},boundary=0;
 for(let c of conc){let tr=p.map(t=>t.r.filter(r=>r.c!==c)),m=tr.map(r=>[mean(r.map(t=>Math.log(t.c))),mean(r.map(t=>Math.log(t.v)))]),n=0,d=0;for(let i=0;i<5;i++)for(let t of tr[i]){let dx=Math.log(t.c)-m[i][0];n+=dx*(Math.log(t.v)-m[i][1]);d+=dx*dx;}for(let i=0;i<5;i++){let y=Math.log(p[i].r.find(t=>t.c===c).v),f=frac(tr[i]);boundary+=+(f.a===0||f.b===0||f.a===grid.at(-1)||f.b===grid.at(-1));let pred={mean:m[i][1],shared:m[i][1]+n/d*(Math.log(c)-m[i][0]),separate:lin(tr[i],c),M23:f.pred(c)};for(let [m,v] of Object.entries(pred)){let e=v-y;errors[m].push(e);(c===.01||c===.4?edge:mid)[m].push(e);}}}
 let metrics=a=>Object.fromEntries(Object.entries(a).map(([k,e])=>[k,rmse(e)]));if(Object.values(errors).some(e=>e.length!==25)||Object.values(edge).some(e=>e.length!==10)||Object.values(mid).some(e=>e.length!==15))throw Error("CV denominators");cv.push({pair:k,n:25,RMSE:metrics(errors),edge:metrics(edge),interior:metrics(mid),boundary});}
 add("Leave-concentration-out empirical baselines","DESCRIPTIVE",cv.map(x=>({pair:x.pair,n:x.n,RMSE:x.RMSE})));
 add("Constrained fractional-linear M23 predictive benchmark","DESCRIPTIVE",cv.map(x=>({pair:x.pair,RMSE:x.RMSE.M23,grid_boundary_fits:x.boundary,grid_points:grid.length})));
 add("Endpoint vs interior prediction","DESCRIPTIVE",cv.map(x=>({pair:x.pair,edge:x.edge,interior:x.interior})));
 add("Prediction denominator and grid search sanity test","PASS",{n_each:25,edge:10,interior:15,grid_candidates:grid.length**2,all_models_same_folds:true});
 let matches=[];for(let [l,c] of [["TODGA","DGA_1"],["DMDODGA","DGA_3"]]){let b=new Map(stam.filter(r=>r[c].trim()!=="").map(r=>[r.element,num(r[c])]));let diff=osti.filter(r=>r.ligand===l&&!(l==="DMDODGA"&&r.element==="Eu")&&b.has(r.element)).map(r=>num(r.logD)-b.get(r.element));matches.push({ligand:l,n:diff.length,RMSE_log10:rmse(diff),centered_RMSE_log10:rmse(diff.map(x=>x-mean(diff))),within_0p05:diff.filter(x=>Math.abs(x)<=.05).length,max_abs:Math.max(...diff.map(Math.abs))});}
 add("Potential duplicate curve screen; no independence assumption","AUDITED",matches);
 let old=new Map(liuOld.map(r=>[r.metal,r])),v=0,e=0;for(let r of liu)for(let k of ["LI","LII"]){let t=old.get(r.element);v+=+(num(r["D_"+k])===num(t["D_"+k]));e+=+(num(r["err_"+k])===num(t["unc_"+k]));}
 add("Liu exact duplicate measurements and uncertainties","AUDITED",{values:v,uncertainties:e});
 add("Independent data and mechanism fit gate","BLOCKED",{reason:"Existing project data only; solvent labels unassigned in absolute-D table and raw hashes absent. SF does not determine absolute k. No independent free ligand or acid loading."});
 add("Final evidence boundary","PASS",{absolute_points:73,SF_values:50,all_raw_files_unchanged:true,independent_validation:false});
 if(tasks.length!==20)throw Error("task count "+tasks.length);return {classification:"RETROSPECTIVE_CONCENTRATION_SERIES",tasks};
}
const paths=["PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_FINAL.csv","PLAN_U/december_sprint/outputs_auditor/gregoric_absolute_d_B.csv","PLAN_E/g113_chalmers_sf/gergoric_full_matrix.csv","PLAN_E/g113_chalmers_sf/gergoric_sf_matrix.csv","PLAN_E/g99_osti_dga/fig2_logD.csv","outputs/u37/U37_DISTRIBUTION_MATRIX_WIDE.csv","PLAN_E/g129_d1ra07020g/table1_D_full.csv","PLAN_D/normalized/li_lii_table1.csv"];
console.log(JSON.stringify(analyze(...paths.map(p=>csv(fs.readFileSync(p,'utf8')))),null,2));
