export function audit(csv){
const radii={La:[1.032,1.216],Pr:[.990,1.179],Sm:[.958,1.132],Gd:[.938,1.107],Dy:[.912,1.083],Tm:[.880,1.052]};
const Z={La:57,Pr:59,Sm:62,Gd:64,Dy:66,Tm:69};
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>{const [id,e,w,x,n]=l.split(',');return {id,e,w:+w,x:+x,n:+n}}).filter(r=>r.x>0);
if(rows.length!==29||new Set(rows.map(r=>r.id)).size!==29)throw Error('unexpected input');
const descriptors={Z:e=>Z[e],r6:e=>1/radii[e][0],r9:e=>1/radii[e][1],density6:e=>1/radii[e][0]**3,density9:e=>1/radii[e][1]**3};
const out=[];
for(const base of [.046,.047])for(const predictor of ['metal','nitrate'])for(const [name,f] of Object.entries(descriptors))for(const mode of ['element','double']){
const block=r=>r.x<=.01?0:r.x<=.025?1:2;
const groups=[...new Set(rows.map(r=>mode==='element'?r.e:r.e+':'+block(r)))];
const pred=[];
for(const g of groups){
const [e,b]=g.split(':');const train=rows.filter(r=>r.e!==e&&(mode==='element'||block(r)!==+b));const test=rows.filter(r=>r.e===e&&(mode==='element'||block(r)===+b));
const p=r=>predictor==='metal'?r.x:r.n/3;
const center=train.reduce((s,r)=>s+f(r.e),0)/train.length;
let a=0,c=0,d=0,u=0,v=0;
for(const r of train){const h=p(r),j=h*(f(r.e)-center),y=r.w-base;a+=h*h;c+=h*j;d+=j*j;u+=h*y;v+=j*y}
const det=a*d-c*c;if(!(det>0))throw Error('rank deficient');
const beta=(d*u-c*v)/det,alpha=(a*v-c*u)/det;
for(const r of test){const y=base+p(r)*(beta+alpha*(f(r.e)-center));pred.push({id:r.id,e:r.e,error:Math.abs(y-r.w),prediction:y,train_n:train.length})}
}
if(pred.length!==29||new Set(pred.map(r=>r.id)).size!==29)throw Error('coverage');
out.push({base,predictor,descriptor:name,mode,mae:pred.reduce((s,r)=>s+r.error,0)/29,macro_mae:Object.keys(Z).reduce((s,e)=>{const p=pred.filter(r=>r.e===e);return s+p.reduce((t,r)=>t+r.error,0)/p.length},0)/6,pred});
}
const nitrate=rows.map(r=>({id:r.id,ratio:r.n/r.x,delta:r.n-3*r.x}));
return {n:rows.length,radii,descriptor_note:'Shannon effective ionic radii (angstrom), CN6/CN9, reference values manually supplied; original table not independently checked. inverse cube is proxy, not measured charge density.',nitrate_max_abs_delta:Math.max(...nitrate.map(r=>Math.abs(r.delta))),nitrate,out};
}
