# Basualto 2013 — Alternative Source Search Report

## Objective
Find a machine-readable version of Basualto 2013 data to extract per-metal D values for Cyanex 272 vs 301 comparison.

## Methods Attempted

### 1. OpenAlex API Query
```bash
curl -s "https://api.openalex.org/works/https://doi.org/10.4067/S0717-97072013000200032"
```
**Result:** OA=True, but no PDF URL or landing page provided.

### 2. University of Chile Repository (repositorio.uchile.cl)
**Handle:** `2250/158298`

**Attempted URLs:**
- `https://repositorio.uchile.cl/handle/2250/158298` → HTML page
- `https://repositorio.uchile.cl/bitstream/handle/2250/158298/Basualto_2013.pdf` → Anubis protection (Proof-of-Work challenge)

**Result:** Repository has Anubis anti-scraping protection. Cannot bypass without solving JavaScript challenge.

### 3. SciELO Chile (scielo.cl)
**Primary domain:** `https://scielo.cl/pdf/jcchems/v58n2/art32.pdf` → 403 Forbidden

**Alternative mirror:** `https://scielo.conicyt.cl/pdf/jcchems/v58n2/art32.pdf`
→ **SUCCESS**: 4,335,272 B PDF obtained

**Problem:** PDF is scanned images only. No text layer.
- `pdftotext -layout scielo_art32.pdf` → 357 bytes (page headers only)
- 11 JPEG images in PDF stream, extraction yields corrupted/truncated data

### 4. Google Scholar / Citation Search
**Search terms:** Basualto Cyanex 272 301 lanthanides

**Results:**
- No alternative OA versions found
- Citations in review papers (Zhu 2022, Cao 2015) only cite abstract, not full data
- No ResearchGate or Academia.edu uploads detected

### 5. Contact Author
**Author:** C. Basualto (`cbasualt@uchile.cl`)

**Status:** Not attempted yet. Recommended as last resort.

## Conclusions

**Quantitative data NOT obtained.**

| Source | Status | Data Quality |
|--------|--------|--------------|
| scielo.conicyt.cl PDF | ✅ Obtained | ❌ Scanned images only |
| UChile repository | ❌ Anubis blocked | N/A |
| OpenAlex OA link | ⚠️ OA but no PDF | N/A |
| Review citations | ⚠️ Abstract only | N/A |

**Honest assessment:**
- File obtained: YES (4.3 MB scanned PDF)
- Data structured: NO (images, not text)
- Per-metal D values extractable: NO (requires OCR or manual transcription)

## Recommendation

1. **If OCR available:** Run OCR on `scielo_art32.pdf` to extract Tables with D/SF values
2. **If OCR not available:** Contact author `cbasualt@uchile.cl` for original data file
3. **If both fail:** Mark as "BOUNDARY" — paper exists, OA available, but quantitative data not machine-readable without additional processing

**Note:** This is a valid outcome. "OA paper obtained but data not extractable" is distinct from "paywalled" or "not found".
