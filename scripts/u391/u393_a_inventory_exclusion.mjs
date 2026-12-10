// U393-A: conditional inventory exclusions; run from repository root with Node.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
const src=fs.readFileSync('scripts/u391/u391_b_loading_pilot.mjs','utf8');
const acid=JSON.parse(src.match(/const acid=(\[[\s\S]*?\]);/)[1]);
const water=JSON.parse(src.match(/const water=(\[[\s\S]*?\]);/)[1]);
assert.equal(acid.length,27); assert.equal(water.length,29);
const water_rows=water.map(([metal,id,initial,m,w])=>({metal,id,minimum_background_if_max2:w-2*m,minimum_background_if_max3:w-3*m,excess_per_metal:(w-.047)/m,excludes_max3_fixed_background:w-3*m>.049}));
const acid_rows=acid.map(([initial,L,aq,H,e])=>({initial,L,minimum_capacity:H*(1-e/100)/L,minimum_integer_capacity:Math.ceil(H*(1-e/100)/L-1e-12)}));
const result={source_sha256:crypto.createHash('sha256').update(src).digest('hex'),classification:'CONDITIONAL_EXPERIMENTAL_MODEL_EXCLUSION',water_rows,acid_rows,water_total:water_rows.filter(r=>r.excludes_max3_fixed_background).length,acid_excludes_capacity_one:acid_rows.filter(r=>r.minimum_integer_capacity>1).length};
assert.equal(result.water_total,17); assert.equal(result.acid_excludes_capacity_one,9);
console.log(JSON.stringify(result,null,2));
