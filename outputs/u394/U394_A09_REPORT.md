# U394-A09 — Nobley–Jensen 2025 SI locator and extraction gate

Date: 2026-12-12

## Result

The SI is no longer an unknown/missing citation. Its official filename and direct PMC file route have been identified:

- Article: Nobley & Jensen, RSC Advances 2025, DOI `10.1039/d5ra06417a`.
- PMCID: `PMC12624398`; PMID: `41262329`.
- SI filename: `RA-015-D5RA06417A-s001.pdf`.
- PMC file URL: `https://pmc.ncbi.nlm.nih.gov/articles/instance/12624398/bin/RA-015-D5RA06417A-s001.pdf`.
- RSC landing page lists a 273 KB supplementary PDF; PMC lists 266 KB.
- Article data-availability statement identifies equilibrium distribution ratios and rate-constant data as being in the SI.

The official article/PMC page confirms the SI listing and filename. The available binary retrieval paths in this environment returned access/target-unreachable errors. Therefore **the PDF bytes have not been retrieved and no raw SI values have been transcribed**. This is a verified locator with an unresolved binary-access gate, not a completed SI data recovery.

## Main-article condition metadata captured for later joins

- Nd(III), TODGA/n-dodecane, DHOA or TBP modifiers.
- 22 °C; O/A=1:1; initial Nd=4.90 mM.
- TODGA dependence: 0.060–0.40 M TODGA, 0.50 M aqueous HNO3, modifier 0.25 or 1.0 M.
- Acid dependence: 0.20–3.0 M aqueous HNO3, 0.10 M TODGA, modifier 0.25 or 1.0 M.
- Modifier dependence: 0.10–1.0 M modifier at 0.10 M TODGA and 0.50 M HNO3.
- Triplicate extractions; organic phases pre-equilibrated twice with matching acid solution without Nd.

## Data handling protocol

When the SI bytes become available:
1. Preserve the original PDF and compute SHA-256 before extraction.
2. Inventory every table/figure and separate equilibrium D, UV/Vis speciation, and kinetic rate constants.
3. Transcribe all rows with modifier identity/concentration, acid concentration, TODGA concentration, initial Nd, phase ratio, temperature, replicate/error information, and source page/table.
4. Check the triplicate structure and reconstruct D from aqueous depletion only where raw initial/equilibrium values are actually provided.
5. Compare transcribed values against the published slope summaries as a consistency check, not as a substitute for raw values.
6. Keep DHOA, TBP, and unmodified blocks distinct; do not pool the source with Baldwin water-loading observations.

## Guardrail

No raw D values, no uncertainty estimates and no model fit are created in A09. The next scientific step is blocked on retrieving the actual PDF binary, not on knowing its filename or DOI.

## Classification

`U394_A09_OFFICIAL_SI_LOCATOR_VERIFIED; PDF_BINARY_ACCESS_BLOCKED; RAW_D_TRANSCRIPTION_NOT_YET_DONE`.
