import fs from 'node:fs';
import assert from 'node:assert/strict';
const calc=(d)=>{
const L=d.water.conditions.extractant_initial_M, blank=d.water.blank_water_M;
const rows=d.water.rows.map(([metal,id,initial,m,w])=>{
const ml=m*.98,mh=m*1.02,wl=w*.98,wh=w*1.02;
return {metal,id,m,w,pmax:L/ml,free3max:L-3*ml,free4max:L-4*ml,netWaterPerMetalMin:(wl-Math.max(...blank))/mh,netWaterPerMetalMax:(wh-Math.min(...blank))/ml};
});
const groups=[...new Set(rows.map(x=>x.metal))].map(metal=>{const rr=rows.filter(x=>x.metal===metal);return {metal,n:rr.length,pmax:Math.min(...rr.map(x=>x.pmax)),netWaterPerMetalMin:Math.min(...rr.map(x=>x.netWaterPerMetalMin)),netWaterPerMetalMax:Math.max(...rr.map(x=>x.netWaterPerMetalMax))}});
const scenarios=[0,1,2,3,4,5,6].map(h=>({h,violations:rows.filter(x=>x.netWaterPerMetalMin>h).map(x=>x.id)}));
return {classification:"CONDITIONAL_INVENTORY_BOUNDS",rows,groups,scenarios,p4violations:rows.filter(x=>x.free4max<0).map(x=>x.id),p3violations:rows.filter(x=>x.free3max<0).map(x=>x.id)};
};
const d=JSON.parse(fs.readFileSync(new URL('../../outputs/u393/U393_CONDITIONED_LOADING_DATA.json',import.meta.url),'utf8'));
const result=calc(d);
assert.equal(result.rows.length,29);
assert.equal(result.p4violations.length,2);
assert.equal(result.p3violations.length,0);
fs.writeFileSync(new URL('../../outputs/u393/U393_B9_WATER_INVENTORY.json',import.meta.url),JSON.stringify(result,null,2)+'\n');
