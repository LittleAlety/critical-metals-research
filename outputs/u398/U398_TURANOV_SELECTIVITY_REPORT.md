# U398 — Turanov 2023 selectivity double difference
Source: Turanov et al., Minerals 2023, 13, 736, DOI 10.3390/min13060736, https://www.mdpi.com/2075-163X/13/6/736 . Main-text sections 3.4–3.5, Figures 6, 7, 10 descriptions, not digitized figures or recovered SI. Methods: initial 2 micromolar each Ln except Pm, nominal A/O=1:1, 21 +/- 2 C, 1 h. Five reported Lu/La selectivity summaries transcribed. No per-metal raw D, uncertainty or original PDF hash recovered.

## Matched nominal feed contrast
4 M NH4NO3 feed, 0.01 M TODGA, DCE: SF_Lu/La 31.6 without added [N1888][Tf2N], 174 with 0.01 M additive. Ratio 5.50633; log double difference 1.70590. At nominal 294.15 K the conditional difference -RT ln(SF_modified/SF_base) is -4.17211 kJ/mol. This is an apparent selectivity free-energy contrast, not a measured standard-state transfer free energy of a specific species. A metal-independent multiplicative D correction cancels in SF and cannot explain these point estimates. No significance/CI claims because errors are not recovered. The measured compositions and microscopic mechanisms can differ despite matched nominal feed and total ligand. Reported endpoint synergy ratio 52.5/9.5=5.52632 differs by -0.362% relative from the SF ratio; this is internal consistency subject to rounded inputs and small IL-only extraction, not independent replication.

At 3 M HNO3, the reported neat IL SF=144, DCE +0.1 M IL SF=2630, nonane +1.1 M TBP +0.1 M IL SF=320. Ratios to neat 18.264 and 2.222, descriptive only; cannot combine with the 4 M ammonium nitrate condition or assign them to the same extraction reaction.

## Status
Independent source-conditioned selectivity contrast supports the need to permit metal-specific conditional medium effects. It does not identify how much of the contrast comes from activity, water, ligand, ion exchange or other effects. Raw S2–S10 tables still unavailable in retrieval, no independent water calibration. Do not pool with Kajan slopes, or use old Baldwin digitized D. Overall PARTIALLY_SUPPORTED.

Reproduce: node scripts/u398/u398_turanov_selectivity.mjs
Data: data/transcribed/turanov2023_main_text_selectivity.csv
Results: outputs/u398/U398_TURANOV_SELECTIVITY.json
