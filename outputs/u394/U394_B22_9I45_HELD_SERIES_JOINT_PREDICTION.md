# U394 B22.9I.4–I.5: held-series two-phase prediction and closure decomposition

Input blob: ccfaa69c3a8c23dc787334b3d1960ad4b743d916

58 author-selected observations. Each fold fits only the other two series. Compare nominal phi=1 against training-only effective phi. T2-R parameters fitted by deterministic coordinate search (three starts), unweighted joint squared concentration loss. Effective phi is not a measured volume ratio. No held-out equilibrium concentrations enter prediction; initial acid and nominal ligand are inputs. Affine projection gives exact Pythagorean decomposition even if projection is outside the nonnegative region; clipped projection is counted separately. No claim of global optimization or independent DOI validation.

Results (sums in M², absolute-error sums in M):

```json
[
  {
    "g": 1,
    "n": 19,
    "phi": 1,
    "params": [
      -2.34619140625,
      -15.31982421875,
      6.16552734375
    ],
    "step": 0.00048828125,
    "floor": 0.11059800000000022,
    "total": 0.15100167190908928,
    "excess": 0.04040367190909007,
    "ax": 1.0303248039579471,
    "ay": 0.8311040745498872,
    "clipped": 0,
    "maxClosure": 1.7763568394002505e-15
  },
  {
    "g": 1,
    "n": 19,
    "phi": 0.6590336968555774,
    "params": [
      -1.984375,
      -10.57861328125,
      4.17578125
    ],
    "step": 0.00048828125,
    "floor": 0.032579522875953684,
    "total": 0.06893707177726774,
    "excess": 0.03635754890131375,
    "ax": 0.7586601002674427,
    "ay": 0.3359898370762083,
    "clipped": 0,
    "maxClosure": 8.881784197001252e-16
  },
  {
    "g": 2,
    "n": 12,
    "phi": 1,
    "params": [
      -2.3671875,
      -17.02734375,
      6.953125
    ],
    "step": 0.00390625,
    "floor": 0.12789174500000014,
    "total": 0.16828232354035005,
    "excess": 0.040390578540351676,
    "ax": 0.7018263655954279,
    "ay": 0.7768006417550966,
    "clipped": 0,
    "maxClosure": 1.7763568394002505e-15
  },
  {
    "g": 2,
    "n": 12,
    "phi": 0.6578486771261912,
    "params": [
      -1.982421875,
      -11.482421875,
      4.564453125
    ],
    "step": 0.0009765625,
    "floor": 0.014633063108198932,
    "total": 0.07060583691189627,
    "excess": 0.055972773803697584,
    "ax": 0.5492394872789462,
    "ay": 0.44498297849895063,
    "clipped": 0,
    "maxClosure": 3.552713678800501e-15
  },
  {
    "g": 4,
    "n": 27,
    "phi": 1,
    "params": [
      -2.164031982421875,
      -15.0892333984375,
      6.009979248046875
    ],
    "step": 0.000030517578125,
    "floor": 0.14193549999999988,
    "total": 0.1766442265047529,
    "excess": 0.03470872650475344,
    "ax": 1.8047639993933546,
    "ay": 0.5976580088944593,
    "clipped": 2,
    "maxClosure": 8.881784197001252e-16
  },
  {
    "g": 4,
    "n": 27,
    "phi": 0.671453286327554,
    "params": [
      -1.818359375,
      -10.779296875,
      4.236328125
    ],
    "step": 0.0009765625,
    "floor": 0.017519317735157632,
    "total": 0.048320219978027025,
    "excess": 0.03080090224286953,
    "ax": 0.9213955173529249,
    "ay": 0.34427521231196073,
    "clipped": 1,
    "maxClosure": 8.881784197001252e-16
  }
]
```

Reproduction (JavaScript; call audit with input CSV text):

```js
function audit(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(s=>s.split(",")).filter(a=>a[7]==="true").map(a=>({g:+a[0],L:+a[1],t:+a[2],x:+a[3],y:+a[4]}));
const sum=(a,f)=>a.reduce((s,r)=>s+f(r),0);
const out=[];
for(const g of [1,2,4]){
const tr=rows.filter(r=>r.g!==g),te=rows.filter(r=>r.g===g);
const phi=sum(tr,r=>r.y*(r.t-r.x))/sum(tr,r=>r.y*r.y);
for(const v of [1,phi]){
const residual=r=>r.x+v*r.y-r.t;
const project=r=>{const y=Math.max(0,Math.min(r.t/v,r.y-v*residual(r)/(1+v*v)));return {x:r.t-v*y,y}};
const f=(x,L,p)=>{const z=Math.exp(p[0])*x*x;return Math.exp(p[1])*x**p[2]+2*L*z/(1+z)};
const predict=(r,p)=>{let a=0,b=r.t;for(let i=0;i<60;i++){const m=(a+b)/2;if(m+v*f(m,r.L,p)>r.t)b=m;else a=m;}const x=(a+b)/2;return {x,y:f(x,r.L,p)}};
const loss=p=>sum(tr,r=>{const z=predict(r,p);return (z.x-r.x)**2+(z.y-r.y)**2});
let best=null;
for(const start of [[-2,-10,4],[-4,-5,2],[0,-15,6]]){
let p=start.slice(),s=loss(p),step=1;
for(let i=0;i<500&&step>1e-6;i++){let improved=false;for(let j=0;j<3;j++)for(const d of [-1,1]){const q=p.slice();q[j]+=d*step;if(q[2]<0.1||q[2]>10||q[0]<-30||q[0]>10||q[1]<-40||q[1]>5)continue;const l=loss(q);if(l<s){p=q;s=l;improved=true;}}if(!improved)step*=0.5;}
if(!best||s<best.s)best={p,s,step};
}
let floor=0,excess=0,total=0,ax=0,ay=0,clipped=0,maxClosure=0;
for(const r of te){const z=predict(r,best.p),u=project(r),a=(z.x-r.x)**2+(z.y-r.y)**2,b=residual(r)**2/(1+v*v);floor+=b;total+=a;excess+=(z.x-(r.x-residual(r)/(1+v*v)))**2+(z.y-(r.y-v*residual(r)/(1+v*v)))**2;ax+=Math.abs(z.x-r.x);ay+=Math.abs(z.y-r.y);if(u.y===0||u.x===0)clipped++;maxClosure=Math.max(maxClosure,Math.abs(z.x+v*z.y-r.t));}
if(Math.abs(total-floor-excess)>1e-10||maxClosure>1e-10)throw Error("invariant");
out.push({g,n:te.length,phi:v,params:best.p,step:best.step,floor,total,excess,ax,ay,clipped,maxClosure});
}}
return out;
}
```
