# U394-B04 — Joint concavity of the open-reservoir single-state response

Let x=ln a_L, h=ln a_H, w=ln a_W, y=ln T_L. In an ideal tracer model with externally controlled acid/water activities, T_L=sum_s m_s K_s exp(m_s x+b_s h+c_s w), m_s>0, K_s>0. Include a free monomer to ensure existence for every positive inventory. Ligand-unit weights p_s are each term divided by T_L. Write z_s=(m_s,b_s,c_s), mu=E_p[z], C=Cov_p[z]. Then grad ln T_L=mu and Hessian ln T_L=C.

Along a straight path in (y,h,w) with direction v, x'=(v_y-mu_h v_h-mu_w v_w)/mu_m. Put d=(x',v_h,v_w). Twice differentiating the inventory gives x''=-d^T C d/mu_m. Thus for ln D=ln K+n x+r h+t w with n>0, H_D=-(n/mu_m) A^T C A, where A maps v to d. A is invertible (det=1/mu_m). H_D is negative semidefinite, and rank(H_D)=rank(C)=affine dimension of the active reservoir stoichiometries. This is a reservoir-state bound, not a metal-state count. Mixed entries may have either sign; their squared magnitude cannot exceed the product of the corresponding diagonal entries. Positive directional curvature falsifies this restricted model, not general thermodynamics.

## Validation
Synthetic inventory: (m,b,c,K)=(1,0,0,1),(2,0,0,2),(1,1,0,3),(2,0,2,0.4),(3,1,1,0.2). Executed 1617 states and four directions each using bisection inversion and central differences (step 0.001): 6468 negative, zero positive, maximum absolute discrepancy 5.97567493043627e-7 for x'' (equivalently n=1). Other n scale linearly. No experimental fit. Acid and water are open reservoirs, not finite conserved inventories; finite metal loading, changing activity coefficients and aqueous competing states are excluded.

## Next
Use measured free activities to test the joint curvature constraint; do not substitute analytical acid concentrations. Extend to closed acid/water inventories using full implicit differentiation; joint concavity need not survive that extension. Separate reservoir-state rank from metal-state rank.
