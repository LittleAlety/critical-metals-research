import fs from 'node:fs';
function analyze(rows,k,e,q=1){const a=rows.map((r,i)=>({id:i+1,l:r[1],cl:r[2]*(1-e),ch:r[2]*(1+e),lo:Math.max(0,r[3]*(1-k*r[4]/100)),hi:r[3]*(1+k*r[4]/100)}));let bound=0,w=null,g=0,gw=null,n=0;for(const x of a)for(const y of a)if(x.ch<=y.cl){n++;const v=(x.lo-y.hi)/x.l;if(v>bound){bound=v;w=[x.id,y.id]}const gap=x.lo-q*x.l-y.hi;if(gap>0&&x.l!==y.l){const z=gap/Math.abs(x.l-y.l);if(z>g){g=z;gw=[x.id,y.id]}}}return {k,e,qmin:bound,witness:w,forced_pairs:n,min_required_L_lipschitz_lower_bound:g,coupling_witness:gw};}
const rows=JSON.parse(fs.readFileSync(new URL('../../outputs/u393/U393_CONDITIONED_LOADING_DATA.json',import.meta.url))).acid.rows;
const results=[0,.0025,.005,.01,.02,.03,.04,.05].map(e=>analyze(rows,1,e));
let threshold=0;for(const x of rows)for(const y of rows)if(x[2]<=y[2]&&x[3]*(1-x[4]/100)-y[3]*(1+y[4]/100)>x[1])threshold=Math.max(threshold,(y[2]-x[2])/(y[2]+x[2]));
if(results[0].qmin<=1||results.some((x,i)=>i&&x.qmin>results[i-1].qmin+1e-12))throw Error('regression');
console.log(JSON.stringify({results,threshold},null,2));
