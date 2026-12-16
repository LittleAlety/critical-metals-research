# U394-B07/B08 — Exact observational equivalence and a separating observable

## Theorem
In an ideal tracer system with independently buffered acid activity h, normalized ligand inventory T, K>0 and positive integer n, consider two different mechanisms.

A: ligand binds acid, LH=Kah, T=a+LH. A single organic metal state gives D=C a^n. The aqueous reference metal has no acid-dependent speciation.
B: ligand does not bind acid, a=T. The aqueous metal has n independent equivalent binding sites for an acid-associated neutral component X whose activity is h (or a proportional buffered activity absorbed into K). Its binding polynomial is Z=sum_{r=0}^n binomial(n,r)(Kh)^r. Only the reference aqueous state contributes to the organic extraction equilibrium D=C T^n/Z. This is a formal ideal binding model, not an assignment of actual nitrate/proton species or charges.

By the binomial theorem both give D=C T^n/(1+Kh)^n for every T,h>0. Thus every derivative of log D, every finite contrast, and every D-only likelihood with identical observation noise is identical. No amount of D-only sampling resolves this exact model pair. The claim is restricted to these model classes and buffered conditions; it is not a universal equivalence of arbitrary mechanisms.

## Separating observations
A predicts ligand-bound acid B=T Kh/(1+Kh) and free ligand a=T/(1+Kh); B predicts ligand-bound acid zero and a=T. Metal-associated acid in B scales with tracer metal inventory and vanishes in the tracer limit; bulk acid loading may contain background contributions that must be independently controlled. One calibrated ligand-bound acid or free ligand observation at positive Kh separates this pair in noiseless conditions. With bounded absolute measurement error e, a sufficient disjoint-interval condition is B>2e for acid loading or free ligand concentration. For unknown background, matched metal-free blanks and independent speciation are required. This is pairwise discrimination, not global parameter identifiability.

For log parameters (log C,log K), D-only sensitivities are (1,-n Kh/(1+Kh)); at fixed h their rank is one even with arbitrary T variation. Two distinct h values give rank two, but do not distinguish A from B. A calibrated bound fraction f=B/T supplies sensitivity (0,f(1-f)) in A, restoring local parameter rank at one h. Sensitivity peaks at Kh=1. Unknown n or calibration requires additional design.

## Numerical verification
5915 synthetic combinations (n=1..5, 13 ligand levels, 13 acid levels, 7 K levels) were executed in an independent JavaScript calculation. Maximum absolute log D discrepancy 1.4210854715202004e-14. Minimum bound fraction 9.99999000001e-7. These are not experimental fits. Reproduce with node scripts/u394/u394_b07_exact_equivalence.mjs.

## Implications for data
Woodhead acid loading can constrain reservoir binding only under its own phase and acid definitions; Baldwin water loading is not a direct measurement of ligand-bound acid. Nobley D slopes alone cannot separate this exact pair. Do not combine sources as if matched conditions. Next: audit actual source tables and matched blank availability, then test a source-conditioned likelihood with uncertainty and explicit nuisance backgrounds.
