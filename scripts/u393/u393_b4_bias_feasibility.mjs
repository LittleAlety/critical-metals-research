import fs from 'node:fs';
import assert from 'node:assert/strict';
const d=JSON.parse(fs.readFileSync(new URL('../../outputs/u393/U393_CONDITIONED_LOADING_DATA.json',import.meta.url),'utf8'));
function analyze(rows){return rows.map(([c,l,a,o,u])=>{const e=o*u/100;return {c,l,a,o,u,lo:(a+o-e-c)/a,hi:(a+o+e-c)/a,freeAcidThreshold:o-e-l,transfer:(a+o-c)/(a-o)}})}
const rows=analyze(d.acid.rows);
const groups=[...new Set(rows.map(x=>x.c))].map(c=>{const z=rows.filter(x=>x.c===c);return {c,lower:Math.max(...z.map(x=>x.lo)),upper:Math.min(...z.map(x=>x.hi)),transferRange:[Math.min(...z.map(x=>x.transfer)),Math.max(...z.map(x=>x.transfer))],freeAcidThresholdMin:Math.min(...z.map(x=>x.freeAcidThreshold)),freeAcidThresholdMax:Math.max(...z.map(x=>x.freeAcidThreshold))}});
const lower=Math.max(...rows.map(x=>x.lo)),upper=Math.min(...rows.map(x=>x.hi));
assert.equal(rows.length,27);assert.ok(lower>upper);assert.ok(groups.every(g=>g.lower>g.upper));assert.ok(groups[2].freeAcidThresholdMin>0);
console.log(JSON.stringify({groups,global:{lower,upper,feasible:lower<=upper,minimaxAdditionalRelativeAqueousTolerance:Math.max(0,(lower-upper)/2)},rows},null,2));
