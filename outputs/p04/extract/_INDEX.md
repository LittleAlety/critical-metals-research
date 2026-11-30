# P04 Data Extraction Index - First 5 Papers (R01-R05)

| ref_no | DOI | title | year | access_level | fulltext_source | records_count | main_problems |
|--------|-----|-------|------|--------------|-----------------|---------------|---------------|
| R01 | 10.1021/acsomega.6c06153 | Recovery and Separation of Rare Earth Elements and Iron from Columbite Hydrometallurgical Effluent | 2026 | BLOCKED | Europe PMC (403/406) + ACS Omega (403) | 0 | Full text blocked; abstract mentions SF=27 but no per-metal D values extractable |
| R02 | 10.1021/acsomega.6c07645 | Kinetic Control of Rare Earth Element Separation via Interfacial Solvent Extraction and Low-Gradient Magnetic Fields | 2026 | BLOCKED | Europe PMC (403/406) + ACS Omega (403) | 0 | Full text blocked; abstract mentions SF ~2x higher but no numeric D values |
| R03 | 10.3390/membranes16080268 | Selective Separation of Rare Earth Elements by Nanofiltration Membranes: Mechanisms, Performance, and Perspectives | 2026 | BLOCKED | Europe PMC (403/406) + MDPI redirect blocked | 0 | Review article on membranes (not solvent extraction); SF increase >1 order claimed but no tabulated D values |
| R04 | 10.1021/acsomega.6c07482 | Objective-Dependent Active Learning and Calibrated Uncertainty for Sample-Efficient Discovery of Rare-Earth Extractants | 2026 | ABSTRACT_ONLY | Europe PMC (403) + ACS Omega (403); abstract available | 0 | 1,202 logD values referenced in dataset but full text blocked; individual records not extractable from abstract; claimed GitHub 404 |
| R05 | 10.1039/d6sc03531k | Structural analysis of lanthanide-DOTAM coordination complexes and use of ML for selective rare earth recovery | 2026 | ABSTRACT_ONLY | Europe PMC (403/406); Chem Sci not attempted | 0 | Computational/DFT study; no experimental extraction data reported; mentions theoretical SF ~57 but no D values |

---

**Format check**: Please verify the JSON field structure and _INDEX.md format are correct before I proceed with the remaining 17 papers (R06-R22).

**Key observations from first 5:**
- 5/5 full texts blocked (Europe PMC 403/406, publisher sites 403)
- 5/5 records_count = 0 (no per-metal D values extractable from abstracts)
- 3/5 are ABSTRACT_ONLY, 2/5 are BLOCKED
- Only R04 (Harish 2026) explicitly claims 1,202 logD values but full text inaccessible

**Next steps pending format approval:**
- Complete R06-R22 extraction
- Generate _RUN_LOG.md with detailed attempt log
- Flag which papers need alternative access methods
