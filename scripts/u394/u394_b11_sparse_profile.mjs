function analyze(csv){
const rows=csv.trim().split(/\r?\n/).slice(1).map(l=>l.split(',')).filter(r=>r[7]==='true').map(r=>({s:r[0],t:+r[1],a:+r[3],y:+r[4],e:+r[8]/100*+r[4]}));
if(rows.length!==58||rows.some(r=>!(r.e>0)))throw Error('invalid data');
const models=[['full',[1,2,3],false],['sparse',[1,3],false],['sparse_background',[1,3],true],['two_quadratic_background',[1,2],true]];
function fit(m,rs,weighted,fixed=null){
const [name,powers,bg]=m, dim=powers.length+Number(bg);
function predict(r,x){let z=1,num=0;for(let i=0;i<powers.length;i++){let v=Math.exp(x[i])*r.a**powers[i];z+=v;num+=powers[i]*v;}return r.t*num/z+(bg?Math.exp(x[dim-1])*r.a**(name==='two_quadratic_background'?2:1):0);}
const loss=x=>rs.reduce((s,r)=>s+((predict(r,x)-r.y)/(weighted?r.e:1))**2,0);
let best;
for(let j=0;j<12;j++){let x=Array.from({length:dim},(_,i)=>-8+((j*7+i*5)%12));if(fixed!==null)x[1]=fixed;let v=loss(x);
for(let step=2;step>1e-5;step*=.5){for(let iter=0;iter<300;iter++){let changed=false;for(let i=0;i<dim;i++){if(fixed!==null&&i===1)continue;for(const d of [-1,1]){let z=x.slice();z[i]=Math.max(-32,Math.min(16,z[i]+d*step));let q=loss(z);if(q<v-1e-13){x=z;v=q;changed=true;}}}if(!changed)break;}}
if(!best||v<best.loss)best={x,loss:v};}
return {parameters:best.x.map(Math.exp),loss:best.loss,score:rs=>rs.reduce((s,r)=>s+Math.abs(predict(r,best.x)-r.y),0)/rs.length};
}
return {n:rows.length,results:[true,false].map(weighted=>({weighted,models:models.map(m=>{let f=fit(m,rows,weighted);let held=[...new Set(rows.map(r=>r.s))].map(s=>{let test=rows.filter(r=>r.s===s),g=fit(m,rows.filter(r=>r.s!==s),weighted);return {s,n:test.length,mae:g.score(test)}});return {name:m[0],parameters:f.parameters,loss:f.loss,mae:f.score(rows),held,pooled:held.reduce((a,b)=>a+b.n*b.mae,0)/rows.length}}),profile:[-32,-16,-10,-7,-5,-4.5,-4,-3,-2,-1,0].map(x=>({beta2:Math.exp(x),loss:fit(models[0],rows,weighted,x).loss}))}))};
}
import fs from 'node:fs';
console.log(JSON.stringify(analyze(fs.readFileSync('data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv','utf8')),null,2));
