// U391-C2: deterministic model-free bounds from the U391-B transcription.
// Run: node scripts/u391/u391_c2_model_free_bounds.mjs
// These are inventory bounds and finite-difference diagnostics, not species assignments.
import {readFileSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
import {dirname, resolve} from 'node:path';

const here=dirname(fileURLToPath(import.meta.url));
const source=readFileSync(resolve(here,'u391_b_loading_pilot.mjs'),'utf8');

function extractLiteral(name) {
  const match=source.match(new RegExp('const '+name+'\\s*=\\s*(\\[[\\s\\S]*?\\]);'));
  if (!match) throw new Error('Cannot locate '+name+' array in U391-B transcription');
  return JSON.parse(match[1]);
}
const acid=extractLiteral('acid');
const water=extractLiteral('water');

function analyze(acidRows,waterRows) {
  if (acidRows.length!==27 || waterRows.length!==29) throw new Error('Unexpected U391-B row count');
  const metals=[...new Set(waterRows.map(r=>r[0]))];
  const waterDiagnostics=metals.map(metal=>{
    const rows=waterRows.filter(r=>r[0]===metal);
    const slopes=rows.slice(1).map((r,i)=>(r[4]-rows[i][4])/(r[3]-rows[i][3]));
    const violations=slopes.slice(1).filter((s,i)=>s>slopes[i]+1e-9).length;
    return {metal,n:rows.length,secant_slopes:slopes,concavity_violations:violations};
  });
  const acidDiagnostics=acidRows.map(r=>{
    const [initialAcid_M,todga_M,_aqueousAcid_M,organicAcid_M,errorPct]=r;
    const lowerOrganic=organicAcid_M*(1-errorPct/100);
    const minimumNonHL=Math.max(0,lowerOrganic-todga_M);
    return {
      initial_acid_M:initialAcid_M,todga_M:todga_M,
      error_adjusted_organic_acid_lower_M:lowerOrganic,
      minimum_non_HL_M:minimumNonHL,
      minimum_non_HL_fraction_of_lower_inventory:lowerOrganic>0?minimumNonHL/lowerOrganic:0,
      sole_HL_model_feasible:lowerOrganic<=todga_M
    };
  });
  const high=acidDiagnostics.filter(r=>r.initial_acid_M===5.872);
  return {
    classification:'MODEL_FREE_INVENTORY_BOUND_AND_SECANT_DIAGNOSTIC',
    uncertainty_note:'Reported error is the source paper model-estimated one-standard-deviation error, not a hard bound or calibrated joint confidence interval. Subtracting it once is a sensitivity stress test only.',
    source_provenance:{
      woodhead_doi:'10.1080/07366299.2019.1625201',
      woodhead_table:'Supporting information Table SI 2, Series 4, PDF pp. 25-26',
      woodhead_conditions:'Exxsol D80; ambient approximately 20-25 C; A/O=1',
      woodhead_error_definition:'one standard deviation from gPROMS heteroscedastic error model',
      baldwin_doi:'10.1021/acscentsci.8b00223',
      baldwin_tables:'Supporting Information Tables S1 and S4'
    },
    source_rows:{woodhead_acid:acidRows.length,baldwin_metal_water:waterRows.length},
    water:waterDiagnostics,
    acid:acidDiagnostics,
    high_acid_summary:{
      n:high.length,
      all_reject_sole_1to1_HL:high.every(r=>!r.sole_HL_model_feasible),
      minimum_non_HL_M:Math.min(...high.map(r=>r.minimum_non_HL_M)),
      maximum_non_HL_M:Math.max(...high.map(r=>r.minimum_non_HL_M)),
      minimum_non_HL_fraction:Math.min(...high.map(r=>r.minimum_non_HL_fraction_of_lower_inventory)),
      maximum_non_HL_fraction:Math.max(...high.map(r=>r.minimum_non_HL_fraction_of_lower_inventory))
    },
    interpretation:{
      secant_violations_are_not_mechanistic_breakpoints:true,
      secants_use_rounded_source_values:true,
      acid_bound_is_conditional_on_reported_total_organic_acid_and_TODGA_basis:true,
      one_sigma_adjustment_is_not_a_confidence_bound:true,
      non_HL_inventory_is_not_a_species_assignment:true,
      no_equilibrium_constants_or_coordination_numbers_estimated:true
    }
  };
}

const result=analyze(acid,water);
const out=resolve(here,'../../outputs/u391/U391_C2_MODEL_FREE_BOUNDS.json');
import {writeFileSync} from 'node:fs';
writeFileSync(out,JSON.stringify(result,null,2)+'\\n','utf8');
console.log(JSON.stringify(result,null,2));
