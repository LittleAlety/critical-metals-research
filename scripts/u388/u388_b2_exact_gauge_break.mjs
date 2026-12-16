// Exact finite-load gauge breaking, synthetic benchmark; concentrations M.
const ns=[2,3,4], k=[2000,20000,100000];
function state(u,b){let t=b.map((v,i)=>v*u**ns[i]);return [t.reduce((a,v)=>a+v,0),t.reduce((a,v,i)=>a+v*ns[i],0)];}
function root(hi,fn){let lo=0;for(let i=0;i<80;i++){let m=(lo+hi)/2;if(fn(m)>0)hi=m;else lo=m;}return (lo+hi)/2;}
function run(){let max=0,count=0,noise=[];
for(let f of [0,.1,.2,.4,.6])for(let L of [.06,.1,.24,.4])for(let C of [.0002,.001,.005,.02])for(let p of [.5,1,2]){
let a=1-f,b=k.map((v,i)=>v*a**ns[i]);
let x=root(a*L,x=>{let [D,N]=state(x,k);return x+C*N/(1+p*D)-a*L;});
let [D]=state(x,k);
let u=root(L,u=>state(u,b)[0]-D);
let N=state(u,b)[1], recovered=1-C*N/((1+p*D)*(L-u));
max=Math.max(max,Math.abs(recovered-f));count++;
if(f===.2&&L===.1&&p===1){let vals=[-.02,.02].map(e=>{let d=D*Math.exp(e);if(d>=state(L,b)[0])return null;let v=root(L,u=>state(u,b)[0]-d);return 1-C*state(v,b)[1]/((1+p*d)*(L-v));});noise.push({C,D,f_at_logD_minus_plus_002:vals});}
}
if(max>1e-8)throw Error('recovery failed');return {count,max_abs_f_error:max,noise};}
console.log(JSON.stringify(run(),null,2));
