// U387-B/C: synthetic conditional single-species model; Node.js, no dependencies.
// CALIBER_CARD: no experimental fit; concentrations normalized by LT; phi=1;
// endpoint: centered 3x3 minor, conservation, loading-only reversal.
function solve(k,lambda,n=3){
 let a=0,b=1;
 for(let i=0;i<100;i++){let x=(a+b)/2,d=k*x**n;if(x+n*lambda*d/(1+d)>1)b=x;else a=x;}
 let x=(a+b)/2,d=k*x**n;
 return {x,d,res:x+n*lambda*d/(1+d)-1};
}
function minor(y){let z=(i,j)=>y[i][j]-y[i][0]-y[0][j]+y[0][0];return z(1,1)*z(2,2)-z(1,2)*z(2,1);}
function omega(y){return y[0][1]-y[0][0]-y[1][1]+y[1][0];}
let k=[[.1,1,10],[1,10,100],[10,100,1000]];
let ranks=[0,.001,.01,.07].map(l=>({lambda:l,minor:minor(k.map(r=>r.map(v=>Math.log(solve(v,l).d))))}));
let reversalK=[[1,10],[.1,.9]];
let reversal=[0,.07,.2].map(l=>({lambda:l,omega:omega(reversalK.map(r=>r.map(v=>Math.log(solve(v,l).d))))}));
let seed=387,maxResidual=0;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
for(let i=0;i<1000;i++){let l=rand()*.5,k=10**(-4+8*rand()),n=1+Math.floor(4*rand());maxResidual=Math.max(maxResidual,Math.abs(solve(k,l,n).res));}
let result={ranks,reversal,maxResidual};
console.log(JSON.stringify(result,null,2));
