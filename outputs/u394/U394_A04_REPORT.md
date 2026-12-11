# U394-A04 — Charge-balanced nitrate speciation and ionic-strength closure

Date: 2026-12-11
Branch: `research/u388-independent-parameters`

## Objective

Add explicit nitrate/counterion bookkeeping and an aqueous lanthanide nitrate speciation layer. This closes a key omission in A01-A03: earlier synthetic models did not enforce electroneutrality or represent nitrate association.

## Model

Aqueous components: neutral ligand (L), (H^+), water (W), (La^{3+}), (Pr^{3+}), (NO_3^-), and (Na^+).

The synthetic total inventory was selected to satisfy electroneutrality:

\[
\sum_j z_jT_j=0.
\]

For each aqueous species (s):

\[
c_s=\frac{\beta_s}{\gamma_s(I)}
\prod_j a_j^{\nu_{sj}},
\qquad
c_j^{free}=\frac{a_j}{\gamma_j(I)}.
\]

Global component balances include free components and all complexes. The ionic strength is updated self-consistently by the outer fixed-point iteration:

\[
I=\frac12\left(\sum_j z_j^2c_j^{free}
+\sum_s z_s^2c_s\right),
\qquad z_s=\sum_j\nu_{sj}z_j.
\]

Davies activity coefficients are evaluated at each outer iteration. The inner Newton solve uses fixed gamma at the current I.

## Included synthetic species

- Acid/ligand: (HL), (HNO_3).
- Background electrolyte: (NaNO_3).
- Metal nitrate association: (LaNO_3^{2+}), (La(NO_3)_2^+), (La(NO_3)_3), and corresponding Pr species.
- Ligand/water associates and illustrative La/Pr ligand–water complexes.

All formation constants are deliberately synthetic. They are not taken from a paper and are not intended as fitted chemical constants.

## Actual GitHub Actions validation

Added:
- `scripts/u394/u394_a04_charge_balanced_nitrate_speciation.mjs`
- `outputs/u394/U394_A04_CHARGE_BALANCED_SPECIATION.json`

Run `48818280362` initially exposed a genuine test-fixture error: nitrate inventory was 0.20 M but charge neutrality required 0.26 M. The input was corrected, not the assertion weakened. The corrected run `48818451266` completed successfully, including all preceding U393 and U394 tests.

Corrected run:
- Self-consistent ionic strength: (I=0.2987030\,M).
- Outer iterations: 36.
- Final fixed-point residual: (2.23\times10^{-13}\,M).
- Maximum component mass-balance residual: (3.47\times10^{-17}\,M).
- Input vs reconstructed charge-balance difference: (5.55\times10^{-17}\,eq\,L^{-1}).
- Conditional analytic Jacobian vs central finite difference at final fixed I: (2.20\times10^{-11}).
- Conditional Jacobian asymmetry: zero.

## Interpretation and limitations

The solver now enforces global charge balance and resolves a minimal aqueous nitrate association network with self-consistent ionic strength. This is a meaningful numerical infrastructure improvement.

However:
- All totals and formation constants are synthetic.
- Davies is only an approximate aqueous model, particularly for highly charged species; (I\approx0.299\,M) is within its nominal configured range but does not validate the chosen species constants.
- The reported Jacobian is conditional at fixed final I. It omits the derivative of gamma through the self-consistent ionic-strength equation; full response derivatives require implicit differentiation of the outer closure.
- No hydrolysis, competing anions, organic-phase transfer, or solvent-specific activity model is included.

## Next

U394-A05 should derive the full implicit response including (d\gamma/dI) and validate it against perturbations in total analytical inventories. U394-A06 should couple the aqueous nitrate/hydrolysis network to the organic extraction phase with charge-balanced interfacial/electrochemical partition conditions, rather than imposing independent charged-component partition coefficients.

## Classification

`U394_A04_CHARGE_BALANCED_AQUEOUS_SPECIES_AND_SELF_CONSISTENT_I_VALIDATED_SYNTHETICALLY; FULL_NONIDEAL_RESPONSE_AND_TWO_PHASE_CHARGE_BALANCE_OPEN`.
