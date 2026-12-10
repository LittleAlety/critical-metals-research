import os, sys, unittest
import numpy as np
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(ROOT,"scripts","u391"))
import u391_c1_water_response as m

class U391C1Tests(unittest.TestCase):
    def test_row_count_and_metal_groups(self):
        r=m.analyze()
        self.assertEqual(r["n_rows"],29)
        self.assertEqual([x["metal"] for x in r["results"]],["La","Pr","Sm","Gd","Dy","Tm"])
    def test_linear_slopes_reproduce_pilot(self):
        r=m.analyze()
        expected={"La":1.8743224085,"Pr":2.5840356027,"Sm":4.2472440945,
                  "Gd":4.6661721068,"Dy":4.4345047923,"Tm":4.4031339031}
        for row in r["results"]:
            self.assertAlmostEqual(row["baseline_047_linear_slope_mol_per_mol"],
                                   expected[row["metal"]],places=8)
    def test_heavy_lanthanide_saturating_fit_is_not_identified(self):
        r=m.analyze()
        for metal in ("Sm","Gd","Dy","Tm"):
            row=next(x for x in r["results"] if x["metal"]==metal)
            self.assertTrue(row["saturating_parameter_at_upper_bound"])
    def test_no_coordination_or_equilibrium_constant_claim(self):
        r=m.analyze()
        self.assertEqual(r["decision"],"DESCRIPTIVE_ONLY")
        self.assertTrue(r["interpretation"]["slopes_are_not_coordination_numbers"])
        self.assertTrue(r["interpretation"]["no_kW_or_species_fraction_estimated"])

if __name__=="__main__":
    unittest.main()
