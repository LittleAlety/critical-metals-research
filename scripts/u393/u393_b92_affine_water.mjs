import fs from 'node:fs';
import assert from 'node:assert/strict';
function analyze(data){
 const rows=data.water.rows.map(([metal,id,initial,m,w])=>({metal,id,m,w,lo:Math.max(0,(.98*w-.047)/(1.02*m))}));
 const caps=[0,1,2,3,4,5,6].map(h=>({h,violations:rows.filter(r=>r.lo>h).length,extra_background_M:Math.max(0,...rows.map(r=>.98*r.w-.047-h*1.02*r.m))}));
 // Exact feasibility for common affine water response W=b+hM, independent rectangular errors.
 function interval(rr,b){return [Math.max(0,...rr.map(r=>(.98*r.w-b)/(1.02*r.m))),Math.min(...rr.map(r=>(1.02*r.w-b)/(.98*r.m)))];}
 // Eliminate b: all lower bounds on b must be <= all upper bounds.
 function affine(rr){const lower=[{a:.046,s:0},...rr.map(r=>({a:.98*r.w,s:-1.02*r.m}))],upper=[{a:.047,s:0},...rr.map(r=>({a:1.02*r.w,s:-.98*r.m}))];let lo=0,hi=Infinity;for(const l of lower)for(const u of upper){const k=l.s-u.s,v=u.a-l.a;if(k>0)hi=Math.min(hi,v/k);else if(k<0)lo=Math.max(lo,v/k);else if(v<0)return {feasible:false};}return {lo,hi,feasible:lo<=hi};}
 return {n:rows.length,maximum:rows.reduce((a,b)=>a.lo>b.lo?a:b),caps,common_affine:affine(rows),by_metal:[...new Set(rows.map(r=>r.metal))].map(m=>({metal:m,...affine(rows.filter(r=>r.metal===m))})),rows};
}
const data=JSON.parse(fs.readFileSync(new URL('../../outputs/u393/U393_CONDITIONED_LOADING_DATA.json',import.meta.url),'utf8'));
const result=analyze(data);
assert.equal(result.n,29);
assert.equal(result.common_affine.feasible,false);
assert.ok(result.maximum.lo>4);
console.log(JSON.stringify(result,null,2));
