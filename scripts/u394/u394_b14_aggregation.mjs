function analyze(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>l.split(',')).filter(r=>r[7]==='true').map(r=>({s:r[0],t:+r[1],a:+r[3],y:+r[4],e:+r[8]/100*+r[4]}));
if(rows.length!==58||rows.some(r=>!(r.e>0&&r.t>0&&r.a>0)))throw Error('invalid data');
const models=[['sparse',false,false],['dimer',true,false],['acid_dimer',true,true]];
function predict(r,x,m){const h=r.a,b1=Math.exp(x[0])*h,b3=Math.exp(x[1])*h**3,Z=1+b1+b3,Q=m[1]?Math.exp(x[2])*(m[2]?h:1):0;
const a=2*r.t/(Z+Math.sqrt(Z*Z+8*Q*r.t));return a*(b1+3*b3)+(m[2]?Q*a*a:0);}
function fit(m,rs,w){let best;const loss=x=>rs.reduce((s,r)=>s+((predict(r,x,m)-r.y)/(w?r.e:1))**2,0);
for(let j=0;j<8;j++){let x=Array.from({length:m[1]?3:2},(_,i)=>-8+(j*7+i*5)%12),v=loss(x);
for(let step=2;step>0.0001;step/=2){for(let iter=0;iter<150;iter++){let changed=false;for(let i=0;i<x.length;i++)for(const dir of [-1,1]){let z=x.slice();z[i]=Math.max(-32,Math.min(16,z[i]+dir*step));let q=loss(z);if(q<v-1e-12){x=z;v=q;changed=true;}}if(!changed)break;}}
if(!best||v<best.loss)best={x,loss:v};}return best;}
const mae=(m,f,rs)=>rs.reduce((s,r)=>s+Math.abs(predict(r,f.x,m)-r.y),0)/rs.length;
return {n:rows.length,results:[true,false].map(w=>({weighted:w,models:models.map(m=>{let f=fit(m,rows,w);let splits=['s','t'].map(key=>{let held=[...new Set(rows.map(r=>r[key]))].map(k=>{let test=rows.filter(r=>r[key]===k),g=fit(m,rows.filter(r=>r[key]!==k),w);return {k,n:test.length,mae:mae(m,g,test),parameters:g.x.map(Math.exp)};});return {key,held,pooled:held.reduce((s,r)=>s+r.n*r.mae,0)/rows.length};});return {name:m[0],parameters:f.x.map(Math.exp),loss:f.loss,mae:mae(m,f,rows),splits};})}))};}

import fs from 'node:fs';
console.log(JSON.stringify(analyze(fs.readFileSync('data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv','utf8')),null,2));
