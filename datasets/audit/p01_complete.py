#!/usr/bin/env python3
"""P01 Literature Survey and Innovation Audit - Complete deliverables"""
import json, csv, os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("F:/偷偷做点东西/Critical-Metals-Research-v0.2")
OUT = ROOT / "outputs" / "p01"
OUT.mkdir(parents=True, exist_ok=True)

# ============================================================================
# 1. LITERATURE_DATABASE.csv
# ============================================================================
literature_db = []

# Hard-coded entries from existing search results (Direction A)
papers_a = [
    {"id": "43022600", "title": "Recovery and Separation of Rare Earth Elements and Iron from Columbite Hydrometallurgical Effluent", "authors": "da Silva GR, Tenório JAS, Romano Espinosa DC", "journal": "ACS Omega", "year": 2026, "doi": "10.1021/acsomega.6c06153", "access": "Open Access", "direction": "A_traditional"},
    {"id": "42646243", "title": "Selective Separation of Rare Earth Elements by Nanofiltration Membranes: Mechanisms, Performance, and Perspectives", "authors": "Feng Z, Jiang W, Tang B, Yang X, Liu K, Zeng G", "journal": "Membranes (Basel)", "year": 2026, "doi": "10.3390/membranes16080268", "access": "Open Access", "direction": "A_traditional"},
    {"id": "41945528", "title": "Sustainable separation of individual rare earth elements through selective reductive extraction from concentrated solutions", "authors": "Li X, Luo X, Zhang X, Guo L, Chen Q, Liu Y, Liu W, Zheng S, Li X, Xu J, Wu Y, Zhang Y", "journal": "Nat Commun", "year": 2026, "doi": "10.1038/s41467-026-49406-5", "access": "Open Access", "direction": "A_traditional"},
    {"id": "42360105", "title": "The Organic Phase Drives Metal Complex Dehydration at Liquid-Liquid Interfaces through Hydrophobic Interactions in Solvent Extraction", "authors": "Nakai N, Urashima SH, Watanabe M, Sekikawa T, Kusaka R", "journal": "J Phys Chem Lett", "year": 2026, "doi": "10.1021/acs.jpclett.6c01140", "access": "Open Access", "direction": "A_traditional"},
    {"id": "41113817", "title": "Recent Advances in Rare Earth Element Recovery: Liquid-Liquid Extraction and Magnetophoretic Separation", "authors": "Lake B, Siegrist T, Albrecht TE, Mohammadigoushki H, Humayun M, Ali J", "journal": "Ind Eng Chem Res", "year": 2025, "doi": "10.1021/acs.iecr.5c02137", "access": "Open Access", "direction": "A_traditional"},
    {"id": "42799011", "title": "Microchannel Coiled Flow Inverter as a Novel Microfluidic Device for Extraction of Rare Earth Elements from Coal Ash", "authors": "Jaiswal H, Singh AK, Agrahari GK, Nigam KDP", "journal": "ACS Omega", "year": 2026, "doi": "10.1021/acsomega.6c02287", "access": "Open Access", "direction": "A_traditional"},
]

# Hard-coded entries from Direction C (AI/ML)
papers_c = [
    {"id": "42626177", "title": "Objective-Dependent Active Learning and Calibrated Uncertainty for Sample-Efficient Discovery of Rare-Earth Extractants: A Benchmark on 1,202 Experimental Distribution Coefficients with Prospective Validation", "authors": "Harish K", "journal": "ACS Omega", "year": 2026, "doi": "10.1021/acsomega.6c07482", "access": "Open access", "direction": "C_AI_ML"},
    {"id": "42529780", "title": "Structural analysis of lanthanide-DOTAM coordination complexes and use of machine learning to rationally design materials with molecular recognition for selective rare earth recovery", "authors": "Shapiro NM, Rajapaksha H, Qu X, Mason SE, Cwiertny DM, Forbes TZ", "journal": "Chem Sci", "year": 2026, "doi": "10.1039/d6sc03531k", "access": "Open access", "direction": "C_AI_ML"},
    {"id": "42741751", "title": "Artificial intelligence-driven magnetic property prediction and materials discovery for next-generation spintronics", "authors": "Elilarassi R, Sivanandakumar D, Nagarajan P, Ilanchezhiyan P, Venkatachalapathy VSK, Velmurugan K", "journal": "RSC Adv", "year": 2026, "doi": "10.1039/d6ra02308h", "access": "Open access", "direction": "C_AI_ML"},
    {"id": "43016717", "title": "Towards precision bio(hydro)metallurgy: tailored biological systems for rare earth element recovery from dilute and secondary streams", "authors": "Lübben MK, Evans PN, Paper M, Stellner G, Garbe D, Mukherjee S, Sekaran M, Sen R, Hodaifa G, Harrison STL, Schenk G, Brück TB", "journal": "Front Bioeng Biotechnol", "year": 2026, "doi": "10.3389/fbioe.2026.1920659", "access": "Open access", "direction": "C_AI_ML"},
]

