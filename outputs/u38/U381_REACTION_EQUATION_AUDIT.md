# U381 — Reaction-Equation and Mechanism-Class Audit

**Status:** literature-grounded equation audit; no new experimental measurements  
**Branch:** `research/u38-speciation-thermodynamics-20261209`  
**Date:** 2026-12-09

## 1. Scope

This audit checks whether extraction reactions and apparent ligand orders used in the DGA literature can be placed in one thermodynamic framework without conflating distinct extractant classes or standard states.

## 2. Neutral DGA solvation extraction

A commonly used neutral DGA extraction reaction is:

`M^{3+}_{aq}+3NO_3^-{}_{aq}+nL_{org} \rightleftharpoons [M(NO_3)_3L_n]_{org}`

Charge check: +3 + 3(-1) + 0 = 0.  
Metal balance: one M on each side.  
Nitrate balance: three nitrate ions on each side.  
Ligand balance: n neutral ligand molecules on each side.

For an activity-based equilibrium constant:

`K_n^\circ = a_{[M(NO_3)_3L_n],org}/(a_{M^{3+},aq}a_{NO_3^-,aq}^3a_{L,org}^n)`

This is dimensionless only when all activities are defined relative to declared standard states. Concentration-form conditional constants inherit units/conventions and cannot automatically be compared across papers.

A source-specific isomeric-DGA study reports ligand-concentration slopes near 2 for La, Ce and Pr, and near 3 for the other lanthanides for ligand L(II). The paper describes these as 1:2 and 1:3 M:L species, respectively. It also invokes ionic activity coefficients and a temperature-dependent extraction constant. This is evidence for that ligand and protocol, not a universal DGA rule.

Source: Liu et al. (2022), DOI 10.1039/D1RA07020G:
- https://doi.org/10.1039/D1RA07020G
- https://pubs.rsc.org/en/content/articlehtml/2022/ra/d1ra07020g

## 3. Architecture-dependent neutral DGA complexes

A tripodal N-pivot DGA-family paper describes 1:2 metal:ligand complexes for its preorganized tripodal ligands and contrasts this with the commonly reported 1:3 TODGA complexes. The ligand architecture is materially different: multiple DGA arms are covalently joined in one ligand molecule. Therefore, molecular stoichiometry M:L cannot be compared naively with a monomeric DGA without also counting donor arms and accessible coordination sites.

Source: *Highly Efficient N-Pivot Tripodal Diglycolamide Ligands for Trivalent f-Cations*, DOI 10.1021/acs.inorgchem.9b00985:
- https://doi.org/10.1021/acs.inorgchem.9b00985
- https://ris.utwente.nl/ws/files/169836628/acs.inorgchem.9b00985.pdf

## 4. Acidic diglycolamic acids are not neutral DGA

Diglycolamic acid extractants can undergo deprotonation and cation exchange. A representative reaction has the form:

`M^{3+}_{aq}+3HA_{org} \rightleftharpoons MA_{3,org}+3H^+_{aq}`

This schematic equation is balanced for a monobasic acidic ligand HA and a neutral M(A)3 product; actual species can include additional neutral ligand molecules or other solvates.

For this mechanism class, proton activity is a reaction participant. The dependence of D on pH and free extractant differs from neutral nitrate solvation. These data must be kept in a separate mechanism stratum.

Source: *Selective Extraction of Light Lanthanides(III) by N,N-Di(2-ethylhexyl)-diglycolamic Acid...*, DOI 10.1021/acsomega.9b03241:
- https://doi.org/10.1021/acsomega.9b03241
- https://pmc.ncbi.nlm.nih.gov/articles/PMC6906934/

## 5. Acid loading, free ligand, and kinetics

Two protocol details are consequential:

1. A 2025 DGA speciation study states that the organic phase was not pre-equilibrated with acid and that equilibrium acid concentrations were titrated. Initial acid concentration therefore cannot be silently substituted for equilibrium acid activity.
   - https://pmc.ncbi.nlm.nih.gov/articles/PMC11956679/

2. A 2025 kinetic study of Nd(III)-TODGA extraction reports interfacial adsorption/desorption as rate-limiting steps, with fast association/dissociation equilibria involving TODGA, nitrate and nitric-acid adducts.
   - https://pubs.rsc.org/en/content/articlehtml/2025/ra/d5ra06672g

Consequently, a time-dependent D is not automatically an equilibrium distribution ratio, and nominal total ligand is not automatically free ligand activity.

## 6. Key identifiability result

If two neutral extracted species coexist:

`D=K_2a_L^2+K_3a_L^3`

at fixed nitrate activity and fixed activity-coefficient convention, then:

`n_{eff}=\frac{\partial\ln D}{\partial\ln a_L}=2+\frac{x}{1+x}`

where `x=(K_3/K_2)a_L`.

Thus:
- `2<n_eff<3` is possible without a fractional molecular stoichiometry.
- The crossover occurs at `a_L^*=K_2/K_3` under the declared activity convention.
- The maximum curvature of `ln D` versus `ln a_L` is 1/4 at equal species contributions.
- A straight-line fit over a narrow ligand range can hide the crossover and return a slope close to 2 or 3.

This derivation is a model consequence, not evidence that both species coexist in a particular experiment.

## 7. Audit rules

- Keep neutral DGA solvation, acidic diglycolamic-acid ion exchange, and kinetic studies as distinct mechanism classes.
- Never infer molecular stoichiometry solely from one apparent slope without checking free-ligand depletion, acid loading, and activity effects.
- Never convert a concentration-form K into standard Gibbs energy without a dimensionless standard-state definition.
- Do not compare `K_2` and `K_3` directly unless the activity powers and standard states are explicitly normalized.
- If two metals have different dominant ligand stoichiometries, do not subtract their conditional `log K` values as if they described the same balanced reaction.
- Preserve source-specific claims; do not generalize one paper's 1:2/1:3 assignment to all DGA systems.

## 8. Current verdict

**U381 verdict:** `MECHANISM_CLASSES_MUST_BE_STRATIFIED; APPARENT_SLOPE_NOT_EQUIVALENT_TO_UNIQUE_SPECIES_ASSIGNMENT`.

The literature supports multiple neutral DGA architectures and different apparent stoichiometries, and it separately supports acidic diglycolamic-acid ion exchange and interfacial kinetic effects. It does not yet establish a universal Gd-centred stoichiometric transition.
