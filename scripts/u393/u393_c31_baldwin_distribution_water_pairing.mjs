import fs from "node:fs";

const readCSV=path=>{
  const lines=fs.readFileSync(path,"utf8").trim().split(/\r?\n/),h=lines.shift().split(",");
  return lines.map(line=>Object.fromEntries(line.split(",").map((v,i)=>[h[i],v])));
};
const dRows=readCSV("data/transcribed/baldwin2018_figure2b_distribution_digitized.csv").map(r=>({element:r.element,M:+r.organic_lanthanide_conc_M_from_TableS4,D:+r.D_digitized_Fig2b,yPixel:+r.figure_y_pixel_center}));
const wRows=readCSV("data/transcribed/baldwin2018_table_s4_water_loading.csv").filter(r=>!r.element.startsWith("baseline")).map(r=>({element:r.element,M:+r.organic_lanthanide_conc_M,water:+r.water_conc_M,nitrate:+r.nitrate_conc_M,waterPerNitrate:+r.water_per_nitrate_reported}));
const fitLine=(x,y)=>{
  const mx=x.reduce((a,b)=>a+b,0)/x.length,my=y.reduce((a,b)=>a+b,0)/y.length;
  const slope=x.reduce((s,v,i)=>s+(v-mx)*(y[i]-my),0)/x.reduce((s,v)=>s+(v-mx)**2,0);
  const intercept=my-slope*mx;
  const residual=y.map((v,i)=>v-(intercept+slope*x[i]));
  return {intercept,slope,rmseLog:Math.sqrt(residual.reduce((s,v)=>s+v*v,0)/x.length)};
};
const interp=(rs,x,key)=>{
  const a=rs.slice().sort((p,q)=>p.M-q.M);
  for(let i=0;i<a.length-1;i++)if(a[i].M<=x&&x<=a[i+1].M){
    const t=(x-a[i].M)/(a[i+1].M-a[i].M);
    return a[i][key]+t*(a[i+1][key]-a[i][key]);
  }
  throw new Error("target outside interpolation domain");
};
const elements=["La","Pr","Sm","Gd"],target=0.014;
const byElement=elements.map(element=>{
  const d=dRows.filter(r=>r.element===element),w=wRows.filter(r=>r.element===element);
  if(d.length!==w.length)throw new Error("D/water point-count mismatch for "+element);
  const x=d.map(r=>r.M),y=d.map(r=>Math.log(r.D)),fit=fitLine(x,y);
  const waterPerNitrate=interp(w,target,"waterPerNitrate");
  return {
    element,n:d.length,organic_metal_range_M:[Math.min(...x),Math.max(...x)],
    logD_intercept:fit.intercept,logD_slope_per_M:fit.slope,
    logD_fit_RMSE:fit.rmseLog,D_at_0_014M:Math.exp(fit.intercept+fit.slope*target),
    water_per_nitrate_at_0_014M:waterPerNitrate,
    water_M_at_0_014M:interp(w,target,"water"),
    nitrate_M_at_0_014M:interp(w,target,"nitrate")
  };
});
const xw=byElement.map(x=>x.water_per_nitrate_at_0_014M), ylog=byElement.map(x=>Math.log(x.D_at_0_014M));
const fitWaterToD=indices=>{
  const mx=indices.reduce((s,i)=>s+xw[i],0)/indices.length,my=indices.reduce((s,i)=>s+ylog[i],0)/indices.length;
  const slope=indices.reduce((s,i)=>s+(xw[i]-mx)*(ylog[i]-my),0)/indices.reduce((s,i)=>s+(xw[i]-mx)**2,0);
  return {intercept:my-slope*mx,slope};
};
const waterDLeaveOneOut=byElement.map((held,j)=>{
  const fit=fitWaterToD(byElement.map((_,i)=>i).filter(i=>i!==j));
  const predicted=Math.exp(fit.intercept+fit.slope*xw[j]);
  return {heldout:held.element,observed_D:held.D_at_0_014M,predicted_D:predicted,relative_error:predicted/held.D_at_0_014M-1};
});
const waterDLOEORmseLog=Math.sqrt(waterDLeaveOneOut.reduce((s,r)=>s+Math.log(r.predicted_D/r.observed_D)**2,0)/waterDLeaveOneOut.length);
const base=byElement[0].D_at_0_014M;
const spearman=(a,b)=>{
  const rank=x=>x.map(v=>1+x.filter(w=>w<v).length);
  const ra=rank(a),rb=rank(b),ma=ra.reduce((s,x)=>s+x,0)/ra.length,mb=rb.reduce((s,x)=>s+x,0)/rb.length;
  const cov=ra.reduce((s,x,i)=>s+(x-ma)*(rb[i]-mb),0);
  return cov/Math.sqrt(ra.reduce((s,x)=>s+(x-ma)**2,0)*rb.reduce((s,x)=>s+(x-mb)**2,0));
};
const result={
  source:"Baldwin et al. 2018, DOI 10.1021/acscentsci.8b00223, Figure 2b digitized and paired by matching organic [Ln] points with Supporting Information Table S4",
  conditions:"0.25 M TODGA in n-dodecane; aqueous phase approximately 0.5 M NaNO3 and 0.001 M HNO3; separate single-lanthanide load series",
  digitization:{image_pixels:"552x825",plot_x_pixels:[81,543],plot_y_pixels:[461,789],log10_D_limits:[3,-1],estimated_vertical_pick_uncertainty_px:2,estimated_relative_D_uncertainty_pct:5.8},
  observations:dRows.length,
  common_organic_lanthanide_concentration_M:target,
  elements:byElement,
  separation_factors_relative_to_La:Object.fromEntries(byElement.map(x=>[x.element,x.D_at_0_014M/base])),
  rank_correlation_D_vs_water_per_nitrate_spearman:spearman(byElement.map(x=>x.D_at_0_014M),byElement.map(x=>x.water_per_nitrate_at_0_014M)),\n  exploratory_logD_vs_water_per_nitrate_LOEO:{predictions:waterDLeaveOneOut,RMSE_log:waterDLOEORmseLog},
  interpretation:"Digitized distribution ratios are approximate figure-derived observations, not tabulated raw measurements. At a common organic metal loading of 0.014 M, D rises La < Pr < Sm < Gd and water/nitrate also rises. This is a source-internal descriptive association. The exploratory four-element logD-versus-water/nitrate leave-one-element-out relation is weak and is not an out-of-source predictive validation.",
  limitations:[
    "D points were digitized manually from Figure 2b; vertical pixel uncertainty is approximately ±2 px (about ±5.8% on the logarithmic axis).",
    "Table S4 and Figure 2b point concentrations were paired by matching organic lanthanide concentrations; rounded table concentrations are used as x values.",
    "Only four elements have measurable concentrated-system D values; Dy and Tm aqueous concentrations were below detection and are censored, not zero.",
    "The exponential log-linear D(Morg) fit is a compact interpolation over the measured interval, not a mechanistic model.",
    "Spearman correlation n=4 is descriptive only."
  ]
};
if(dRows.length!==20||byElement.some(x=>x.n<4))throw new Error("digitized D table coverage check failed");
console.log(JSON.stringify(result,null,2));
