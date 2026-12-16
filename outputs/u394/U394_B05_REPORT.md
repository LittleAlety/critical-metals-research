# U394-B05/B06 — Closed-reservoir curvature and counterexample

For ideal neutral association L+H ⇌ LH, let a,b,c be normalized free ligand, free acid and complex concentrations, c=Kab. Inventories L=a+c, H=b+c are both closed. Metal is a tracer with D=C a^n (n>0). No additional metal state is needed.

The log-activity Jacobian is J=[[a+c,c],[c,b+c]], positive definite since det J=ab+c(a+b)>0. For log-inventory path (ln L,ln H)+t(p,q), first response (u,v)=J^{-1}(Lp,Hq). Second response (w,z)=J^{-1}(Lp²-au²-c(u+v)²,Hq²-bv²-c(u+v)²). Observed ln D curvature is nw. This is a special case of B01, now explicitly contrasted with B04.

At K=H=L=1, a=b=(sqrt(5)-1)/2, c=1-a. Along ligand inventory only, w=0.08944271909999159=1/(5 sqrt(5)); at L=10,H=K=1, w=-0.07542928274545567. Both signs occur with the same single metal state and the same reservoir chemistry. Direct central differences at step 0.001 give 0.0894426999131781 and -0.07542928148751571 respectively. These are synthetic, not TODGA fits.

Physical interpretation: finite acid inventory saturates as ligand increases; the free ligand response need not be concave. B04's open-acid constraint cannot be used in closed analytical concentration coordinates. Neither positive nor negative observed curvature alone establishes multiple metal states.

The accompanying script checks 5292 directional derivatives over 1323 synthetic states, including mixed directions. Grid verification is distinct from the exact counterexample. No experimental inference, no new data recovery. Next: independent free ligand and acid loading measurements, with source-specific inventory and phase-volume definitions.
