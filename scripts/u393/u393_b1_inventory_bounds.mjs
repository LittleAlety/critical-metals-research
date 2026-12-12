import fs from 'node:fs';
import assert from 'node:assert/strict';
function analyze(d){
 const acid=d.acid.rows.map(([a,L,aq,H,e])=>({a,L,aq,H,e,closure_residual_M:aq+H-a,ratio:H/L,bounds:[2,3,4].map(q=>({q,feasible:H<=q*L,ligand_fraction_lower:Math.max(0,(H/L-1)/(q-1)),stress_fraction_lower:Math.max(0,(H*(1-e/100)/L-1)/(q-1)),acid_fraction_lower:Math.max(0,q*(H-L)/((q-1)*H))}))}));
 const water=d.water.rows.map(([metal,id,initial,M,W])=>({metal,id,M,W,bounds:[2,3,4].map(p=>({p,feasible:p*M<=.25,free_ligand_upper_M:p*M<=.25?.25-p*M:null}))}));
 const hi=acid.filter(x=>x.a===5.872);
 return {classification:"CONDITIONAL_INVENTORY_BOUNDS",acid,water,summary:{closure_residual_range_M:[Math.min(...acid.map(x=>x.closure_residual_M)),Math.max(...acid.map(x=>x.closure_residual_M))],positive_closure_count:acid.filter(x=>x.closure_residual_M>0).length,high_acid:[2,3,4].map((q,i)=>({q,minimum_ligand_fraction:Math.min(...hi.map(x=>x.bounds[i].ligand_fraction_lower)),minimum_stress_fraction:Math.min(...hi.map(x=>x.bounds[i].stress_fraction_lower)),minimum_acid_fraction:Math.min(...hi.map(x=>x.bounds[i].acid_fraction_lower))})),water:[2,3,4].map((p,i)=>({p,feasible_count:water.filter(x=>x.bounds[i].feasible).length,infeasible_ids:water.filter(x=>!x.bounds[i].feasible).map(x=>x.id),minimum_feasible_free_ligand_upper_M:Math.min(...water.filter(x=>x.bounds[i].feasible).map(x=>x.bounds[i].free_ligand_upper_M))}))}};
}
const d=JSON.parse(fs.readFileSync(new URL('../../outputs/u393/U393_CONDITIONED_LOADING_DATA.json',import.meta.url),'utf8'));
const r=analyze(d);
assert.equal(r.acid.length,27);assert.equal(r.water.length,29);assert.equal(r.summary.positive_closure_count,27);assert.ok(Math.abs(r.summary.high_acid[1].minimum_stress_fraction-.32152)<1e-10);assert.equal(r.summary.water[1].feasible_count,29);
fs.writeFileSync(new URL('../../outputs/u393/U393_B_INVENTORY_BOUNDS.json',import.meta.url),JSON.stringify(r,null,2)+'\n');
console.log(JSON.stringify(r.summary,null,2));
