# U394-B01 — Inventory-coordinate curvature (2026-12-12)
Parallel workstream while A09 SI retrieval is blocked; no experimental fit.
Let x=ln a, c_s=exp(b_s+nu_s·x), T=sum_s nu_s c_s, J=sum_s c_s nu_s nu_s^T. For a path ln T(t)=ln T(0)+tv, differentiate conservation:
J u=T⊙v, J w=T⊙v²−sum_s nu_s c_s (nu_s·u)², where u=x', w=x''.
For f=ln D=ln Z_org−ln Z_aq, g=mean_org−mean_aq and H=Cov_org−Cov_aq. Then f''=u^T H u+g^T w. Thus inertia bounds in independent activity coordinates cannot be transferred to analytical inventory coordinates without the acceleration correction.
J is positive definite if positive-concentration species span the component space. This is a restricted ideal positive-species model; charge constraints, activity coefficients, and phase-specific conservation require an augmented implicit system.
The script scripts/u394/u394_b01_inventory_curvature.mjs compares the analytic directional curvature with full nonlinear re-solves on a 10×10 grid, four directions per point. Its synthetic inventory and probe partition functions are illustrative, not a coupled experimental extraction model. No raw Nobley SI observations are used.
Acceptance: 400 directions, maximum absolute finite-difference discrepancy <1e-5; at least one negative directional curvature. Remote execution pending at initial commit. Negative curvature alone does not establish the acceleration term as its cause; the aqueous covariance can also contribute.
Next: isolate the acceleration term with a single-state probe, then generalize to the A05/A06 augmented systems and source-specific data.
