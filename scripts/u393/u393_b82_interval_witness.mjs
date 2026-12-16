// U393-B82: exact witness verification for interval-valued aqueous acid
import fs from 'node:fs';
import assert from 'node:assert/strict';
function analyze(rows,q,e,k=1){
 const a=rows.map((r,i)=>({i,L:r[1],cl:r[2]*(1-e),cu:r[2]*(1+e),lo:Math.max(0,r[3]*(1-k*r[4]/100)-q*r[1]),hi:r[3]*(1+k*r[4]/100)}));
 // For uncertain c, strict forced order if intervals disjoint or touch (touch forces <=); construction B_i from forced order. For reverse strict B gap, c must strictly increase. Need handle touching endpoints via positive slack. 
 let lam=0;for(const i of a)for(const j of a)if(i.cu<=j.cl){const d=Math.abs(i.L-j.L);if(d)lam=Math.max(lam,(i.lo-j.hi)/d);else if(i.lo>j.hi+1e-12)throw Error("infeasible same L");}
 const B=a.map(j=>Math.max(j.lo,...a.filter(i=>i.cu<=j.cl).map(i=>i.lo-lam*Math.abs(i.L-j.L))));
 // forced order is transitive, triangle inequality ensures B satisfies all forced edges.
 const edges=[];for(const i of a)for(const j of a)if(B[j.i]-B[i.i]>lam*Math.abs(i.L-j.L)+1e-10)edges.push([i.i,j.i]);
 const order=a.map(x=>x.i).sort((i,j)=>B[i]-B[j]);const c=a.map(x=>x.cl);
 // strict order can use arbitrarily small slack if all paths have positive room. Compute maximum uniform slack by path length.
 const dp=a.map(x=>Array(a.length).fill(-Infinity));for(const i of order){dp[i][0]=a[i].cl;for(const [u,v] of edges)if(v===i)for(let n=1;n<a.length;n++)dp[i][n]=Math.max(dp[i][n],dp[u][n-1]);}
 let slack=Infinity;for(const i of a)for(let n=1;n<a.length;n++)if(Number.isFinite(dp[i.i][n]))slack=Math.min(slack,(i.cu-dp[i.i][n])/n);
 const step=Math.min(1e-6,slack/2);for(const i of order)for(const [u,v] of edges)if(v===i)c[v]=Math.max(c[v],c[u]+step);
 const valid=a.every(i=>B[i.i]>=i.lo-1e-9&&B[i.i]<=i.hi+1e-9&&c[i.i]>=i.cl-1e-9&&c[i.i]<=i.cu+1e-9)&&a.every(i=>a.every(j=>c[i.i]>c[j.i]||B[i.i]-B[j.i]<=lam*Math.abs(i.L-j.L)+1e-9));
 return {q,e,k,lambda_relaxation:lam,strict_edges:edges.length,slack_M:Number.isFinite(slack)?slack:null,valid,witness:a.map(i=>({row:i.i+1,c:c[i.i],B:B[i.i]}))};
}
const rows=JSON.parse(fs.readFileSync(new URL('../../outputs/u393/U393_CONDITIONED_LOADING_DATA.json',import.meta.url))).acid.rows;
const results=[0,.01,.03,.04,.05,.1].flatMap(e=>[1,1.25,1.5,2].map(q=>analyze(rows,q,e)));
assert.equal(results.length,24);assert.ok(results.every(r=>r.valid));
fs.writeFileSync(new URL('../../outputs/u393/U393_B82_INTERVAL_WITNESS.json',import.meta.url),JSON.stringify({results},null,2)+'\n');
