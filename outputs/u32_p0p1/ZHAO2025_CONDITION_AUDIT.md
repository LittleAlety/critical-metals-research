# P1 — Zhao 2025 Figure 6 condition audit

Source: Zhao et al., Nuclear Engineering and Technology 57(5) (2025), article 103379. DOI: https://doi.org/10.1016/j.net.2024.103379. KCI record: https://www.kci.go.kr/kciportal/landing/article.kci?arti_id=ART003185968.

## What is verified

- The published article is open access under a CC BY-NC-ND 3.0 licence, and the KCI landing page offers a PDF download control.
- The article studies two ligands: DMDEHDGA (alpha-branch, LI) and DMD2EHDGA (beta-branch, LII), in 40/60 (v/v) octanol/kerosene.
- The repository transcription contains 12 Fig.6 slope equations: six Ln metals × two branch positions.
- The current CSV condition string says [HNO3] = 3 M and [L] = 0.02 M, while the slope values are presently typed as ligand_order.

## Conflict that remains unresolved

If [L] = 0.02 M is genuinely fixed throughout Fig.6, then a fitted slope cannot be d(log D)/d(log[L]); the slope must refer to another varied quantity or the condition string has been copied from a different experiment. The source-level axis and caption are therefore essential. The KCI page's PDF download was successfully opened in a browser, but its generated PDF URL and page text were not exposed to the current extraction channel. The public abstract/metadata do not resolve the axis.

## Decision

Keep all 12 rows quarantined. Do not re-label them as ligand-order, acid-order, or use them in any pooled model until the original PDF's Fig.6 axis/caption and corresponding experimental paragraph are transcribed. The current 0.02 M condition must not be treated as verified for the slope experiment.

## Required extraction

1. Figure 6 axis labels and caption verbatim.
2. The corresponding experimental subsection: which variable was scanned and its exact range.
3. Fixed acid concentration, diluent composition, O/A ratio, temperature and metal concentration.
4. Confirm whether the equation is log D vs log[L], log D vs log[HNO3], or another transform.
5. Preserve the PDF SHA256 and page crop hash before updating the dataset.
