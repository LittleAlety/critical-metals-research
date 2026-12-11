import fs from "node:fs";
import assert from "node:assert/strict";
const m=JSON.parse(fs.readFileSync("data/source_manifests/nobley2025_si_retrieval_manifest.json","utf8"));
assert.equal(m.status,"OFFICIAL_SUPPLEMENT_LOCATED_BINARY_NOT_YET_RETRIEVED");
assert.equal(m.source.pmcid,"PMC12624398");
assert.equal(m.supplementary.official_filename,"RA-015-D5RA06417A-s001.pdf");
assert.match(m.supplementary.official_pmc_file_url,/RA-015-D5RA06417A-s001\.pdf$/);
assert.match(m.supplementary.retrieval_status,/have not been extracted yet|not been extracted yet/i);
assert(m.guardrails.some(x=>x.includes("Do not infer SI raw D points")));
assert.equal(m.source.license,"CC BY-NC 3.0");
console.log(JSON.stringify({
 status:"NOBLEY_SI_LOCATOR_AND_PROVENANCE_GATE",
 filename:m.supplementary.official_filename,
 pmcid:m.source.pmcid,
 binary_retrieved:false,
 raw_values_transcribed:false,
 anti_inference_guardrails:m.guardrails.length
},null,2));
