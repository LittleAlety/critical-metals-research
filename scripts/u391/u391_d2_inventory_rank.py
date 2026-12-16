"""U391-D2: inventory-observation stoichiometric rank audit.

This is a design/identifiability calculation only. Candidate species are hypothetical
stoichiometric columns, not assignments to either Woodhead or Baldwin experiments.
Run: python scripts/u391/u391_d2_inventory_rank.py
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np

# Columns are (HNO3 units, H2O units, TODGA units, metal units).
SPECIES = {
    "HL": (1,0,1,0),
    "H2L": (2,0,1,0),
    "HL2": (1,0,2,0),
    "H3L": (3,0,1,0),
    "H4L": (4,0,1,0),
    "H2L2": (2,0,2,0),
    "LW": (0,1,1,0),
    "LW2": (0,2,1,0),
    "ML2W": (0,1,2,1),
    "ML2W2": (0,2,2,1),
    "ML3W": (0,1,3,1),
}

OBSERVATIONS = {
    "H_inventory": (1,0,0,0),
    "W_inventory": (0,1,0,0),
    "L_bound_inventory": (0,0,1,0),
    "M_inventory": (0,0,0,1),
}

def rank_report(row_names):
    rows=np.asarray([OBSERVATIONS[n] for n in row_names],dtype=float)
    cols=list(SPECIES)
    stoich=np.asarray([SPECIES[n] for n in cols],dtype=float).T
    design=rows @ stoich
    rank=int(np.linalg.matrix_rank(design))
    singular=np.linalg.svd(design,compute_uv=False)
    return {
        "observations":row_names,
        "species_columns":cols,
        "matrix":design.tolist(),
        "rank":rank,
        "species_count":len(cols),
        "nullity":len(cols)-rank,
        "singular_values":singular.tolist(),
        "minimum_additional_independent_species_selective_observables_for_full_column_rank":len(cols)-rank,
    }

def main():
    cases={
        "acid_inventory_only":["H_inventory"],
        "acid_and_water_inventory":["H_inventory","W_inventory"],
        "acid_water_and_ligand_inventory":["H_inventory","W_inventory","L_bound_inventory"],
        "all_four_bulk_inventories":["H_inventory","W_inventory","L_bound_inventory","M_inventory"],
    }
    result={
        "classification":"HYPOTHETICAL_STOICHIOMETRIC_OBSERVABILITY_DESIGN_AUDIT",
        "species_are_hypothetical_candidates_not_experimental_assignments":True,
        "basis":["mol HNO3","mol H2O","mol TODGA","mol metal"],
        "cases":{name:rank_report(rows) for name,rows in cases.items()},
        "conclusion":{
            "bulk_inventories_do_not_resolve_individual_species":True,
            "even_four_bulk_inventories_have_nonzero_species_nullity":True,
            "additional_independent_spectroscopic_or_species_selective_observables_required":True,
            "equilibrium_law_and_activity_design_are_additional_constraints_not_in_this_linear_inventory_matrix":True,
            "not_a_fitted_extraction_model":True
        }
    }
    out=Path("outputs/u391"); out.mkdir(parents=True,exist_ok=True)
    (out/"U391_D2_INVENTORY_RANK_RESULTS.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))

if __name__=="__main__":
    main()
