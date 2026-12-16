function analyze(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>l.split(',')).filter(r=>r[7]==='true').map(r=>({s:r[0],t:+r[1],a:+r[3],y:+r[4],e:+r[8]/100*+r[4]}));
if(rows.length!==58||rows.some(r=>!(r.e>0)))throw Error('invalid data');
const models=[['sparse',[1,3],false,false],['one_eta',[1],true,false],['two_eta',[1,2],true,false],['sparse_eta',[1,3],true,false],['two_eta_bg',[1,2],true,true]];
function fit(m,rs,weighted){
const [name,powers,eta,bg]=m,d=powers.length+Number(eta)+Number(bg);
function predict(r,x){let a=r.a**(eta?Math.exp(x[powers.length]):1),z=1,num=0;for(let i=0;i<powers.length;i++){let v=Math.exp(x[i])*a**powers[i];z+=v;num+=powers[i]*v;}return r.t*num/z+(bg?Math.exp(x[d-1])*r.a:0);}
const loss=x=>rs.reduce((s,r)=>s+((predict(r,x)-r.y)/(weighted?r.e:1))**2,0);
let best;
for(let j=0;j<12;j++){let x=Array.from({length:d},(_,i)=>-8+((j*7+i*5)%12));if(eta)x[powers.length]=0;let v=loss(x);
for(let step=2;step>1e-5;step*=.5){for(let iter=0;iter<300;iter++){let changed=false;for(let i=0;i<d;i++){for(const dir of [-1,1]){let z=x.slice();let lo=eta&&i===powers.length?Math.log(.5):-32,hi=eta&&i===powers.length?Math.log(2):16;z[i]=Math.max(lo,Math.min(hi,z[i]+dir*step));let q=loss(z);if(q<v-1e-13){x=z;v=q;changed=true;}}}if(!changed)break;}}
if(!best||v<best.loss)best={x,loss:v};}
return {parameters:best.x.map(Math.exp),loss:best.loss,score:rs=>rs.reduce((s,r)=>s+Math.abs(predict(r,best.x)-r.y),0)/rs.length};}
return {n:rows.length,results:[true,false].map(weighted=>({weighted,models:models.map(m=>{let f=fit(m,rows,weighted);let held=[...new Set(rows.map(r=>r.s))].map(s=>{let test=rows.filter(r=>r.s===s),g=fit(m,rows.filter(r=>r.s!==s),weighted);return {s,n:test.length,mae:g.score(test),parameters:g.parameters}});return {name:m[0],parameters:f.parameters,loss:f.loss,mae:f.score(rows),held,pooled:held.reduce((a,b)=>a+b.n*b.mae,0)/rows.length}})}))};}
import fs from 'node:fs';
console.log(JSON.stringify(analyze(fs.readFileSync('data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv','utf8')),null,2));
