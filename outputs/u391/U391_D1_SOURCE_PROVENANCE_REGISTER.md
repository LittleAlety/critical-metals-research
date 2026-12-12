# U391-D1 — source provenance and duplicate-audit register

Status: **PARTIAL**. Bibliographic and table/page provenance is now recorded. Raw source bytes and SHA256 remain unavailable in the current execution environment, so neither source is declared byte-frozen.

| Dataset | DOI / primary source | Table and rows | Conditions / source notes | Raw-byte SHA256 |
|---|---|---|---|---|
| Woodhead et al. 2019 | 10.1080/07366299.2019.1625201; KIT postprint https://publikationen.bibliothek.kit.edu/1000096463/80255065 | Supporting Information Table SI 2, Series 4; 27 rows | TODGA/Exxsol D80; Series 4 ambient approx. 20–25 °C; A/O=1. Estimated error is one SD from the gPROMS heteroscedastic model. | NOT_FROZEN |
| Baldwin et al. 2018 | 10.1021/acscentsci.8b00223; ACS article https://doi.org/10.1021/acscentsci.8b00223; SI PDF URL recorded in U391-B report | SI Tables S1/S4; 29 metal-containing rows and two water blanks | 0.25 M TODGA/n-dodecane, pre-equilibrated with water; initial HNO3 0.001 M and equilibrium aqueous nitrate maintained at 0.5 M; 21 °C; equal phase volumes; at least 1 h contact. Metal measured by ICP-OES and organic water by Karl-Fischer; duplicate analyses; source-estimated uncertainties 2% for each. Published water/nitrate ratio is model-derived and excluded from independent observation set. | NOT_FROZEN |

## Retrieval and transcription status

- Woodhead: the public KIT postprint/SI PDF is browser-readable. Table SI 2 Series 4 values and the Series 4 condition note were checked against the U391-B transcription. The paper summary states that its preferred acid/TODGA model considers 4:1, 3:1, 2:1, 1:1 and 2:2 acid:TODGA adducts; these are fitted/predicted species, not direct spectroscopic assignments.
- Baldwin: U391-B records direct visual inspection of SI table cells and joins Tables S1/S4 by exact sample ID. The earlier PLAN U 2.0 note documented a failed SI retrieval attempt; U391-B is a later recovery and supersedes that historical access status for these 29 transcribed rows. Raw PDF bytes still need to be retained and hashed.
- U391-B contains 27 + 29 = 56 transcribed observations. The two water blank values are 0.046 and 0.047 M; they are not metal-containing rows.
- A path-level inspection found an earlier Baldwin orthogonal-evidence note and script, but those contain article-body summaries rather than the 29-row SI transcription. This is not a complete semantic duplicate audit of all repository datasets.

## Important uncertainty qualification

The Woodhead “estimated error” is a model-estimated one-standard-deviation value. Subtracting it once is a sensitivity stress test only. It is not a hard lower bound, confidence interval, or joint uncertainty propagation. The acid inventory excess therefore rejects sole 1:1 HL accounting conditional on the reported concentration basis and this error stress test; it does not identify the chemical identity of the remaining acid.

## Remaining closure gates

1. Acquire and retain the exact Woodhead and Baldwin SI PDF bytes in an approved repository location; record file size, source URL, retrieval date and SHA256.
2. Perform an independent second transcription from the retained files, blind to the existing numeric arrays.
3. Compare row keys and values against all repository tables, not only filenames or DOI search hits.
4. Record every discrepancy and resolve it before adding either dataset to a frozen benchmark.

Until these gates close, use the status **SOURCE_TRANSCRIBED / RAW_BYTES_NOT_FROZEN**.


## Baldwin SI direct verification addendum

The exact supporting-information PDF is browser-readable at:
https://s3-eu-west-1.amazonaws.com/pstorage-acs-6854636/11984150/oc8b00223_si_001.pdf

Relevant source locations:
- SI Table S1: PDF p. S3, sample IDs and initial aqueous compositions.
- Methods: PDF pp. S2–S4, pre-equilibration, 21 °C, at least one hour contact, ICP-OES and Karl-Fischer methods, duplicate analyses and 2% estimated uncertainties.
- Water/nitrate calculation and its assumptions: PDF p. S6.
- SI Table S4: PDF p. S7, all 29 metal-containing organic water/metal rows and two blanks.

This supersedes the historical SI-access failure noted in PLAN U 2.0 Week 1. The original bytes still have not been retained in the repository, so SHA256 remains NOT_FROZEN.

## Existing checksum-file scope

The existing `outputs/u391/SHA256SUMS` file contains hashes for four earlier U391-A text/code artifacts only. It does not hash the Woodhead or Baldwin source PDFs, nor does it cover all U391-B/C/D artifacts. It must not be cited as evidence that either primary source is byte-frozen.
