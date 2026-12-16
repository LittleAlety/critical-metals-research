# U393 source verification addendum — direct primary-source checks

**Checked 2026-12-10 against the publisher/KIT-hosted PDFs.** This addendum verifies source context; it does not replace raw-byte archiving or blind retranscription.

## Woodhead et al. 2019
- DOI: 10.1080/07366299.2019.1625201
- Public KIT postprint/SI: https://publikationen.bibliothek.kit.edu/1000096463/80255065
- Main PDF, section “Extraction of Nitric Acid into TODGA”, pp. 9–10 (PDF pages 8–9): TODGA concentration 0.05–0.4 M, aqueous HNO3 0.1–8.7 M, Exxsol D80, temperatures 20 ± 0.5 °C, 22 ± 1 °C or ambient depending on laboratory.
- The paper states that organic-phase acidity up to 2.5 times TODGA concentration is observed at the highest acidities and says this implies adducts with at least a 3:1 HNO3:TODGA ratio. This is the authors’ inference from bulk loading, not direct molecular species identification.
- The paper summary lists fitted candidate HNO3:TODGA adduct ratios 4:1, 3:1, 2:1, 1:1 and 2:2 for its TODGA/diluent model. These are model components, not direct spectroscopic assignments.
- The U391-B Series 4 rows remain the specific 27-row subset used for our acid-load calculation; no claim is made that every Woodhead experimental series is represented.

## Baldwin et al. 2018
- DOI: 10.1021/acscentsci.8b00223
- Publisher SI PDF: https://s3-eu-west-1.amazonaws.com/pstorage-acs-6854636/11984150/oc8b00223_si_001.pdf
- SI methods, PDF pp. S2–S4: 0.25 M TODGA/n-dodecane pre-equilibrated with water; initial aqueous HNO3 0.001 M; equilibrium aqueous nitrate maintained at 0.5 M; equal 1 mL phases; 21 °C; at least one hour contact; metal measured by ICP-OES and water by Karl-Fischer.
- SI methods state duplicate analyses and estimated 2% uncertainty for ICP-OES metal and organic-water concentrations.
- SI pp. S6–S7, Table S4: direct organic water and lanthanide concentrations are reported alongside calculated nitrate and water/nitrate columns.
- The water-per-nitrate calculation subtracts a free-TODGA water correction, divides by three times the lanthanide concentration, and explicitly assumes (i) constant water associated with each free TODGA molecule and (ii) mononuclear neutral metal-TODGA complexes. It is therefore a model-derived quantity and must not be treated as an independent direct observation of coordination number.

## Consequences for U393
1. Woodhead high-acid loading is independently consistent with rejecting a sole 1:1 HNO3:TODGA accounting model for the total organic acid inventory. It does not identify the actual species distribution.
2. Baldwin directly measures total organic water and lanthanide concentrations, but its derived water/nitrate values are assumption-dependent.
3. The Woodhead and Baldwin experiments remain separate condition blocks. Their rows must not be jointly fit as one equilibrium experiment.
4. Raw PDF bytes and SHA256 are still **NOT_FROZEN**. Browser-readable PDF text does not equal retained binary provenance. A blind second transcription remains open.