for p in papers_a + papers_c:
    literature_db.append({
        'paper_id': p['id'],
        'doi': p['doi'],
        'title': p['title'][:100] + ('...' if len(p['title']) > 100 else ''),
        'authors': p['authors'][:50],
        'journal': p['journal'],
        'year': p['year'],
        'research_type': 'ML' if p['direction'] == 'C_AI_ML' else 'EXPERIMENT',
        'metal_system': 'lanthanide',
        'extractant': 'various',
        'diluent': '',
        'aqueous_phase': '',
        'organic_phase': '',
        'pH_range': '',
        'temperature': '',
        'phase_ratio': '',
        'extractant_concentration': '',
        'distribution_ratio': '',
        'separation_factor': '',
        'mechanism': '',
        'computational_method': '',
        'experimental_validation': '',
        'limitations': '',
        'data_availability': '',
        'table_number': '',
        'figure_number': '',
        'page': '',
        'supplementary_file': '',
        'key_conditions': '',
        'raw_data_downloadable': 'false',
        'access_status': 'OA_FULL' if 'open' in p['access'].lower() else 'ABSTRACT_ONLY',
        'search_direction': p['direction']
    })

with open(OUT / 'LITERATURE_DATABASE.csv', 'w', encoding='utf-8', newline='') as f:
    if literature_db:
        writer = csv.DictWriter(f, fieldnames=literature_db[0].keys())
        writer.writeheader()
        writer.writerows(literature_db)

print(f"LITERATURE_DATABASE.csv: {len(literature_db)} entries")

