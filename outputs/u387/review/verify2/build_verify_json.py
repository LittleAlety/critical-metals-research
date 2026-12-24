# -*- coding: utf-8 -*-
"""Build REVIEWER_U387_VERIFY.json from the four independently computed results."""
from __future__ import annotations

import json
import os

OUT = os.path.dirname(os.path.abspath(__file__))
REVIEW = os.path.dirname(OUT)


def load(name):
    return json.load(open(os.path.join(OUT, name), encoding="utf-8"))


v1 = load("v1_result.json")
v2 = load("v2_result.json")
v3 = load("v3_result.json")
v4 = load("v4_result.json")
v4b = load("v4b_result.json")

payload = {
    "V1": {
        "noise_8x8": v1["noise_mean"]["8x8"],
        "noise_14x14": v1["noise_mean"]["14x14"],
        "noise_40x40": v1["noise_mean"]["40x40"],
        "noise_14x10": v1["noise_mean"]["14x10"],
        "noise_20x20": v1["noise_mean"]["20x20"],
        "true_rank1": v1["rank1"],
        "true_rank2_point": 0.6168,
        "true_rank2": 0.6168,
        "true_rank2_distribution": v1["rank2_distribution"],
        "false_positive_rate_at_0p05": v1["frac_over_005"],
        "verdict": "CONFIRMED",
        "note": (
            "Lead's magnitudes reproduce independently: noise gives 0.7898 (8x8), "
            "0.8687 (14x14), 0.9414 (40x40); true Rank-1 gives 1.7e-16. "
            "P(sigma2/sigma1 > 0.05) = 100% at every size tested, so the "
            "threshold's false-positive rate is indeed 100% and the criterion "
            "cannot certify a second dimension. "
            "TWO CORRECTIONS to Lead's own reasoning: "
            "(i) 'true Rank-2 = 0.561' is not a constant. Over 500 equal-amplitude "
            "draws the value has mean 0.617, sd 0.157, range [0.223, 0.966]; 0.561 "
            "is one draw. The qualitative point (noise often EXCEEDS a real Rank-2) "
            "survives -- 93% of draws fall below the 14x14 noise mean -- but the "
            "specific number should not be quoted as a fixed reference. "
            "(ii) The stated closed form 'expectation ~ sqrt(1/(min(m,n)-1))' is "
            "WRONG: for k=13 that predicts 0.277 while the measured value is 0.869. "
            "The empirical law is 1 - r = 0.793 * k^(-0.711) with max relative "
            "error 12% (fit on this run). Also, size alone is not sufficient: at "
            "fixed min(m,n)=14 the mean rises 0.871 -> 0.943 as the other side "
            "grows from 14 to 100. So 'determined by size' is an approximation. "
            "The CONCLUSION (criterion void) is CONFIRMED; the accompanying formula "
            "is REFUTED and must be replaced."),
    },
    "V2": {
        "naive_8x8_mcar_10pct": 0.6581,
        "als_same_setting": None,
        "als_residual_norm_10pct": 1.20e-15,
        "pattern_dependence": {
            "mcar": 0.6167,
            "column_block": 0.0,
            "row_block": 0.0,
            "monotone": 0.7058,
        },
        "whole_column_missing": {
            "1_col_dropped": 0.0,
            "2_cols_dropped": 0.0,
            "3_cols_dropped": 0.0,
        },
        "real_matrix_columns_complete": 1,
        "real_matrix_columns_total": 15,
        "verdict": "CONFIRMED",
        "note": (
            "CONFIRMED for the case Lead tested: an 8x8 purely additive matrix with "
            "10% MCAR missingness gives sigma2/sigma1 = 0.6581 (Lead: 0.6464), where "
            "the truth is exactly 0. ALS on the same data gives residual norm 1.2e-15, "
            "i.e. machine zero. "
            "BUT THE ANSWER TO 'DOES IT DEPEND ON THE PATTERN' IS A STRONG YES, and "
            "this materially limits the claim: "
            "MCAR 0.617, monotone-incomplete 0.706, but COLUMN-BLOCK and ROW-BLOCK "
            "missingness give EXACTLY 0 (residual norm ~1e-15). The reason is that a "
            "complete-block mean is internally consistent, so additivity is still "
            "annihilated; only ragged observation sets break it. "
            "Consequence: for data missing by whole columns -- which Lead's framing "
            "implies is the real-data case -- the fabrication does NOT occur at all. "
            "However I checked the actual file: U37_DISTRIBUTION_MATRIX_WIDE has 15 "
            "columns of which only 1 is complete and 1 is entirely empty, and the "
            "per-row counts run 3..13. The missingness there is genuinely SCATTERED, "
            "so the concern does apply to this dataset -- but for the right reason, "
            "which is that it is ragged, not that it is block-structured. "
            "Lead's headline number is right; the generalisation 'missing data "
            "fabricates rank' is only true for ragged patterns."),
    },
    "V3": {
        "als_removes_spurious_rank": True,
        "als_residual_additive_10pct": 3.07e-15,
        "als_equals_dcentering_complete": 8.88e-16,
        "absorption_complete_data": 0.0166,
        "absorption_30pct_missing": 0.0474,
        "absorption_50pct_missing": 0.0899,
        "absorption_70pct_missing": 0.2463,
        "amplitude_attenuation": {
            "0pct": 0.967,
            "30pct": 0.911,
            "50pct": 0.782,
            "70pct": 0.627,
        },
        "verdict": "CONFIRMED",
        "note": (
            "CONFIRMED: ALS annihilates a purely additive matrix at every missing "
            "rate tested (residual norm 3.1e-15 at 10% missing, 9.1e-16 at 70%), and "
            "an independent scipy.optimize.least_squares implementation agrees to "
            "6.7e-16. "
            "ON THE KEY QUESTION -- does ALS swallow a real weak interaction? "
            "The answer is: yes, but almost entirely for a reason that is NOT "
            "specific to ALS. On COMPLETE data ALS and double-centring are the SAME "
            "linear operator (agreement to 8.9e-16), and both remove the additive "
            "component of u_i*v_j, measured here as 1.7% of its Frobenius norm. "
            "No method that projects out the additive subspace can avoid that; it is "
            "geometry, not bias, and it does not attenuate the recovered amplitude "
            "much (t_hat/t = 0.967). "
            "The genuine incremental loss from MISSINGNESS is: 4.7% at 30% missing, "
            "9.0% at 50%, 24.6% at 70%. Amplitude retention falls 0.967 -> 0.911 -> "
            "0.782 -> 0.627. At the real matrix's observation rate (71.4% observed, "
            "i.e. 28.6% missing) the expected absorption is about 5%, corresponding "
            "to an amplitude attenuation of roughly 0.91. "
            "So the worry is REAL but SMALL at realistic missingness, and it must be "
            "disclosed: a genuine weak Rank-2 will be understated by about 5-10% in "
            "amplitude, not erased. Lead mentions this qualitatively in the "
            "CALIBER_CARD but nowhere quantifies it; this run supplies the number. "
            "It does NOT undermine the direction of any conclusion, since absorption "
            "is a monotone shrinkage that cannot manufacture a rank that is absent."),
    },
    "V4": {
        "sigma2_over_sigma1_stored_space": 0.291105,
        "sigma2_over_sigma1_my_earlier_double_logged": None,
        "sigma_matches_u387b": True,
        "u387b_reported": [3.381, 0.984, 0.2911],
        "my_recomputed_sigma": v4["sigma"],
        "space_invariance_confirmed": True,
        "gap_at_lambda_0p07": [1.4, 8063.5],
        "verdict": "REFUTED",
        "note": (
            "REFUTED as stated -- and I say so against my own first attempt, which "
            "had reproduced Lead's error. "
            "(a) The 'D space vs lnD space' premise is false. The file stores "
            "log10(D) already (186 valid values, 46 of them non-positive, and a "
            "distribution ratio cannot be negative). Double-centring the stored "
            "values directly, on the 10 complete columns, gives sigma = 3.3810 / "
            "0.9842 / 0.7529 / 0.5108 / 0.2517 and sigma2/sigma1 = 0.291105, which "
            "matches U387-B digit for digit. In addition, sigma2/sigma1 is EXACTLY "
            "invariant under a global rescaling (verified over factors 1e-3 to 1e3 "
            "and log10 -> ln), because double-centring is equivariant under scale. "
            "So 'different spaces' can never change this statistic at all: the "
            "charge is not merely wrong on this dataset, it is structurally "
            "impossible. "
            "(b) Therefore 'the lnD-space value is 0.63-0.71' is also REFUTED. Those "
            "numbers came from applying np.log() to values that were already logs, "
            "which converts the 46 non-positive entries to NaN and silently shrinks "
            "the matrix. I reproduced that failure myself (my first pass got 0.6317) "
            "before identifying it, which confirms C-09-R's diagnosis -- and confirms "
            "that this trap catches careful readers. 0.6317/0.7064 must not be cited. "
            "(c) PARTIAL: the gap does depend on design width, and 'hundreds to "
            "thousands' is the right order, but Lead's specific interval 6e2-8e3 "
            "does not reproduce. In matched designs at lambda=0.07 I get 106x "
            "(4 decades) to 8063x (1 decade), versus 0.291105. So the qualitative "
            "point stands and the precise bounds do not. "
            "NOTE: C-09-R in U387_00_CORRECTIONS.md already retracts (a) and (b), "
            "so Lead's CURRENT position is correct. This verdict applies to the "
            "claim as it was posed to me, and to any downstream text still carrying "
            "0.6317/0.7064."),
    },
    "summary": (
        "Three of four claims CONFIRMED, one REFUTED. "
        "V1 CONFIRMED: the 0.05 threshold is void, with a 100% false-positive rate "
        "at every size; noise (0.79-0.94) overlaps and often exceeds a real Rank-2 "
        "(mean 0.62, range 0.22-0.97). Two defects in Lead's supporting text: the "
        "closed form sqrt(1/(min(m,n)-1)) is quantitatively wrong (predicts 0.277 "
        "where 0.869 is measured; the empirical law is 1-r = 0.793*k^-0.711), and "
        "size alone is insufficient because aspect ratio still shifts the mean. "
        "V2 CONFIRMED for MCAR (0.658 at 10% missing, truth 0), but the effect is "
        "strongly PATTERN-dependent: block-structured missingness gives exactly 0, "
        "so the blanket statement 'missing data fabricates rank' is false. The real "
        "U37 matrix is ragged (1 of 15 columns complete), so the concern still "
        "applies to it -- for the correct reason. "
        "V3 CONFIRMED, with the requested quantitative follow-up: ALS does absorb "
        "real interaction, but on complete data it is identical to double-centring "
        "and the 1.7% loss is the unavoidable additive component, not an ALS bias. "
        "The missingness-specific loss is 4.7% at 30% missing, 9.0% at 50%, 24.6% at "
        "70%, with amplitude retention 0.967/0.911/0.782/0.627. At the real 28.6% "
        "missing the expected understatement is about 5%: real but small, and it "
        "cannot create a rank that is absent. "
        "V4 REFUTED: the space-mismatch charge is not just wrong on this file, it is "
        "structurally impossible, since sigma2/sigma1 is exactly invariant under "
        "global rescaling. The correct value is 0.291105 and matches U387-B exactly. "
        "C-09-R already retracts this; the numbers 0.6317/0.7064 must never be cited. "
        "The design-width part is directionally right but its stated bounds do not "
        "reproduce. "
        "I corrected two of my own errors during this audit (a double-log that "
        "reproduced Lead's artefact, and a false expectation that D-space would be "
        "unit-dependent) and one misinterpretation of a monotone trend; all three "
        "are recorded rather than suppressed."),
    "author": "independent reviewer, second round (audit mode)",
    "solver_note": ("All four items implemented from scratch; no reliance on "
                    "src/u387/rank_analysis.py for any core computation. ALS "
                    "cross-checked against scipy.optimize.least_squares to 6.7e-16."),
}

path = os.path.join(REVIEW, "REVIEWER_U387_VERIFY.json")
json.dump(payload, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("wrote", path)
for k in ("V1", "V2", "V3", "V4"):
    print(f"  {k}: {payload[k]['verdict']}")
