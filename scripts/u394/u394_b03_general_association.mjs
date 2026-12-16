import assert from 'node:assert/strict';
// T=sum_m m K_m a^m; weights are ligand-unit fractions.
function evaluate(x, terms,n){
 const z=terms.map(([m,k])=>Math.log(m)+Math.log(k)+m*x);
 const max=Math.max(...z), w=z.map(t=>Math.exp(t-max)), sum=w.reduce((a,b)=>a+b,0);
 const p=w.map(t=>t/sum), mean=p.reduce((s,t,i)=>s+t*terms[i][0],0);
 const variance=p.reduce((s,t,i)=>s+t*(terms[i][0]-mean)**2,0);
 return {y:max+Math.log(sum),s:n/mean,c:-n*variance/mean**3};
}
function inverse(y,terms,n){
 let lo=-100,hi=100;
 for(let i=0;i<100;i++){let mid=(lo+hi)/2;if(evaluate(mid,terms,n).y>y)hi=mid;else lo=mid;}
 return n*(lo+hi)/2;
}
let count=0,maxError=0,negative=0;
for(const terms of [[[1,1],[2,1]],[[1,1],[3,.2]],[[1,1],[2,3],[4,.01]],[[1,1],[5,10]],[[1,1]]]){
 for(const n of [1,2,3,4])for(let i=0;i<101;i++){
 const x=-8+16*i/100, q=evaluate(x,terms,n), mmax=Math.max(...terms.map(t=>t[0]));
 assert(q.s>=n/mmax-1e-12 && q.s<=n+1e-12);
 assert(q.c<=1e-14);
 const h=.002, fd=(inverse(q.y+h,terms,n)-2*inverse(q.y,terms,n)+inverse(q.y-h,terms,n))/h**2;
 maxError=Math.max(maxError,Math.abs(fd-q.c));if(q.c<0)negative++;count++;
 }
}
assert(maxError<1e-5);
console.log(JSON.stringify({count,negative,maxError,classification:'SYNTHETIC_ONLY'}));