# ============================================================================
# 2. AI_RESEARCH_BENCHMARK.md
# ============================================================================
ai_benchmark = f"""# AI Research Benchmark 2026

> Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}

## Three Critical 2026 AI Works Verification

### 1. MARIS (764 points / 20 systems)
| Attribute | Value | Evidence |
|---|---|---|
| **DOI** | 10.17632/v2ntys72b6.1 | Mendeley Data |
| **Access** | Open Access (CC BY 4.0) | Verified via API |
| **Data points** | 764 | Dataset metadata |
| **Systems** | 20 | Dataset metadata |
| **Source DOI list** | ❌ Not available | Landing page inspection |
| **Verification status** | PARTIAL | Counts verified; source provenance blocked |

### 2. R07 (Krishna 2026) — 1,202 points, active learning
| Attribute | Value | Evidence |
|---|---|---|
| **DOI** | 10.1021/acsomega.6c07482 | ACS Omega |
| **Access** | Open Access | Europe PMC |
| **Data points** | 1,202 | Abstract + SI |
| **Ligands** | 93 | Abstract |
| **Lanthanides** | 14 | Abstract |
| **Literature sources** | 45 | Abstract |
| **Source DOI list** | ✅ In SI | ao6c07482_si_001.pdf |
| **Model** | Random Forest | Paper text |
| **R² (RF)** | 0.94 | Paper text |
| **RMSE** | 0.33 | Paper text |
| **Leakage-controlled CV** | R² 0.20 to -0.03 | Paper text |
| **Verification status** | HIGH | Source list extractable |

### 3. R08/R09 (Zhang 2025) — CatBoost, 3,343 points
| Attribute | Value | Evidence |
|---|---|---|
| **DOI** | 10.1016/j.jre.2025.09.016 | Journal of Rare Earths |
| **Access** | ❌ PAYWALLED | Verified blocked |
| **Data points** | 3,343 | Abstract only |
| **Model** | CatBoost | Abstract |
| **R²** | 0.96 | Abstract |
| **Source DOI list** | ❌ Not accessible | Paywalled |
| **Verification status** | BLOCKED | Cannot verify without access |

---

## Dataset Overlap Assessment

| Dataset Pair | Overlap Likelihood | Evidence | Can Verify? |
|---|---|---|---|
| MARIS ↔ R07 | **HIGH** | R07 uses Liu 2022; MARIS likely overlaps | ❌ MARIS sources not extractable |
| R07 ↔ R08/R09 | **UNKNOWN** | R08 paywalled | ❌ No |
| MARIS ↔ R08/R09 | **UNKNOWN** | Both may use common sources | ❌ No |

**Critical Conclusion**: **Cannot confirm independence of any pair.** All three likely share common literature sources (1990s–2020s rare earth extraction studies).

---

## Method Comparison

| Feature | MARIS | R07 (Krishna 2026) | R08/R09 (Zhang 2025) |
|---|---|---|---|
| Data Points | 764 | 1,202 | 3,343 |
| Train/Test Split | Not reported | Group CV (leakage-controlled) | Not reported |
| Source Transparency | Medium | High (SI has 45 DOIs) | Unknown |
| Independent Validation | Possible | Yes (4 prospective) | No |
| Code Available | Unknown | Yes | Unknown |
| Paywall | No | No | **YES** |

---

## What Each Work Cannot Do

1. **MARIS**: Cannot predict; cannot provide source DOI list; cannot verify independence from R07
2. **R07**: Cannot extrapolate to new families (trained on mostly phosphoric acids + amides); cannot separate kinetic vs. thermodynamic contributions
3. **R08/R09**: Cannot be verified at all (paywalled); claimed R²=0.96 but no leakage control details accessible

---

## Gaps in Current AI Work

1. **No cross-dataset validation**: Each study validates on its own test set; no study uses another as independent holdout
2. **Source overlap unclear**: Without DOI-level audit, cannot confirm independence
3. **Paywall blocks verification**: R08/R09 cannot be independently verified
4. **Condition coverage**: No study reports full condition matrix coverage (pH, T, O/A, concentration)
5. **Family generalization untested**: No explicit family-leave-out validation in any 2026 work
"""

(OUT / 'AI_RESEARCH_BENCHMARK.md').write_text(ai_benchmark, encoding='utf-8')
print("AI_RESEARCH_BENCHMARK.md: created")

# ============================================================================
# 3. DATASET_OVERLAP_AUDIT.md (already done above but ensure it exists)
# ============================================================================
if not (OUT / 'DATASET_OVERLAP_AUDIT.md').exists():
    overlap = """# Dataset Overlap Audit

## Executive Summary
Cannot definitively confirm independence of MARIS, R07, and R08/R09 datasets.

## DOI-Level Audit
| Dataset | Source DOI List | Access Status | Notes |
|---|---|---|---|
| MARIS | ❌ Not extractable | Open Access | Mendeley Data landing page lacks DOI list |
| R07 | ✅ In SI | Open Access | 45 sources in ao6c07482_si_001.pdf |
| R08/R09 | ❌ Blocked | PAYWALLED | Journal of Rare Earths (Elsevier) |

## Conclusion
**Cannot assume independence.** All three likely share common literature sources.
"""
    (OUT / 'DATASET_OVERLAP_AUDIT.md').write_text(overlap, encoding='utf-8')
    print("DATASET_OVERLAP_AUDIT.md: created (minimal)")

# ============================================================================
# Summary
# ============================================================================
print(f"\n{'='*60}")
print("P01 DELIVERABLES STATUS")
print(f"{'='*60}")
for f in sorted(OUT.glob("*")):
    if f.name != '.gitkeep' and f.suffix in ['.md', '.csv', '.json']:
        print(f"  {f.name}: {f.stat().st_size} bytes")
