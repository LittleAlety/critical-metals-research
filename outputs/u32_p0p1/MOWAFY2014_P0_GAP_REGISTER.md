# P0 source recovery register — Mowafy & Mohamed 2014

Status: PARTIALLY RECOVERED; numeric Table 2 and Fig.5–7 traces remain blocked.

Tracked repository already contains:
- PLAN_E/g88_mowafy_audit/MOWAFY_AUDIT.md: Table 1 audit, figure captions, OCR snippets. It records Fig.5 La, Fig.6 Nd, Fig.7 Eu, each at 1/3/5 M HNO3, TDDGA in toluene, 25±0.5 C.
- PLAN_E/g89_mowafy_verify/MOWAFY_CONDITION_VERIFY.md: verifies Table 1 vs Fig.4 conditions and quotes the Table 2 heading.
- PLAN_E/g95_mowafy_t1/page2_raw.txt and page3_raw.txt: extracted text for printed pp.19–20 (Table 1 and experimental details).
- scripts/pe_g88_mowafy_audit.py, scripts/pe_g89_mowafy_verify.py, scripts/pe_g95_mowafy_t1_verify.py: refer to a PDF at a local Windows F:/.../scihub/... path.

Absent from the tracked repository manifest:
- Original 7-page PDF itself.
- Page 5 image/scan (printed p.22) containing Table 2 and Figs.5–7.
- Numeric transcription of Table 2 and plotted points for Figs.5–7.
- Source PDF/page-crop hash.

Thus the existence of concentration scans is confirmed, but they are not recoverable as numeric observations from the tracked repository alone. No points or slope values have been guessed. The companion CSV template records the six extraction targets.

An additional attempt to fetch the official DOI/ScienceDirect route was blocked by the publisher's bot challenge; no numeric table or plot data were exposed. This does not imply the article is unavailable through an institutional subscription or local copy.

Needed artifact: exact original 7-page Mowafy & Mohamed 2014 PDF or high-resolution printed p.22 scan, with source PDF SHA256. Then extract Table 2 first (3 metals × 3 acidities) and digitize each Fig.5–7 separately (1/3/5 M curves), using two independent digitization passes and calibration/error audit.

Do not merge Fig.4 (n-dodecane) into Table 1/Figs.5–7 (toluene). Public source metadata confirms D as a function of HNO3, DGA concentration and temperature, and La/Nd/Eu stoichiometry at different HNO3 concentrations, but accessible public metadata does not expose Table 2 numbers: https://doi.org/10.1016/j.seppur.2014.03.005.
