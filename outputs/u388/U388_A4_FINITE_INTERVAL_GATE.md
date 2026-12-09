# U388-A4 — Finite-interval curvature gate and multivariate path identifiability
2026-12-10. Analytic extension of U388-A3; no new experimental coordinates.

## Sharp finite-interval test
For D=k_n a^n+k_(n+1) a^(n+1), with fixed positive coefficients, z=ln a, s=d ln D/dz=n+p, p=logistic(z+ln(k_(n+1)/k_n)). Thus logit(s-n)=z+constant. Two local slopes s1,s2 strictly inside (n,n+1) require a2/a1 = [(s2-n)/(n+1-s2)]/[(s1-n)/(n+1-s1)]. For any two z separated by h>=0, maximum slope change is tanh(h/4), attained when the interval is centered at crossover. Proof: logistic(t+h)-logistic(t) has derivative zero at t=-h/2, positive before and negative after, and tends to zero at both infinities.

Weighted regression slopes with positive weights are convex combinations of secants, hence lie between minimum and maximum local slopes over their data support. Consequently any two such regression slopes on subsets of a common activity interval of ratio R obey |b2-b1| <= tanh(ln R/4). This remains valid with overlapping subsets and different positive weights, for noiseless model predictions; measured slopes require uncertainty treatment.

## A3 application: TBP concentration split
A3 reports 0.25 M TBP low/high 2.43±0.13 / 2.90±0.06; 1 M TBP 2.00±0.12 / 2.57±0.14. Central differences 0.47 and 0.57 imply minimum free activity ratios exp(4 atanh(delta)) = 7.69 and 13.33 (approximately). Conservative endpoint differences 0.28 and 0.31 imply ratios 3.16 and 3.60. Endpoint bounds are conditional on both reported intervals covering the true slopes, not a joint 95% confidence statement. No assumption of independent regressions.

Nominal total ligand range 0.06–0.40 M has ratio 6.67; it is NOT the free activity ratio. Therefore neither block can be formally rejected on this basis. Recover free concentration coordinates and activity assumptions before applying gate. If R=6.67 were independently established for free activity, max difference would be tanh(ln(6.67)/4)≈0.442; both central differences exceed it but neither conservative endpoint difference does. This is a sensitivity scenario only.

## Multivariate theorem and path caveat
For D(z)=sum_j exp(b_j+nu_j dot z), p_j=exp(...)/D, gradient g=E_p nu, Hessian H=Cov_p(nu), positive semidefinite. For any direction v, v^T H v=Var(v dot nu) <= (max_j v dot nu_j-min_j v dot nu_j)^2/4. Along an experimental path z(t), d² ln D/dt²=z'ᵀ H z'+g·z''. Thus negative path curvature does not refute a positive-coefficient species model unless path acceleration and changing coefficients are controlled. Example D=exp(2z), z(t)=t-t², curvature -4 despite H=0. Along affine paths curvature is nonnegative. A single affine path identifies only projected exponents nu_j dot v and grouped amplitudes; any perturbation of nu_j orthogonal to v leaves the entire path invariant after intercept adjustment. This is structural nonidentifiability, not a sample-size problem. For multiple paths, full span of directions is necessary for recovering arbitrary exponent vectors but not sufficient for matching species across paths. For log selectivity, Hessian is a difference of covariances and need not be PSD.

## Reproducibility
Numerical check: use logistic(t)=1/(1+exp(-t)); for h in [0.1,1,2,4], scan t from -20 to 20 in steps 0.001 and compare max difference to tanh(h/4). Check at t=-h/2 analytically. Ratio function R(delta)=((1+delta)/(1-delta))^2. 
## Status
Analytic results conditional on fixed coefficients and free activities. No raw figure coordinates, no absolute K, no independent reviewer or repository regression tests. Next recover actual free-activity interval and uncertainty; test the finite-interval gate before fitting M23. No main modification.
