# U393-B8.1 — constructive coupling feasibility

For fixed aqueous concentrations, let l_i=max(0,H_i^- - q L_i), u_i=H_i^+. A background monotone in c and lambda-Lipschitz in L must obey B_i-B_j <= lambda |L_i-L_j| whenever c_i<=c_j. These inequalities are also sufficient: B(c,L)=max(0,max_{i:c_i<=c}(l_i-lambda |L-L_i|)), with an empty maximum taken as zero, is monotone and Lipschitz and lies in every observation interval if all pairwise inequalities hold. Thus the previous necessary bound is exact at fixed c. For uncertain c, only forced order edges are retained; the resulting finite feasibility witness is a relaxation, not proof of a joint physical realization. No activity law or species assignment is inferred.

Input blob 522c139cffc782daff69fd8b43b053f38bba2248. All 20 cases checked for upper bounds and edge residuals in JavaScript. The committed Node entry point and full repository tests have not been run here. Source PDF freeze and independent transcription remain open.

| aqueous error | q | minimum lambda (fixed order or relaxed) |
|---|---|---|
| 0 | 1 | 0.4851000000000001 |
| 0 | 1.25 | 0.19343333333333335 |
| 0 | 1.5 | 0 |
| 0 | 2 | 0 |
| 0.01 | 1 | 0.4851000000000001 |
| 0.01 | 1.25 | 0.19343333333333335 |
| 0.01 | 1.5 | 0 |
| 0.01 | 2 | 0 |
| 0.03 | 1 | 0.4851000000000001 |
| 0.03 | 1.25 | 0.19343333333333335 |
| 0.03 | 1.5 | 0 |
| 0.03 | 2 | 0 |
| 0.04 | 1 | 0.4507228571428571 |
| 0.04 | 1.25 | 0.16500857142857148 |
| 0.04 | 1.5 | 0 |
| 0.04 | 2 | 0 |
| 0.05 | 1 | 0 |
| 0.05 | 1.25 | 0 |
| 0.05 | 1.5 | 0 |
| 0.05 | 2 | 0 |
