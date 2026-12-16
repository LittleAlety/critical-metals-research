import json
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"/"u393"))
import u393_conditioned_reanalysis as analysis

class U393ConditionedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=analysis.main()

    def test_source_rows_and_no_pooling(self):
        self.assertEqual(self.result["n_acid_rows"],27)
        self.assertEqual(self.result["n_water_rows"],29)
        self.assertEqual(self.result["pooling_decision"]["woodhead_vs_baldwin"],"DO_NOT_POOL")

    def test_high_acid_exceeds_one_after_one_sd_stress(self):
        g=self.result["acid_groups"][-1]
        self.assertEqual(g["n_minus_reported_one_sd_gt_1"],9)
        self.assertGreater(g["minimum_minus_one_sd_ratio"],1)

    def test_shared_six_metal_loading_window_is_narrow_and_unbalanced(self):
        self.assertEqual(self.result["six_metal_common_loading_overlap_M"],[.007,.016])
        counts=[self.result["common_window_support_counts"][m] for m in ["La","Pr","Sm","Gd","Dy","Tm"]]
        self.assertEqual(counts,[1,1,2,2,2,4])

    def test_rounded_metal_equality_flags(self):
        total=sum(x["rounded_initial_equals_organic_n"] for x in self.result["water_groups"])
        self.assertEqual(total,15)

    def test_water_models_are_descriptive_and_not_binding_constants(self):
        self.assertTrue(any("not coordination numbers" in x for x in self.result["key_interpretation"]))

if __name__=="__main__": unittest.main()
