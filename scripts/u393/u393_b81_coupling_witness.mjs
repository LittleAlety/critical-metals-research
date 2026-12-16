// U393-B8.1: exact fixed-order and relaxed uncertain-order finite feasibility.
import fs from 'node:fs';
import assert from 'node:assert/strict';
const a=JSON.parse(fs.readFileSync(new URL('../../outputs/u393/U393_CONDITIONED_LOADING_DATA.json',import.meta.url))).acid.rows;
function solve(e,q){const n=a.length,lo=a.map(r=>Math.max(0,r[3]*(1-r[4]/100)-q*r[1])),hi=a.map(r=>r[3]*(1+r[4]/100));const edges=[];let lam=0;for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(a[i][2]*(1+e)<=a[j][2]*(1-e)){const dx=Math.abs(a[i][1]-a[j][1]);if(lo[i]>hi[j]&&dx===0)return {e,q,status:"INFEASIBLE"};if(dx)lam=Math.max(lam,(lo[i]-hi[j])/dx);edges.push([i,j,dx]);} // fixed order only; uncertain order relaxed, shortest paths may tighten
const b=lo.slice();for(let k=0;k<n;k++)for(const [i,j,dx] of edges)b[j]=Math.max(b[j],b[i]-lam*dx);
return {e,q,lambda:lam,witness:b,max_upper_violation:Math.max(...b.map((v,i)=>v-hi[i])),max_edge_violation:Math.max(0,...edges.map(([i,j,dx])=>b[i]-b[j]-lam*dx)),edges:edges.length};}
const results=[0,.01,.03,.04,.05].flatMap(e=>[1,1.25,1.5,2].map(q=>solve(e,q)));
for(const r of results){assert.ok(r.max_upper_violation<1e-10);assert.ok(r.max_edge_violation<1e-10);}
assert.ok(Math.abs(results[0].lambda-.4851)<1e-8);
assert.equal(results[3].lambda,0);
fs.writeFileSync(new URL('../../outputs/u393/U393_B81_COUPLING_WITNESS.json',import.meta.url),JSON.stringify({results},null,2)+'\n');
