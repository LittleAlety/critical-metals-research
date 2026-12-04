from cpfe.data_audit import validate_csv

def test_schema(tmp_path):
    p = tmp_path/"absolute_d.csv"
    p.write_text("record_id,source_id,experiment_id,metal,D_value,D_type,data_status,page\n"
                 "r1,s1,e1,Nd,2,digitized,digitized,3\n")
    assert validate_csv(p)["ok"]
