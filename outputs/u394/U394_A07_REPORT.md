# U394-A07 — Baldwin source-conditioned design identifiability

Date: 2026-12-11
Branch: `research/u388-independent-parameters`

## Objective

Before fitting a coupled acid/water/metal model, test whether the Baldwin data actually contain independent variation sufficient to identify those effects. The analysis pairs the 20 Figure 2b digitized D observations for La, Pr, Sm and Gd with the **directly measured organic water concentrations** in SI Table S4 at matching organic metal loading. The derived water-per-nitrate quantity is deliberately not used as an independent predictor.

## Design matrix

A 12-column descriptive design was formed from:
- intercept;
- standardized (log_{10}[Ln]_{org});
- standardized directly measured ([H_2O]_{org});
- three element indicators (Pr, Sm, Gd; La reference);
- loading-by-element and water-by-element interactions.

Each column was normalized to unit Euclidean norm. The design has 20 observations, numerical rank 12 at relative thresholds (10^{-8}) and (10^{-6}), and a nonzero singular-value condition number of 28.22.

A separate acid-condition coefficient was then added. Baldwin's Figure 2b/SI Table S4 block has one fixed acid condition, so this added column is exactly proportional to the intercept. The augmented 13-column design therefore has one exact structural null direction; its smallest singular value is (9.98\times10^{-17}).

## Direct predictor coupling

The Pearson correlation between (log_{10}[Ln]_{org}) and directly measured organic water concentration across these 20 paired observations is:

\[
r=0.9334.
\]

This is strong within-source covariation. It means that loading and water concentration are not independently manipulated in this series; a fitted coefficient split between them would not establish independent causal effects. The correlation is not itself a mechanistic result.

## Actual remote validation

Added:
- `scripts/u394/u394_a07_baldwin_design_identifiability.mjs`
- `outputs/u394/U394_A07_BALDWIN_DESIGN_IDENTIFIABILITY.json`

GitHub Actions run `48821513081` completed successfully, including the full prior U393/U394 workflow and the new A07 design audit.

## Scientific conclusion

The Baldwin block can support within-source descriptive D/loading/water response curves for La/Pr/Sm/Gd. It cannot identify an acid-response coefficient because acid does not vary within the block. It also cannot cleanly separate independent water and loading effects because the two directly measured variables co-vary strongly.

This is a concrete design-based reason not to fit a free acid-water-metal model to Baldwin alone. A cross-source or crossed-condition dataset with independent acid and water variation is required.

## Limitations

- D is digitized from a plot, with estimated relative point-picking uncertainty about 5.8%.
- Only four elements have plotted D; Dy/Tm are censored/not plotted in Figure 2b.
- This is a structural design audit, not parameter fitting, a confidence interval, or a causal analysis.
- The source block has one solvent/acid/salt/temperature condition; it cannot supply the missing acid-response variation.

## Classification

`U394_A07_SOURCE_DESIGN_AUDIT_VALIDATED; ACID_EFFECT_NOT_IDENTIFIABLE_FROM_BALDWIN_BLOCK; WATER_LOADING_EFFECTS_STRONGLY_COUPLED`.
