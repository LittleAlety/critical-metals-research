import fs from 'node:fs';
import assert from 'node:assert/strict';
const [header,...lines]=fs.readFileSync('data/transcribed/woodhead2019_table_si2_todga_exxsol_d80.csv','utf8').trim().split(/\r?\n/);
const rows=lines.map(l=>Object.fromEntries(l.split(',').map((v,i)=>[header.split(',')[i],v]))).filter(r=>r.used_in_fitting==='true');
for(const r of rows) for(const k of ['todga_M','hno3_org_equilibrium_M','estimated_error_pct']) assert(Number.isFinite(+r[k])&&+r[k]>0);
const audit=rs=>({n:rs.length,above_one:rs.filter(r=>+r.hno3_org_equilibrium_M>+r.todga_M).length,above_one_minus_reported_sd:rs.filter(r=>+r.hno3_org_equilibrium_M*(1- +r.estimated_error_pct/100)>+r.todga_M).length,max_ratio:Math.max(...rs.map(r=>+r.hno3_org_equilibrium_M/+r.todga_M))});
const result={all:audit(rows),series:[...new Set(rows.map(r=>r.series))].map(s=>({series:s,...audit(rows.filter(r=>r.series===s))})),zero_ligand_rows:rows.filter(r=>+r.todga_M===0).length};
assert.equal(result.all.n,58);assert.equal(result.all.above_one,30);assert.equal(result.all.above_one_minus_reported_sd,27);
console.log(JSON.stringify(result,null,2));
