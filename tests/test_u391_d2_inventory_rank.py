import pathlib, subprocess, json, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class U391D2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r=subprocess.run(["python","scripts/u391/u391_d2_inventory_rank.py"],cwd=ROOT,
                         capture_output=True,text=True,check=True)
        cls.data=json.loads(r.stdout)
    def test_rank_grows_with_independent_bulk_inventories(self):
        c=self.data["cases"]
        ranks=[c[k]["rank"] for k in ("acid_inventory_only","acid_and_water_inventory",
            "acid_water_and_ligand_inventory","all_four_bulk_inventories")]
        self.assertEqual(ranks,[1,2,3,4])
    def test_bulk_inventories_still_leave_species_nullity(self):
        c=self.data["cases"]["all_four_bulk_inventories"]
        self.assertEqual(c["species_count"],11)
        self.assertEqual(c["nullity"],7)
        self.assertEqual(c["minimum_additional_independent_species_selective_observables_for_full_column_rank"],7)
    def test_candidate_species_are_not_assignments(self):
        self.assertTrue(self.data["species_are_hypothetical_candidates_not_experimental_assignments"])
        self.assertTrue(self.data["conclusion"]["not_a_fitted_extraction_model"])
if __name__=="__main__": unittest.main()
