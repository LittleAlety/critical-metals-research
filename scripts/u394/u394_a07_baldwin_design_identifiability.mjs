import fs from "node:fs";
import assert from "node:assert/strict";
const readCSV=path=>{const lines=fs.readFileSync(path,"utf8").trim().split(/\r?\n/),h=lines.shift().split(",");return lines.map(l=>Object.fromEntries(l.split(",").map((v,i)=>[h[i],v])));};
const water=readCSV("data/transcribed/baldwin2018_table_s4_water_loading.csv").filter(r=>!r.element.startsWith("baseline")).map(r=>({element:r.element,M:+r.organic_lanthanide_conc_M,W:+r.water_conc_M,N:+r.nitrate_conc_M,ratio:+r.organic_water_concentration_reported}));
const d=readCSV("data/transcribed/baldwin2018_figure2b_distribution_digitized.csv").map(r=>({element:r.element,M:+r.organic_lanthanide_conc_M_from_TableS4,D:+r.D_digitized_Fig2b,uncertainty:+r.estimated_relative_D_uncertainty_pct/100}));
const interp=(rs,x,key)=>{const a=rs.slice().sort((p,q)=>p.M-q.M);for(let i=0;i<a.length-1;i++)if(a[i].M<=x&&x<=a[i+1].M){const t=(x-a[i].M)/(a[i+1].M-a[i].M);return a[i][key]+t*(a[i+1][key]-a[i][key]);}throw new Error("interpolation outside observed support");};
const paired=d.map(r=>{const wr=water.filter(x=>x.element===r.element);return {...r,waterConcentration:interp(wr,r.M,"W")};});
const elements=["La","Pr","Sm","Gd"];
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const sd=x=>Math.sqrt(x.reduce((s,v)=>s+(v-mean(x))**2,0)/x.length);
const lm=paired.map(r=>Math.log10(r.M)),wr=paired.map(r=>r.waterConcentration);
const zlm=lm.map(v=>(v-mean(lm))/sd(lm)),zwr=wr.map(v=>(v-mean(wr))/sd(wr));
const cols=[
 {name:"intercept",v:paired.map(()=>1)},
 {name:"z_log10_organic_metal_loading",v:zlm},
 {name:"z_organic_water_concentration",v:zwr},
 ...elements.slice(1).map(el=>({name:"element_"+el,v:paired.map(r=>r.element===el?1:0)})),
 ...elements.slice(1).map(el=>({name:"z_loading_x_"+el,v:paired.map((r,i)=>r.element===el?zlm[i]:0)})),
 ...elements.slice(1).map(el=>({name:"z_water_concentration_x_"+el,v:paired.map((r,i)=>r.element===el?zwr[i]:0)}))
];
const colsWithAcid=[...cols,{name:"constant_acid_condition",v:paired.map(()=>0.001)}];
function normalizeColumns(C){return C.map(c=>{const n=Math.sqrt(c.v.reduce((s,v)=>s+v*v,0));return {...c,v:c.v.map(v=>v/n)};});}
const matrixFrom=C=>paired.map((_,i)=>C.map(c=>c.v[i]));
function singularValues(A){
 const B=A.map(r=>r.slice()),m=B.length,n=B[0].length;
 for(let sweep=0;sweep<100*n*n;sweep++){
  let changed=false;
  for(let p=0;p<n;p++)for(let q=p+1;q<n;q++){
   let aa=0,bb=0,ab=0;for(let i=0;i<m;i++){aa+=B[i][p]**2;bb+=B[i][q]**2;ab+=B[i][p]*B[i][q];}
   if(aa===0||bb===0||Math.abs(ab)<=1e-14*Math.sqrt(aa*bb))continue;
   const z=(bb-aa)/(2*ab),t=(z===0?1:Math.sign(z))/(Math.abs(z)+Math.sqrt(1+z*z)),c=1/Math.sqrt(1+t*t),s=c*t;
   for(let i=0;i<m;i++){const x=B[i][p],y=B[i][q];B[i][p]=c*x-s*y;B[i][q]=s*x+c*y;}
   changed=true;
  }
  if(!changed)break;
 }
 return Array.from({length:n},(_,j)=>Math.sqrt(B.reduce((s,r)=>s+r[j]**2,0))).sort((a,b)=>b-a);
}
const normalized=normalizeColumns(cols),normalizedAcid=normalizeColumns(colsWithAcid);
const sv=singularValues(matrixFrom(normalized)),svAcid=singularValues(matrixFrom(normalizedAcid));
const rank=(s,tol=1e-8)=>s.filter(v=>v>(s[0]||1)*tol).length;
const pairCorr=(x,y)=>{const mx=mean(x),my=mean(y),sx=sd(x),sy=sd(y);return x.reduce((s,v,i)=>s+(v-mx)*(y[i]-my),0)/(x.length*sx*sy);};
const output={
 status:"SOURCE_CONDITIONED_DESIGN_IDENTIFIABILITY_AUDIT",
 source:"Baldwin et al. 2018, DOI 10.1021/acscentsci.8b00223; Figure 2b digitized D paired with SI Table S4 water/nitrate at matching organic metal loading",
 observations:paired.length,elements,
 design:{
  base_columns:cols.map(c=>c.name),n_rows:paired.length,n_columns:cols.length,
  column_normalization:"Each design column scaled to unit Euclidean norm; continuous loading and direct organic water-concentration predictor z-scored before interactions.",
  singular_values:sv,rank_at_1e_8:rank(sv),rank_at_1e_6:rank(sv,1e-6),condition_number_nonzero:sv[0]/sv[rank(sv,1e-6)-1],
  added_constant_acid_column:"The only acid condition is fixed across all rows; its design column is exactly proportional to the intercept.",
  with_constant_acid:{n_columns:colsWithAcid.length,singular_values:svAcid,rank_at_1e_8:rank(svAcid),rank_at_1e_6:rank(svAcid,1e-6),nullity_at_1e_6:colsWithAcid.length-rank(svAcid,1e-6),smallest_singular_value:svAcid.at(-1),acid_column_equals_intercept:normalizedAcid.at(-1).v.every((v,i)=>Math.abs(v-normalized[0].v[i])<1e-15)}
 },
 predictor_association:{loading_vs_water_concentration_pearson:pairCorr(lm,wr),interpretation:"Organic metal loading and directly measured organic water concentration co-vary within this one source; coefficients cannot be interpreted as independently manipulated causal effects."},
 source_uncertainty:{D_digitization_relative_point_uncertainty:0.058,number_of_elements_without_D_in_Fig2b:2,censored_elements:["Dy","Tm"]},
 interpretation:"This source block can support within-source descriptive shape analysis for La/Pr/Sm/Gd, but the fixed acid condition is perfectly confounded with the intercept. Acid-response parameters are therefore not identifiable from this dataset alone. Water/loading covariation also limits causal separation without crossed condition variation.",
 limitations:[
  "20 D points are digitized from Figure 2b, not a tabulated raw D series.",
  "Only four elements have measurable plotted D; Dy/Tm are censored/not plotted in this figure.",
  "One solvent, acid/salt condition block and temperature only; no acid titration or independent crossed acid-water design.",
  "Design-matrix rank is a structural identifiability diagnostic, not a fitted mechanistic model or a confidence interval.",
  "No parameter estimates or causal effects are fitted."
 ]
};
assert(paired.length===20,"expected 20 digitized D observations");
assert(output.design.with_constant_acid.acid_column_equals_intercept,"constant acid column must equal intercept after normalization");
assert(colsWithAcid.length>cols.length,"acid parameter adds a redundant design column");
assert(output.design.with_constant_acid.acid_column_equals_intercept,"the added acid column is structurally aliased with the intercept");
console.log(JSON.stringify(output,null,2));
