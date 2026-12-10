// U391-C2: deterministic model-free bounds, using U391-B transcription.
import {readFileSync} from 'node:fs';
const source=readFileSync(new URL('./u391_b_loading_pilot.mjs',import.meta.url),'utf8');
const a=JSON.parse(source.match(/const acid=(\\[[\\s\\S]*?\\]);/)[1]);
const w=JSON.parse(source.match(/const water=(\\[[\\s\\S]*?\\]);/)[1]);
function audit(a,w){const out=[];for(const m of [...new Set(w.map(r=>r[0]))]){const rows=w.filter(r=>r[0]===m);const slopes=rows.slice(1).map((r,i)=>(r[4]-rows[i][4])/(r[3]-rows[i][3]));out.push({metal:m,secant_slopes:slopes,concavity_violations:slopes.slice(1).filter((s,i)=>s>slopes[i]+1e-9).length});}return {water:out,acid:a.map(r=>({initial:r[0],ligand:r[1],minimum_non_HL_M:Math.max(0,r[3]*(1-r[4]/100)-r[1]),minimum_non_HL_fraction:Math.max(0,1-r[1]/(r[3]*(1-r[4]/100)))}))};}
console.log(JSON.stringify(audit(a,w),null,2));
