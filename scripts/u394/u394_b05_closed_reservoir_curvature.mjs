import assert from 'node:assert/strict';
function solve(L,H,K){
 let lo=0,hi=Math.min(L,H);
 for(let i=0;i<90;i++){let c=(lo+hi)/2;if(c>K*(L-c)*(H-c))hi=c;else lo=c;}
 let c=(lo+hi)/2;return [L-c,H-c,c];
}
let maxError=0,pos=0,neg=0,count=0;
for(const K of [.1,1,10])for(let i=-10;i<=10;i++)for(let j=-10;j<=10;j++){
 const L=10**(i/5),H=10**(j/5),[a,b,c]=solve(L,H,K),det=a*b+c*(a+b);
 assert(Math.abs(c-K*a*b)<1e-8*Math.max(1,c));
 for(const [p,q] of [[1,0],[0,1],[1,1],[1,-1]]){
 const u=((b+c)*L*p-c*H*q)/det,v=((a+c)*H*q-c*L*p)/det;
 const r=L*p*p-a*u*u-c*(u+v)**2,s=H*q*q-b*v*v-c*(u+v)**2;
 const w=((b+c)*r-c*s)/det,d=.001;
 const f=t=>Math.log(solve(L*Math.exp(t*p),H*Math.exp(t*q),K)[0]);
 const fd=(f(d)-2*f(0)+f(-d))/d**2;
 maxError=Math.max(maxError,Math.abs(fd-w));count++;
 if(w>1e-8)pos++;if(w< -1e-8)neg++;
 }
}
assert(maxError<.001);assert(pos>0&&neg>0);
console.log(JSON.stringify({count,pos,neg,maxError}));
