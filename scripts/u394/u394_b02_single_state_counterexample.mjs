import assert from 'node:assert/strict';
// Exact single-state probe in the tracer limit, with ligand dimerization.
let maxError=0,minCurvature=Infinity,negative=0;
for(let i=0;i<100;i++){
 const a=Math.exp(-6+12*i/99),K=1,T=a+2*K*a*a,J=a+4*K*a*a;
 const u=T/J,w=(T-(a+8*K*a*a)*u*u)/J;
 const exact=-2*K*a*(1+2*K*a)/(1+4*K*a)**3;
 assert(Math.abs(w-exact)<1e-13);
 const f=t=>2*Math.log(2*t/(1+Math.sqrt(1+8*K*t)));
 const h=.001,fd=(f(T*Math.exp(h))-2*f(T)+f(T*Math.exp(-h)))/h**2;
 maxError=Math.max(maxError,Math.abs(fd-2*w));
 minCurvature=Math.min(minCurvature,2*w);
 if(w<0)negative++;
}
assert.equal(negative,100);assert(maxError<1e-7);
console.log(JSON.stringify({status:'SYNTHETIC_TRACER_ONLY',points:100,maxError,minCurvature,negative},null,2));
