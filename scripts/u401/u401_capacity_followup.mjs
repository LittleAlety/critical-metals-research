import fs from "node:fs";
function follow(raw){
const W=JSON.parse(raw[0]).rows,J=JSON.parse(raw[2]),sum=a=>a.reduce((s,v)=>s+v,0),dot=(a,b)=>sum(a.map((v,i)=>v*b[i])),Z={La:57,Pr:59,Sm:62,Gd:64,Dy:66,Tm:69};
const robust=W.filter(r=>.98*r.W-.0005>.047*(1-3*r.Mhi/.25)+3*r.Mhi).map(r=>r.id);
const fit=rs=>{const x=rs.map(r=>r.M),y=rs.map(r=>r.M*Math.min((Z[r.el]-57)/7,1)),t=rs.map(r=>r.W-.046*(1-3*r.M/.25)),xx=dot(x,x),yy=dot(y,y),xy=dot(x,y),xt=dot(x,t),yt=dot(y,t),d=xx*yy-xy*xy;return [(yy*xt-xy*yt)/d,(xx*yt-xy*xt)/d];};
const errors=Object.keys(Z).flatMap(e=>{const b=fit(W.filter(r=>r.el!==e));return W.filter(r=>r.el===e).map(r=>r.W-.046*(1-3*r.M/.25)-r.M*(b[0]+b[1]*Math.min((Z[r.el]-57)/7,1)));});
const [h,...l]=raw[1].trim().split(/\r?\n/),A=l.map(s=>Object.fromEntries(s.split(",").map((v,i)=>[h.split(",")[i],v]))).filter(r=>r.used_in_fitting==="true").map(r=>{const H=+r.hno3_aq_equilibrium_M,g=.108/(.5962+H)**2+.6100+.1131*H-.002716*H*H;return {H,q:(H*g)**2,A:+r.hno3_org_equilibrium_M,T:+r.todga_M,err:+r.estimated_error_pct/100};});
const need=Math.max(...A.map(r=>Math.max(0,r.A-2*r.T)/r.q)),needErr=Math.max(...A.map(r=>Math.max(0,r.A*(1-r.err)-2*r.T)/r.q)),P=Math.exp(J.acid.models.find(m=>m.name==="bound_1_2_plus_free_q").params.at(-1));
return {water:{three_site_violations_even_with_illustrative_bounds:robust.length,ids:robust,source_informed_fixed_Gd_plateau_loeo:Math.sqrt(sum(errors.map(x=>x*x))/errors.length),scope:"fixed Gd breakpoint informed by original source, not selected blind; same W data; assumed baseline [0.045,0.047], M and W sensitivity not confidence interval"},acid:{minimum_Pq_coefficient_required_if_max_two_bound_exact:need,minimum_after_reported_error_subtraction:needErr,fit_P: P,rows_exceeding_max_two_plus_fitted_free:A.filter(r=>r.A>2*r.T+P*r.q).length,scope:"necessary capacity bound only, conditional on q model; no direct blank measurement"}};
}
const paths=["outputs/u396/U396_LOOP01_10.json","data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv","outputs/u401/U401_TWO_THEORIES.json"];
console.log(JSON.stringify(follow(paths.map(p=>fs.readFileSync(p,"utf8"))),null,2));
