import assert from 'node:assert/strict';
let count=0,err=0,positive=0,negative=0;
const terms=[[1,0,0,1],[2,0,0,2],[1,1,0,3],[2,0,2,.4],[3,1,1,.2]];
function ev(x,h,w){let t=terms.map(([m,b,c,k])=>m*k*Math.exp(m*x+b*h+c*w)),T=t.reduce((a,b)=>a+b),p=t.map(v=>v/T),mu=[0,1,2].map(j=>p.reduce((s,v,i)=>s+v*terms[i][j],0)),C=mu.map((a,j)=>mu.map((b,k)=>p.reduce((s,v,i)=>s+v*(terms[i][j]-a)*(terms[i][k]-b),0)));return {y:Math.log(T),mu,C}}
function inv(y,h,w){let l=-40,r=40;assert(ev(l,h,w).y<y && ev(r,h,w).y>y);for(let i=0;i<80;i++){let m=(l+r)/2;if(ev(m,h,w).y>y)r=m;else l=m}return (l+r)/2}
for(let i=0;i<21;i++)for(let j=0;j<11;j++)for(let k=0;k<7;k++){let x=-5+i*.5,h=-3+j*.6,w=-2+k*2/3,q=ev(x,h,w);for(const v of [[1,0,0],[0,1,0],[0,0,1],[1,-1,.5]]){let u=(v[0]-q.mu[1]*v[1]-q.mu[2]*v[2])/q.mu[0],d=[u,v[1],v[2]],c=-d.reduce((s,a,i)=>s+a*d.reduce((t,b,j)=>t+q.C[i][j]*b,0),0)/q.mu[0],e=.001,fd=(inv(q.y+e*v[0],h+e*v[1],w+e*v[2])-2*x+inv(q.y-e*v[0],h-e*v[1],w-e*v[2]))/e**2;err=Math.max(err,Math.abs(fd-c));if(c>1e-12)positive++;if(c< -1e-12)negative++;count++}}
assert.equal(count,6468);assert.equal(positive,0);assert(err<1e-5);
console.log(JSON.stringify({count,err,positive,negative,classification:'SYNTHETIC_ONLY'}));
