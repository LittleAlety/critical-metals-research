import fs from "node:fs";

const path = "data/transcribed/baldwin2018_table_s4_water_loading.csv";
const lines = fs.readFileSync(path, "utf8").trim().split(/\r?\n/);
const header = lines.shift().split(",");
const rows = lines.map(line => {
  const v = line.split(",");
  return Object.fromEntries(header.map((k,i)=>[k,v[i]]));
}).filter(r => !r.element.startsWith("baseline")).map(r => ({
  id:r.sample_id, element:r.element, water:Number(r.water_conc_M),
  metal:Number(r.organic_lanthanide_conc_M), nitrate:Number(r.nitrate_conc_M),
  waterPerNitrate:Number(r.water_per_nitrate_reported)
}));
const baseline = 0.046;
const elements = ["La","Pr","Sm","Gd","Dy","Tm"];
const fitSlope = data => data.reduce((s,r)=>s+r.metal*(r.water-baseline),0) /
  data.reduce((s,r)=>s+r.metal*r.metal,0);
const rmse = (data,predict) => Math.sqrt(data.reduce((s,r)=>s+(r.water-predict(r))**2,0)/data.length);
const byElement = elements.map(element => {
  const g=rows.filter(r=>r.element===element), h=fitSlope(g);
  const loo=g.map((r,i)=>{
    const train=g.filter((_,j)=>j!==i), hh=fitSlope(train);
    return (r.water-(baseline+hh*r.metal))**2;
  });
  return {
    element,n:g.length,h_water_per_metal:h,
    rmse_M:rmse(g,r=>baseline+h*r.metal),
    loo_rmse_M:Math.sqrt(loo.reduce((a,b)=>a+b,0)/loo.length),
    water_per_nitrate_min:Math.min(...g.map(r=>r.waterPerNitrate)),
    water_per_nitrate_max:Math.max(...g.map(r=>r.waterPerNitrate))
  };
});
const hCommon=fitSlope(rows);
const rmseCommon=rmse(rows,r=>baseline+hCommon*r.metal);
const rmseGroup=rmse(rows,r=>baseline+byElement.find(x=>x.element===r.element).h_water_per_metal*r.metal);
const globalLoo=rows.map((r,i)=>{
  const train=rows.filter((_,j)=>j!==i), h=fitSlope(train);
  return (r.water-(baseline+h*r.metal))**2;
});
const out={
  source:"Baldwin et al., ACS Central Science (2018), DOI 10.1021/acscentsci.8b00223, Supporting Information Table S4",
  baseline_M:baseline, observations:rows.length, elements:byElement,
  common_slope:hCommon,common_slope_rmse_M:rmseCommon,
  element_specific_slope_rmse_M:rmseGroup,
  common_slope_LOO_RMSE_M:Math.sqrt(globalLoo.reduce((a,b)=>a+b,0)/globalLoo.length),
  interpretation:"Descriptive fixed-baseline loading slopes only; not equilibrium constants, coordination numbers, or distribution ratios. Source reports no pointwise error bars in Figure 3a; Table S4 gives rounded concentrations."
};
if(rows.length!==29 || elements.some(e=>!byElement.find(x=>x.element===e))) throw new Error("source table row-count or element coverage mismatch");
console.log(JSON.stringify(out,null,2));
