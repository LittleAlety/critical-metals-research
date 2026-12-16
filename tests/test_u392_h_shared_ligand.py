import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"/"u391"))
from u392_h_shared_ligand import run, MODELS, ratio_bounds, matrix

class U392HTests(unittest.TestCase):
    def test_all_candidate_models_include_explicit_free_ligand(self):
        self.assertTrue(all("L_free" in names for names in MODELS.values()))

    def test_bulk_H_W_L_do_not_certify_positive_B_loading(self):
        r=run()
        for model in r["models"].values():
            self.assertEqual(model["selectivity_without_metal_observation"]["status"],
                             "DENOMINATOR_NOT_STRICTLY_POSITIVE")

    def test_metal_inventory_bounds_are_speciation_invariant(self):
        r=run()
        intervals=[v["selectivity_with_metal_observations"] for v in r["models"].values()]
        ref=intervals[0]
        for item in intervals[1:]:
            self.assertAlmostEqual(item["lower"],ref["lower"],places=8)
            self.assertAlmostEqual(item["upper"],ref["upper"],places=8)

    def test_output_is_explicitly_synthetic(self):
        self.assertEqual(run()["classification"],
                         "SYNTHETIC_SHARED_LIGAND_AND_MODEL_ENVELOPE_AUDIT")

if __name__=="__main__": unittest.main()
