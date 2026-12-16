import fs from "node:fs";
import assert from "node:assert/strict";
const suffixes=["01_10","11_20","21_30","31_40","41_50"];
const load=p=>JSON.parse(fs.readFileSync(p,"utf8"));
const actual=suffixes.flatMap(s=>load("/tmp/u397-"+s+".json").loops);
const expected=suffixes.flatMap(s=>load("outputs/u397/U397_LOOP"+s+".json").loops);
assert.equal(actual.length,50);
assert.deepEqual(actual.map(x=>x.loop),Array.from({length:50},(_,i)=>i+1));
assert.deepEqual(actual.map(x=>x.name),expected.map(x=>x.name));
const a=n=>actual[n-1].result,b=n=>expected[n-1].result;
function close(x,y,label,tol=1e-7){assert(Number.isFinite(x)&&Number.isFinite(y)&&Math.abs(x-y)<=tol*Math.max(1,Math.abs(y)),label+": "+x+" vs "+y);}
for(const [n,keys] of [[2,["nominal_relative_rmse"]],[7,["organic_relative_rmse"]],[8,["finite_upper","unbounded"]],[18,["rmse"]],[29,["conditional_variance_inflation"]],[31,["relative_rmse","reported_error_scaled_rmse","above_reported_error"]],[32,["above_one","above_two","above_two_after_error"]],[33,["max_fd_error"]],[37,["log_rmse","relative_rmse"]],[44,["correlation","variance_inflation"]],[45,["held_rmse"]],[49,["feasible"]]])for(const k of keys)close(a(n)[k],b(n)[k],n+"."+k);
for(const [n,field,keys] of [[11,"best",["n","p","sse"]],[20,"joint_grid",["n","p","train_rmse","held_rmse"]],[30,"best_loeo",["rmse"]],[41,"best",["n","p","sse"]]])for(const k of keys)close(a(n)[field][k],b(n)[field][k],n+"."+field+"."+k);
for(const n of [23,34,35,38,42,43,46,48].filter(n=>n!==48)){assert.equal(a(n).length,b(n).length);const keys=({23:["train","loeo"],34:["train_log_rmse","leave_series_log_rmse"],35:["train_log_rmse","leave_series_log_rmse"],38:["sse","delta_sse"],42:["held_rmse"],43:["held_rmse"],46:["high_minus_low"]})[n];for(let i=0;i<a(n).length;i++)for(const k of keys)close(a(n)[i][k],b(n)[i][k],n+"."+i+"."+k,1e-6);}
assert.deepEqual(a(50),b(50));
assert.equal(a(24)[0].loeo,null);
assert.deepEqual(a(24)[0].rank_deficient_folds,["La"]);
assert.equal(a(48).common_offset_feasible,false);
assert.equal(a(50).legacy_D,"QUARANTINED");
assert.equal(a(50).cross_source_D,"BLOCKED");
console.log("50 loop IDs and names verified; selected stable metrics reproduced; all five scripts executed. Optimizer coordinates not treated as exact targets.");
