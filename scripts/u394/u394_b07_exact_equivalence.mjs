import assert from 'node:assert/strict';
let max=0,count=0,minGap=Infinity;
for(let n=1;n<=5;n++)for(let i=-6;i<=6;i++)for(let j=-6;j<=6;j++)for(let k=-3;k<=3;k++){
 const T=10**(i/2),h=10**(j/2),K=10**k,z=K*h;
 let Z=0,bin=1;for(let r=0;r<=n;r++){Z+=bin*z**r;bin*=(n-r)/(r+1)}
 const A=n*(Math.log(T)-Math.log1p(z)),B=n*Math.log(T)-Math.log(Z);
 max=Math.max(max,Math.abs(A-B));count++;
 const bound=T*z/(1+z);
 assert(bound>0 && bound<T);
 minGap=Math.min(minGap,bound/T);
}
assert.equal(count,5915);assert(max<1e-12);
console.log(JSON.stringify({count,max,minGap,classification:"SYNTHETIC_EXACT_EQUIVALENCE"},null,2));
