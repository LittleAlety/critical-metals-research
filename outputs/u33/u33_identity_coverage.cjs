// ## 口径卡
// 1. 量的定义: registry identity coverage, counts of rows and pairs as recorded
// 2. 比较方向: higher coverage means more traceable identities
// 3. 符号约定: no selectivity sign used
// 4. 统计约定: descriptive census, no inference
// 5. 数据来源: C214 registry D16 only
// 6. 独立样本量: unique anonymous ligand IDs; not independent experiments
// 7. 阈值与参数: n_pairs>0; n_references>1; queue sorted by references then pairs
const fs=require('node:fs');
function audit(s){const lines=s.trim().split(/\r?\n/);const parse=l=>{let a=[],v="",q=false;for(let i=0;i<l.length;i++){let c=l[i];if(c==='"'){if(q&&l[i+1]==='"'){v+='"';i++}else q=!q}else if(c===','&&!q){a.push(v);v=""}else v+=c}if(q)throw Error("quote");a.push(v);return a};const h=parse(lines.shift().replace(/^\uFEFF/,""));const rows=lines.map(l=>{let a=parse(l);if(a.length!==h.length)throw Error("width");return Object.fromEntries(h.map((k,i)=>[k,a[i]]))}).filter(r=>r.source_asset==="D16_JACS_Au_2022_SI");if(new Set(rows.map(r=>r.ligand_id)).size!==rows.length)throw Error("duplicate");const sum=(a,k)=>a.reduce((s,r)=>s+Number(r[k]),0);return {n:rows.length,status:rows.reduce((a,r)=>(a[r.identity_status]=(a[r.identity_status]||0)+1,a),{}),smiles:rows.filter(r=>r.canonical_smiles||r.isomeric_smiles).length,paired:rows.filter(r=>+r.n_pairs>0).length,multiRef:rows.filter(r=>+r.n_references>1).length,rows:sum(rows,"n_rows"),pairs:sum(rows,"n_pairs"),queue:rows.map(r=>({id:r.ligand_id,n_rows:+r.n_rows,n_pairs:+r.n_pairs,n_references:+r.n_references,status:r.identity_status,primary_source_status:"NOT_RECOVERED"})).sort((a,b)=>b.n_references-a.n_references||b.n_pairs-a.n_pairs||a.id.localeCompare(b.id))}}
console.log(JSON.stringify(audit(fs.readFileSync('outputs/c214/LIGAND_IDENTITY_REGISTRY.csv','utf8')),null,2));
