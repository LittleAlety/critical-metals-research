import fs from 'node:fs';
import assert from 'node:assert/strict';
function analyze(d){return [...new Set(d.acid.rows.map(r=>r[0]))].map(a=>{const rows=d.acid.rows.filter(r=>r[0]===a).map(([a,l,w,h,e])=>({l,res:w+h-a,required_org_volume_ratio:(a-w)/h,required_aq_volume_ratio:(a-h)/w,organic_error:h*e/100,remaining_residual:w+h*(1-e/100)-a}));return {a,rows,positive:rows.filter(r=>r.res>0).length,positive_after_org_error:rows.filter(r=>r.remaining_residual>0).length,negative_required_org_volume:rows.filter(r=>r.required_org_volume_ratio<0).length,aq_ratio_range:[Math.min(...rows.map(r=>r.required_aq_volume_ratio)),Math.max(...rows.map(r=>r.required_aq_volume_ratio))],org_ratio_range:[Math.min(...rows.map(r=>r.required_org_volume_ratio)),Math.max(...rows.map(r=>r.required_org_volume_ratio))]};});}
const d=JSON.parse(fs.readFileSync(new URL('../../outputs/u393/U393_CONDITIONED_LOADING_DATA.json',import.meta.url),'utf8'));
const result=analyze(d);
assert.equal(result.reduce((s,g)=>s+g.positive,0),27);
assert.equal(result.reduce((s,g)=>s+g.negative_required_org_volume,0),5);
console.log(JSON.stringify(result,null,2));
