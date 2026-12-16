# U393-B82 — joint interval witness
For each scenario, compute the forced-order lower bound on lambda and a background vector via the maximum of lower cones from forced predecessors. Then impose strict c_i<c_j whenever B_j-B_i>lambda|L_i-L_j|. These edges increase B strictly and are acyclic. A longest-path calculation with edge count determines the available uniform positive separation; construct c within its measured interval and verify every ordered pair directly. A valid witness at the lower bound certifies optimality for that scenario (up to numerical tolerance). This is not a general sufficiency theorem for arbitrary interval data. No mass balance or equilibrium constants are inferred. Source is existing transcription, blob 522c139cffc782daff69fd8b43b053f38bba2248; PDF freeze and blind transcription remain open. 24 scenarios executed in JavaScript; repository entry point and full suite not executed here. Error ranges are hypothetical, not confidence intervals.

|q|aqueous error|lambda|verified|
|---|---|---|---|
|1|0|0.48510000|true|
|1.25|0|0.19343333|true|
|1.5|0|0.00000000|true|
|2|0|0.00000000|true|
|1|0.01|0.48510000|true|
|1.25|0.01|0.19343333|true|
|1.5|0.01|0.00000000|true|
|2|0.01|0.00000000|true|
|1|0.03|0.48510000|true|
|1.25|0.03|0.19343333|true|
|1.5|0.03|0.00000000|true|
|2|0.03|0.00000000|true|
|1|0.04|0.45072286|true|
|1.25|0.04|0.16500857|true|
|1.5|0.04|0.00000000|true|
|2|0.04|0.00000000|true|
|1|0.05|0.00000000|true|
|1.25|0.05|0.00000000|true|
|1.5|0.05|0.00000000|true|
|2|0.05|0.00000000|true|
|1|0.1|0.00000000|true|
|1.25|0.1|0.00000000|true|
|1.5|0.1|0.00000000|true|
|2|0.1|0.00000000|true|
