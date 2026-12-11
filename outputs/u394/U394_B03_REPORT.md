# U394-B03 — General ligand association theorem and identifiability boundary

For ideal tracer extraction D=C a^n, n>0, let the normalized ligand inventory be T=sum_m m K_m a^m with finite positive coefficients and monomer present. Define x=ln a, y=ln T and ligand-unit fractions p_m=m K_m exp(mx)/T. Then dy/dx=E_p[m] and d²y/dx²=Var_p(m). Inverting gives

d ln D/dy = n/E_p[m],
d² ln D/dy² = -n Var_p(m)/E_p[m]^3.

Consequently n/m_max <= apparent slope <= n; curvature is nonpositive, strictly negative if at least two distinct association orders have positive weights. Low/high activity limits are n and n/m_max. The weights are ligand-unit fractions, not aggregate number fractions.

## Falsification and limits
Positive curvature in log total ligand at fixed external activities falsifies this restricted single-metal-state, ideal, tracer, fixed-coefficient association-only model. Negative curvature does not identify association. A slope below n/m_max falsifies the same model if n and m_max are independently established. These tests do not extend automatically to finite metal loading, changing acid/water activities, nonideal coefficients or competing metal states.

## Exact observational equivalence
For any positive monotone D(T), choosing a(T)=(D(T)/C)^(1/n) reproduces the curve with a single metal state, but does not prove that the inferred reservoir is physically realizable. The finite positive polynomial inventory imposes additional constraints. Independent free ligand measurements allow testing ln D vs ln a for linearity; independent aggregate populations allow testing the predicted mean and variance directly. Neither measurement alone establishes molecular identity.

## Validation
The companion Node script checks 2020 synthetic cases (five inventories, four metal orders, 101 activity points), including monomer-only controls, using independent bisection inversion and central differences. CI is the execution authority; no experimental fit is claimed.

Next: extend the inventory to fixed acid/water reservoirs, then distinguish changing reservoir coefficients from genuine metal-state competition using independent loading data.
