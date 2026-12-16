"""Regression tests for U391-C2 model-free loading diagnostics."""
import json
import pathlib
import subprocess
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]

class U391C2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run=subprocess.run(
            ["node","scripts/u391/u391_c2_model_free_bounds.mjs"],
            cwd=ROOT,text=True,capture_output=True,check=True
        )
        cls.result=json.loads(run.stdout)

    def test_source_row_counts(self):
        self.assertEqual(self.result["source_rows"]["woodhead_acid"],27)
        self.assertEqual(self.result["source_rows"]["baldwin_metal_water"],29)

    def test_high_acid_group_rejects_sole_hl_inventory(self):
        high=self.result["high_acid_summary"]
        self.assertEqual(high["n"],9)
        self.assertTrue(high["all_reject_sole_1to1_HL"])
        self.assertGreater(high["minimum_non_HL_M"],0.03)

    def test_secant_diagnostics_are_not_uniformly_concave(self):
        rows={r["metal"]:r for r in self.result["water"]}
        self.assertEqual(rows["Pr"]["concavity_violations"],0)
        self.assertGreater(rows["Sm"]["concavity_violations"],0)
        self.assertGreater(rows["Gd"]["concavity_violations"],0)

    def test_uncertainty_is_not_overstated(self):
        self.assertIn("not a hard bound",self.result["uncertainty_note"])
        self.assertTrue(self.result["interpretation"]["one_sigma_adjustment_is_not_a_confidence_bound"])
        self.assertTrue(self.result["interpretation"]["non_HL_inventory_is_not_a_species_assignment"])

if __name__=="__main__":
    unittest.main()
