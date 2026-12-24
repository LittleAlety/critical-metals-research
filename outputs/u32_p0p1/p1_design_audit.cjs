// Node.js >=18; run from repo root: node outputs/u32_p0p1/p1_design_audit.cjs
const fs=require('node:fs');
function parseCSV(s){let out=[],row=[],v='',q=false;for(let i=0;i<s.length;i++){const c=s[i];if(c==='"'){if(q&&s[i+1]==='"'){v+='"';i++;}else q=!q;}else if(c===','&&!q){row.push(v);v='';}else if(c==='\n'&&!q){row.push(v.replace(/\r$/,''));out.push(row);row=[];v='';}else v+=c;}if(v||row.length){row.push(v.replace(/\r$/,''));out.push(row);}const h=out.shift();h[0]=h[0].replace(/^\uFEFF/,'');return out.filter(r=>r.length===h.length).map(r=>Object.fromEntries(h.map((k,i)=>[k,r[i]])));}
function rank(A,tol=1e-9){A=A.map(r=>r.slice());let m=A.length,n=A[0].length,rr=0;for(let c=0;c<n&&rr<m;c++){let p=rr;for(let i=rr+1;i<m;i++)if(Math.abs(A[i][c])>Math.abs(A[p][c]))p=i;if(Math.abs(A[p][c])<tol)continue;[A[p],A[rr]]=[A[rr],A[p]];let d=A[rr][c];for(let j=c;j<n;j++)A[rr][j]/=d;for(let i=0;i<m;i++)if(i!==rr){let z=A[i][c];if(Math.abs(z)>tol)for(let j=c;j<n;j++)A[i][j]-=z*A[rr][j];}rr++;}return rr;}
const rows=parseCSV(fs.readFileSync('outputs/u32_p0p1/slope_response_dataset.csv','utf8'));
const data=rows.filter(r=>r.response_type==='ligand_order');
const factors=['source','metal','ligand','acid','acid_M','diluent','temperature_K','endpoint'];
const levels=Object.fromEntries(factors.map(k=>[k,[...new Set(data.map(r=>r[k]||'MISSING'))].sort()]));
function design(cols){return data.map(r=>{const x=[1];for(const k of cols){for(const l of levels[k].slice(1))x.push((r[k]||'MISSING')===l?1:0);}return x;});}
const specs=[['source',['source']],['metal',['metal']],['ligand',['ligand']],['source+metal',['source','metal']],['source+metal+ligand',['source','metal','ligand']],['source+metal+ligand+acid+acid_M+diluent',['source','metal','ligand','acid','acid_M','diluent']],['all main effects',factors]];
const ranks=specs.map(([model,cols])=>{const X=design(cols),r=rank(X);return {model,rows:X.length,columns:X[0].length,rank:r,nullity:X[0].length-r};});
const kaj=rows.filter(r=>r.doi==='10.1039/D1RA07534A');
const conc=Object.entries(kaj.reduce((o,r)=>((o[r.diluent]??=[]).push(r),o),{})).map(([d,g])=>({diluent:d,window:g[0].ligand_conc_range_M}));
const alk=conc.filter(x=>['Hexane','Heptane','Octane','Nonane','Decane'].includes(x.diluent));
const polar=conc.filter(x=>!['Hexane','Heptane','Octane','Nonane','Decane'].includes(x.diluent));
const overlap=[...new Set(alk.flatMap(x=>x.window.match(/\d+(?:\.\d+)?/g).map(Number)))].filter(v=>[...new Set(polar.flatMap(x=>x.window.split(',').map(Number)))].includes(v));
const result={n_total:rows.length,n_ligand_order:data.length,n_acid_order:rows.length-data.length,levels,ranks,kajan:{diluents:kaj.length/2,alkane_windows:[...new Set(alk.map(x=>x.window))],polar_windows:[...new Set(polar.map(x=>x.window))],common_concentrations_mmol_L:overlap,common_interval_exists:overlap.length>=2},assertions:{rows_92:rows.length===92,ligand_order_86:data.length===86,full_main_effect_rank_51:ranks.at(-1).rank===51,full_main_effect_nullity_17:ranks.at(-1).nullity===17,common_interval_absent:overlap.length===1}};
if(!Object.values(result.assertions).every(Boolean))throw new Error('P1 audit assertion failed');
console.log(JSON.stringify(result,null,2));