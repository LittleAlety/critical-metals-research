import pytest
from ct_sccs.recovery import add_contributions

def test_total_already_including_loading_rejects_correction():
    with pytest.raises(ValueError):
        add_contributions([{'includes':['binding','loading'],'value_kJ':1},{'includes':['loading'],'value_kJ':2}])
