// U388-B2: exact acid-scale confounding and finite-loading sensitivity.
// Run: node scripts/u388/u388_b2_acid_gate.mjs
const ns=[2,3,4], ks=[2000,20000,100000];
function solve(L,C,phi,f,k){
 let lo=0,hi=L*(1-f);
 for(let i=0;i<100;i++){
  const x=(lo+hi)/2,t=k.map((v,j)=>v*x**ns[j]),D=t.reduce((a,b)=>a+b,0);
  const r=x+f*L+C*t.reduce((a,b,j)=>a+b*ns[j],0)/(1+phi*D)-L;
  if(r>0)hi=x;else lo=x;
 }
 const x=(lo+hi)/2;
 return k.reduce((a,v,j)=>a+v*x**ns[j],0);
}
const f=.2, wrong=ks.map((k,j)=>k*(1-f)**ns[j]);
let results=[];
for(const C of [0,.0002,.001,.002,.005,.02]){
 let errors=[];
 for(const L of [.06,.1,.16,.24,.32,.4])for(const phi of [.5,1,2]){
  errors.push(Math.log(solve(L,C,phi,0,wrong)/solve(L,C,phi,f,ks)));
 }
 results.push({C,n:errors.length,rmse:Math.sqrt(errors.reduce((a,b)=>a+b*b,0)/errors.length),max:Math.max(...errors.map(Math.abs))});
}
if(results[0].max>1e-12)throw Error("zero-loading invariance failed");
console.log(JSON.stringify({f,ks,wrong,results},null,2));
