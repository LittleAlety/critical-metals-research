# T1a Candidate Analysis — Phenanthroline Diamide (Different Scaffold)

## Chemical Relationship

**Paper:**
- `10.1039/d5qi01056j` — "The complexation and solvent extraction properties of a phenanthroline diamide extractant for trivalent actinide and lanthanide ions" (2025)

**Classification:** DIFFERENT_SCAFFOLD

---

## Why This Is Not a Matched Pair

**Phenanthroline diamide scaffold:**
```
           N
          / \
     N---/   \---N
        \     /
         \   /
          \ /
           C (aromatic)
          / \
     N—C=O   C=O—N
```

**Key differences from aliphatic diamides (MA/DOODA):**
1. **Aromatic backbone:** 1,10-phenanthroline tricyclic aromatic system
2. **Rigid preorganization:** Fixed N-N distance and chelate geometry
3. **Donor atoms:** N (aromatic) + O (amide) vs O (amide) only in MA/DOODA
4. **Coordination mode:** Bidentate chelation vs monodentate/bidentate in flexible diamides

**Not comparable to D16:**
- D16 uses aliphatic diamides (malonamide, diglycolamide, DOODA)
- Phenanthroline diamides are a different chemical class
- No structural series varying bridge atoms (CH₂ vs O vs S)

---

## MW Difference Assessment

**Cannot compute mw_diff** because:
- Different core scaffold (aromatic phenanthroline vs aliphatic chain)
- Not part of the MA → DOODA series
- MW comparison meaningless without structural homology

**Decision:** Mark as `DIFFERENT_SCAFFOLD` in EXTERNAL_SOURCES.csv.

---

## Potential Value

Despite not being a matched pair, this paper may contain:
- Phenanthroline diamide extraction data (relevant to D16 phenanthroline-containing extractants)
- Actinide/lanthanide selectivity data
- Comparison with TODGA or other N-donor extractants

**Access status:** OA_CANDIDATE (RSC open access)

---

## Relevance to D16

Moderate relevance for understanding phenanthroline-based extractants, but:
- Not part of the ether/no-ether matched pair series
- Cannot test H_ether hypothesis directly
- May inform broader ligand design principles
