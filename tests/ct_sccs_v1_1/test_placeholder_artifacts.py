from ct_sccs.recovery import detailed_report

def test_generated_placeholder_cannot_be_accepted():
    assert not detailed_report('# WP019\n\nNo detailed report supplied.\n')
    assert not detailed_report('')
