import fs from 'node:fs';
function analyze(rows,k=1){
 const a=rows.map((r,i)=>({id:i+1,c:r[2],l:r[1],lo:Math.max(0,r[3]*(1-k*r[4]/100)),hi:r[3]*(1+k*r[4]/100)}));
 let qmin=0,witness=null;
 for(const x of a)for(const y of a)if(x.c<=y.c){const q=(x.lo-y.hi)/x.l;if(q>qmin){qmin=q;witness=[x.id,y.id];}}
 const models=[1,2,3,4].map(q=>{const sorted=[...a].sort((x,y)=>x.c-y.c);let b=0;const fit=[];for(const x of sorted){b=Math.max(b,x.lo-q*x.l);fit.push({row:x.id,background:b,upper:x.hi});}return {q,feasible:fit.every(x=>x.background<=x.upper+1e-12),max_gap:Math.max(0,...fit.map(x=>x.background-x.upper))};});
 return {k,qmin,witness,models};
}
const rows=JSON.parse(fs.readFileSync(new URL('../../outputs/u393/U393_CONDITIONED_LOADING_DATA.json',import.meta.url))).acid.rows;
const results=[0,1,2,3,5].map(k=>analyze(rows,k));
if(results[1].models[0].feasible||!results[1].models[1].feasible||results[1].qmin<=1)throw Error('regression');
console.log(JSON.stringify(results,null,2));
