import pytest
from ct_sccs.identity import expected_composition

@pytest.mark.parametrize('n,count',[(1,84),(2,155),(3,226)])
def test_formula(n,count):
    c=expected_composition(n)
    assert sum(c.values())==count
    assert c['N']==2*n+3 and c['O']==3*n+9 and c['C']==22*n
