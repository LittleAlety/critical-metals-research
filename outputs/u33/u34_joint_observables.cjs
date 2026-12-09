function audit(){
const theta=[Math.log(3),Math.log(5),Math.log(.8),Math.log(1.2),Math.log(.6),.7,-.8,.4,-.6,.3];
const bisect=(hi,f)=>{let lo=0;for(let i=0;i<42;i++){let mid=(lo+hi)/2;if(f(mid)>0)hi=mid;else lo=mid}return (lo+hi)/2};
function forward(c,t){let {LT,XT,MT,T}=c,z=1000*(1/298.15-1/T),[k1,k2,ka,kh,kd]=t.slice(0,5).map((v,i)=>Math.exp(v+z*t[i+5]));
function states(l,x){let m=MT/(1+ka*x+k1*l+k2*l*l*x);return {l,x,m,ma:ka*m*x,o1:k1*m*l,o2:k2*m*l*l*x,h:kh*l*x,d:kd*l*l}}
function at(l){let x=bisect(XT,x=>{let s=states(l,x);return x+s.ma+s.o2+s.h-XT});return states(l,x)}
let l=bisect(LT,l=>{let s=at(l);return l+2*s.d+s.h+s.o1+2*s.o2-LT}),s=at(l);let M=s.o1+s.o2,D=M/(s.m+s.ma);
return {D:Math.log(D),acid:Math.log(s.h+s.o2),free:Math.log(l),load:Math.log(M),spectrum:Math.log(s.o2/s.o1),residual:Math.max(Math.abs(s.m+s.ma+M-MT),Math.abs(s.l+2*s.d+s.h+s.o1+2*s.o2-LT),Math.abs(s.x+s.ma+s.o2+s.h-XT))}}
const grid=(Ts,Ms)=>Ts.flatMap(T=>Ms.flatMap(MT=>[.3,1.2].flatMap(LT=>[.2,1.5].map(XT=>({T,MT,LT,XT})))));
const reference=grid([298.15],[.01,.4]),thermal=grid([278.15,298.15,318.15],[.01,.4]),trace=grid([278.15,298.15,318.15],[.01]);
const sigmas={D:.04,acid:.06,free:.03,load:.04,spectrum:.08};
function jac(c,obs){let row=theta.map((_,i)=>{let a=theta.slice(),b=theta.slice();a[i]+=1e-5;b[i]-=1e-5;return (forward(c,a)[obs]-forward(c,b)[obs])/2e-5});return row.map(v=>v/sigmas[obs])}
function spectrum(A){A=A.map(r=>r.slice());const n=A.length;for(let it=0;it<10000;it++){let p=0,q=1;for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)if(Math.abs(A[i][j])>Math.abs(A[p][q])){p=i;q=j}let off=A[p][q];if(Math.abs(off)<1e-10)break;let ang=.5*Math.atan2(2*off,A[q][q]-A[p][p]),c=Math.cos(ang),s=Math.sin(ang),pp=A[p][p],qq=A[q][q];for(let k=0;k<n;k++)if(k!==p&&k!==q){let a=A[k][p],b=A[k][q];A[k][p]=A[p][k]=c*a-s*b;A[k][q]=A[q][k]=s*a+c*b}A[p][p]=c*c*pp-2*c*s*off+s*s*qq;A[q][q]=s*s*pp+2*c*s*off+c*c*qq;A[p][q]=A[q][p]=0}return A.map((r,i)=>Math.max(0,r[i])).sort((a,b)=>a-b)}
function info(cs,obs){let J=cs.flatMap(c=>obs.map(o=>jac(c,o))),n=theta.length,A=Array.from({length:n},(_,i)=>Array.from({length:n},(_,j)=>J.reduce((s,r)=>s+r[i]*r[j],0))),e=spectrum(A),cut=e.at(-1)*1e-10;return {observations:J.length,rank:e.filter(v=>v>cut).length,min:e[0],max:e.at(-1),condition:e[0]>cut?e.at(-1)/e[0]:null,eigenvalues:e}}
const sets=[["D"],["D","acid"],["D","free"],["D","spectrum"],["D","acid","free"],["D","acid","free","spectrum"]];
let results=[["single_T",reference],["multi_T_trace",trace],["multi_T_loading",thermal]].map(([name,cs])=>({name,conditions:cs.length,models:sets.map(obs=>({obs,...info(cs,obs)}))}));
let loadError=0,closure=0;for(const c of thermal){let s=forward(c,theta);closure=Math.max(closure,s.residual);const D=Math.exp(s.D);loadError=Math.max(loadError,Math.abs(s.load-Math.log(c.MT*D/(1+D))))}
if(closure>1e-10||loadError>1e-10||results[0].models.at(-1).rank!==5||results[2].models.at(-1).rank!==10)throw Error("test");
return {theta,sigmas,results,closure,loadError,tests:"PASS",limits:"Dimensionless ideal neutral formal component model (M,L,X), equal phase volume, X is a formal acid-bearing component not literal nitrate/proton speciation. No charge-balanced real DGA mechanism; no real data. Assumed independent log-observation errors, calibrated species log-ratio proxy not actual spectrum; load derived from D at known total metal, excluded from independent information. Rank uses relative eigenvalue threshold 1e-10; local at one selected parameter vector. No nonlinear fitting or actual uncertainty coverage."}}
console.log(JSON.stringify(audit(),null,2));
